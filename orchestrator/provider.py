import os
import re
import time
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright


class LibreChatBrowserProvider:
    ERROR_MARKERS = ("Provider response", "status 402")

    def __init__(self, root: Path):
        load_dotenv(root / ".env")
        self.root = root
        self.base_url = os.getenv("LIBRECHAT_BASE_URL", "https://ai.bado.vn").rstrip("/")
        self.profile_dir = root / "workspace" / ".librechat_profile"
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self._playwright = None
        self._browser = None
        self._context = None
        self._page = None
        self._conversation_url: str | None = None

    @property
    def conversation_url(self) -> str | None:
        return self._conversation_url

    def restore_conversation(self, conversation_url: str) -> None:
        parsed = urlparse(conversation_url)
        base = urlparse(self.base_url)
        if (
            parsed.scheme != base.scheme
            or parsed.netloc.lower() != base.netloc.lower()
            or not parsed.path.startswith("/c/")
            or parsed.path == "/c/new"
        ):
            raise ValueError("Saved Bado conversation URL is invalid.")
        self._conversation_url = conversation_url

    def start(self) -> None:
        self._playwright = sync_playwright().start()
        self._context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=str(self.profile_dir),
            headless=False,
            timeout=30000,
        )
        self._page = self._context.pages[0] if self._context.pages else self._context.new_page()

    def close(self) -> None:
        if self._context:
            self._context.close()
        if self._playwright:
            self._playwright.stop()
        self._context = None
        self._page = None
        self._playwright = None
        self._conversation_url = None

    def _wait_settled(self, extra_seconds: float = 2.0) -> None:
        try:
            self._page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            pass
        time.sleep(extra_seconds)

    def _is_login_page(self) -> bool:
        url_lower = self._page.url.lower()
        if "/login" in url_lower or "/signin" in url_lower:
            return True
        try:
            return self._page.locator('input[type="password"]').count() > 0
        except Exception:
            return False

    def ensure_logged_in(self) -> bool:
        if not self._page:
            self.start()
        if (
            self._conversation_url
            and self._page.url == self._conversation_url
            and not self._is_login_page()
        ):
            return True
        self._page.goto(self.base_url, wait_until="domcontentloaded", timeout=30000)
        self._wait_settled(2.5)
        if self._is_login_page():
            print("\nTrình duyệt đang mở trang đăng nhập Bado AI.")
            print("Vui lòng đăng nhập bằng tài khoản công ty; script sẽ đợi tối đa 5 phút.")
            deadline = time.time() + 300
            while time.time() < deadline:
                time.sleep(1.5)
                try:
                    if not self._is_login_page():
                        self._wait_settled(3.0)
                        if not self._is_login_page():
                            break
                except Exception:
                    continue
            if self._is_login_page():
                return False
        return True

    def _select_agent(self, expected_agent_name: str) -> None:
        if not expected_agent_name:
            raise ValueError("Agent name is required to switch agents in an existing chat.")

        self._page.locator('[data-testid="model-selector-button"]').click(timeout=10000)
        dialog = self._page.get_by_role("dialog", name="Select a model")
        dialog.wait_for(state="visible", timeout=10000)
        search = dialog.get_by_role("combobox").last
        search.fill(expected_agent_name)
        option = dialog.get_by_role(
            "option",
            name=re.compile(re.escape(expected_agent_name), re.IGNORECASE),
        ).last
        option.wait_for(state="visible", timeout=10000)
        option.click()

        active_name = self._get_active_agent_name()
        if expected_agent_name.lower() not in active_name.lower():
            raise RuntimeError(
                f"Agent selector mismatch: expected '{expected_agent_name}', got '{active_name}'."
            )

    def _open_or_reuse_chat(self, agent_id: str, expected_agent_name: str) -> None:
        if not self._conversation_url:
            self._page.goto(
                f"{self.base_url}/c/new?agent_id={agent_id}",
                wait_until="domcontentloaded",
                timeout=30000,
            )
            self._wait_settled(3.5)
            return

        if self._page.url != self._conversation_url:
            self._page.goto(
                self._conversation_url,
                wait_until="domcontentloaded",
                timeout=30000,
            )
            self._wait_settled(3.5)

        current_url = self._page.url
        active_name = self._get_active_agent_name()
        if not expected_agent_name or expected_agent_name.lower() not in active_name.lower():
            self._select_agent(expected_agent_name)
            if self._page.url != current_url or current_url != self._conversation_url:
                raise RuntimeError("Changing agents unexpectedly left the saved Bado conversation.")

    def _remember_conversation_url(self) -> None:
        parsed = urlparse(self._page.url)
        base = urlparse(self.base_url)
        if (
            parsed.scheme == base.scheme
            and parsed.netloc.lower() == base.netloc.lower()
            and parsed.path.startswith("/c/")
            and parsed.path != "/c/new"
        ):
            self._conversation_url = self._page.url

    def _find_input_box(self):
        # Verified on LibreChat v0.8.9 (ai.bado.vn):
        # get_by_placeholder("Message") matches 2 elements (strict mode violation).
        # #prompt-textarea / [data-testid="text-input"] is the unique composer textarea.
        for selector in ('#prompt-textarea', '[data-testid="text-input"]'):
            locator = self._page.locator(selector)
            if locator.count() == 1:
                locator.wait_for(state="visible", timeout=15000)
                return locator
        fallback = self._page.locator("textarea:visible").first
        fallback.wait_for(state="visible", timeout=15000)
        return fallback

    def _get_active_agent_name(self) -> str:
        selector_btn = self._page.locator('[data-testid="model-selector-button"]').first
        if selector_btn.count() > 0:
            try:
                return selector_btn.inner_text(timeout=5000).strip()
            except Exception:
                return ""
        return ""

    def _wait_for_expected_agent(
        self,
        agent_id: str,
        expected_agent_name: str,
        timeout_seconds: float = 12.0,
    ) -> str:
        deadline = time.time() + timeout_seconds
        last_name = ""
        while time.time() < deadline:
            active_name = self._get_active_agent_name()
            if active_name:
                last_name = active_name
                if not expected_agent_name or expected_agent_name.lower() in active_name.lower():
                    return active_name
            time.sleep(0.5)
        return last_name

    def _is_generating(self) -> bool:
        stop_button = self._page.locator(
            'button[aria-label*="Stop" i], button:has-text("Stop generating"), [data-testid="stop-button"]'
        )
        try:
            return stop_button.count() > 0 and stop_button.first.is_visible()
        except Exception:
            return False

    def _read_main_text(self) -> str:
        return self._page.locator("main").inner_text(timeout=5000)

    def _extract_response(self, initial_text: str, final_text: str) -> str:
        # Prefer the newest rendered assistant markdown block when present
        for selector in (
            'main [data-testid*="message"] .markdown',
            '[data-testid="message-item"] .markdown',
            'main .markdown',
        ):
            try:
                nodes = self._page.locator(selector)
                count = nodes.count()
                if count > 0:
                    candidate = nodes.nth(count - 1).inner_text(timeout=3000).strip()
                    if candidate:
                        return candidate
            except Exception:
                continue

        if initial_text and final_text.startswith(initial_text):
            delta = final_text[len(initial_text):].strip()
            if delta:
                return delta
        return final_text.strip()

    def _submit_prompt(self, input_box) -> None:
        send_btn = self._page.locator('[data-testid="send-button"]').first
        if send_btn.count() > 0:
            try:
                if send_btn.is_visible() and send_btn.is_enabled():
                    send_btn.click(timeout=5000)
                    return
            except Exception:
                pass
        input_box.press("Enter")

    def run_agent(
        self,
        agent_id: str,
        prompt: str,
        timeout_seconds: int = 180,
        expected_agent_name: str = "",
    ) -> str:
        if not self._page:
            self.start()
        if not self.ensure_logged_in():
            raise RuntimeError("Chưa đăng nhập Bado AI trong trình duyệt.")

        self._open_or_reuse_chat(agent_id, expected_agent_name)

        if self._is_login_page():
            raise RuntimeError("Phiên đăng nhập Bado AI đã hết hạn.")

        input_box = self._find_input_box()

        active_name = self._wait_for_expected_agent(agent_id, expected_agent_name)
        if expected_agent_name:
            if not active_name:
                raise RuntimeError(
                    f"Could not verify selected agent '{expected_agent_name}'."
                )
            matches_name = expected_agent_name.lower() in active_name.lower()
            matches_exact_id = active_name.strip() == agent_id
            if not matches_name and not matches_exact_id:
                raise RuntimeError(
                    f"Agent selector mismatch for {agent_id}: expected '{expected_agent_name}', "
                    f"got '{active_name}'. Hủy gửi để tránh gửi nhầm model."
                )

        try:
            initial_text = self._read_main_text()
        except Exception:
            initial_text = ""

        input_box.fill(prompt)
        try:
            filled_len = len(input_box.input_value(timeout=5000))
            if filled_len < len(prompt):
                print(
                    f"[WARNING] LibreChat input truncated prompt: sent {filled_len}/{len(prompt)} chars "
                    f"to agent {agent_id} ({active_name})."
                )
        except Exception:
            pass

        self._submit_prompt(input_box)
        self._remember_conversation_url()

        deadline = time.time() + timeout_seconds
        last_text = initial_text
        has_changed = False
        stable_count = 0
        while time.time() < deadline:
            time.sleep(2)
            try:
                text = self._read_main_text()
            except Exception:
                continue
            self._remember_conversation_url()

            if any(marker in text for marker in self.ERROR_MARKERS) and text != initial_text:
                return self._extract_response(initial_text, text)

            if text != initial_text:
                has_changed = True

            generating = self._is_generating()
            if has_changed and not generating and text == last_text:
                stable_count += 1
            else:
                stable_count = 0
                last_text = text

            if stable_count >= 4:
                return self._extract_response(initial_text, text)

        raise TimeoutError(
            f"Agent {agent_id} ({active_name or 'unknown'}) không phản hồi hoàn tất trong {timeout_seconds} giây."
        )
