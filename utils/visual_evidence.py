import os
from playwright.sync_api import Page, Locator

class VisualEvidenceHelper:
    """
    Quy chuẩn Bằng chứng Trực quan:
    - Draw Box: Viền đỏ #E11D48 (3px) cho phần tử tương tác (Action),
                Viền xanh lục #10B981 (3px) cho phần tử kiểm tra (Assertion).
    - Test Focus: Overlay mờ nền rgba(15, 23, 42, 0.45) làm nổi bật phần tử test.
    """
    def __init__(self, page: Page, evidence_dir: str = "evidence"):
        self.page = page
        self.evidence_dir = evidence_dir
        os.makedirs(self.evidence_dir, exist_ok=True)

    def apply_test_focus(self, target: Locator = None):
        """Phủ lớp overlay mờ nền xung quanh và làm nổi bật target element."""
        css_script = """
        () => {
            let overlay = document.getElementById('playwright-test-focus-overlay');
            if (!overlay) {
                overlay = document.createElement('div');
                overlay.id = 'playwright-test-focus-overlay';
                overlay.style.position = 'fixed';
                overlay.style.top = '0';
                overlay.style.left = '0';
                overlay.style.width = '100vw';
                overlay.style.height = '100vh';
                overlay.style.backgroundColor = 'rgba(15, 23, 42, 0.45)';
                overlay.style.zIndex = '9998';
                overlay.style.pointerEvents = 'none';
                overlay.style.transition = 'opacity 0.2s ease-in-out';
                document.body.appendChild(overlay);
            }
            overlay.style.opacity = '1';
        }
        """
        self.page.evaluate(css_script)
        if target and target.count() > 0:
            target.first.evaluate("""
                el => {
                    el.style.position = 'relative';
                    el.style.zIndex = '9999';
                }
            """)

    def draw_box(self, locator: Locator, box_type: str = "action"):
        """
        box_type: 'action' (Đỏ #E11D48) hoặc 'assertion' (Xanh lục #10B981)
        """
        color = "#E11D48" if box_type == "action" else "#10B981"
        if locator.count() > 0:
            locator.first.evaluate(f"""
                el => {{
                    el.style.outline = '3px solid {color}';
                    el.style.outlineOffset = '2px';
                    el.style.borderRadius = '4px';
                    el.style.boxShadow = '0 0 10px {color}';
                }}
            """)

    def clear_annotations(self):
        """Dọn sạch overlay và outlines trước bước tiếp theo."""
        self.page.evaluate("""
            () => {
                const overlay = document.getElementById('playwright-test-focus-overlay');
                if (overlay) overlay.remove();
                document.querySelectorAll('*').forEach(el => {
                    if (el.style.outline) {
                        el.style.outline = '';
                        el.style.outlineOffset = '';
                        el.style.boxShadow = '';
                    }
                });
            }
        """)

    def capture_evidence(self, tc_id: str, step_name: str, action_locator: Locator = None, assertion_locator: Locator = None) -> str:
        """Kích hoạt Visual Focus, vẽ khung định vị và chụp ảnh .png thật."""
        self.apply_test_focus(assertion_locator or action_locator)
        if action_locator:
            self.draw_box(action_locator, box_type="action")
        if assertion_locator:
            self.draw_box(assertion_locator, box_type="assertion")

        file_path = os.path.join(self.evidence_dir, f"{tc_id}_{step_name}.png")
        self.page.screenshot(path=file_path, full_page=False)
        self.clear_annotations()
        return file_path
