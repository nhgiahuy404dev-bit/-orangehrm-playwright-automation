import os
import time
from playwright.sync_api import Locator, Page

def draw_box(locator: Locator, color: str = "#E11D48", width: int = 3):
    """
    Highlights a target UI element by injecting a colored border.
    - Default #E11D48 (Crimson Red) for action/interaction targets.
    - #10B981 (Emerald Green) for verification/assertion targets.
    """
    locator.evaluate(f"""
        (el) => {{
            el.style.outline = '{width}px solid {color}';
            el.style.outlineOffset = '2px';
            el.style.transition = 'all 0.2s ease-in-out';
            el.setAttribute('data-draw-box', 'true');
        }}
    """)
    time.sleep(0.1)

def apply_test_focus(page: Page, target_locator: Locator):
    """
    Applies a spotlight Test Focus effect:
    Darkens background elements while keeping the target element highlighted.
    """
    target_locator.evaluate("""
        (target) => {
            const overlay = document.createElement('div');
            overlay.id = 'playwright-test-focus-overlay';
            overlay.style.position = 'fixed';
            overlay.style.top = '0';
            overlay.style.left = '0';
            overlay.style.width = '100vw';
            overlay.style.height = '100vh';
            overlay.style.backgroundColor = 'rgba(15, 23, 42, 0.45)';
            overlay.style.backdropFilter = 'blur(1.5px)';
            overlay.style.zIndex = '9998';
            overlay.style.pointerEvents = 'none';
            document.body.appendChild(overlay);

            target.style.position = 'relative';
            target.style.zIndex = '9999';
            target.style.boxShadow = '0 0 25px rgba(225, 29, 72, 0.7)';
        }
    """)
    time.sleep(0.1)

def clear_visual_effects(page: Page):
    """Removes draw box and test focus overlay after capture."""
    page.evaluate("""
        () => {
            const overlay = document.getElementById('playwright-test-focus-overlay');
            if (overlay) overlay.remove();
            document.querySelectorAll('[data-draw-box]').forEach(el => {
                el.style.outline = '';
                el.style.outlineOffset = '';
                el.style.boxShadow = '';
                el.removeAttribute('data-draw-box');
            });
        }
    """)

def capture_visual_evidence(
    page: Page,
    tc_id: str,
    step_name: str,
    target_locator: Locator = None,
    color: str = "#E11D48",
    focus: bool = True
) -> str:
    """Highlights the target, captures annotated screenshot into evidence/ folder."""
    os.makedirs("evidence", exist_ok=True)
    file_path = f"evidence/{tc_id}_{step_name}.png"

    if target_locator and target_locator.count() > 0:
        draw_box(target_locator, color=color)
        if focus:
            apply_test_focus(page, target_locator)

    page.screenshot(path=file_path, full_page=False)
    clear_visual_effects(page)
    return file_path
