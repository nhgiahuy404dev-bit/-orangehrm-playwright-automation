"""
Visual Evidence Helpers: Draw Box & Test Focus via Playwright DOM manipulation.
"""
from pathlib import Path
from playwright.sync_api import Locator, Page

class VisualHelper:
    @staticmethod
    def draw_box(locator: Locator, color: str = "#FF0000", border_width: str = "3px"):
        """Vẽ khung viền nổi bật quanh phần tử UI (Draw Box)."""
        locator.evaluate(
            f"""(el) => {{
                el.style.outline = '{border_width} solid {color}';
                el.style.outlineOffset = '2px';
                el.style.transition = 'all 0.2s ease-in-out';
            }}"""
        )

    @staticmethod
    def test_focus(locator: Locator, highlight_color: str = "rgba(255, 235, 59, 0.45)"):
        """Tạo hiệu ứng tập trung tiêu điểm (Test Focus) lên phần tử đang được xác minh."""
        locator.scroll_into_view_if_needed()
        locator.evaluate(
            f"""(el) => {{
                el.style.backgroundColor = '{highlight_color}';
                el.style.boxShadow = '0 0 12px rgba(255, 193, 7, 0.8)';
            }}"""
        )

    @staticmethod
    def clear_annotation(locator: Locator):
        """Xóa viền và hiệu ứng highlight sau khi chụp evidence."""
        try:
            locator.evaluate(
                """(el) => {
                    el.style.outline = '';
                    el.style.outlineOffset = '';
                    el.style.backgroundColor = '';
                    el.style.boxShadow = '';
                }"""
            )
        except Exception:
            pass

    @staticmethod
    def capture_evidence(page: Page, test_id: str, step_name: str, evidence_dir: str = "evidence") -> str:
        """Chụp ảnh bằng chứng trực quan và lưu với định danh Test Case ID."""
        target_dir = Path(evidence_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        file_path = target_dir / f"{test_id}_{step_name}.png"
        page.screenshot(path=str(file_path), full_page=False)
        return str(file_path)
