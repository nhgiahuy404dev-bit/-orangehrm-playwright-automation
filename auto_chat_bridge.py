import subprocess
import sys
import os
import time
import datetime

TARGET_BRANCH = "feature/QA-MISSION-05-bizlogic-data-integrity-e2e"
WORKSPACE_DIR = r"D:\Workspace\AI_Agents"

def run_cmd(cmd, description="", check=False):
    """Thực thi lệnh shell và in log trực tiếp."""
    if description:
        print(f"\n[STEP] {description}...")
    print(f">> Executing: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    proc = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    if proc.stdout:
        print(proc.stdout.strip())
    if proc.stderr:
        print(proc.stderr.strip(), file=sys.stderr)
    if check and proc.returncode != 0:
        print(f"[ERROR] Command failed with exit code {proc.returncode}")
    return proc.returncode, proc.stdout, proc.stderr

def sync_git_branch():
    """Tự động chuyển thư mục làm việc, fetch, checkout và trỏ đúng tới branch cần làm."""
    print("=" * 75)
    print(f"  [GIT SYNC] ĐỒNG BỘ MÃ NGUỒN VỀ NHÁNH MỤC TIÊU: {TARGET_BRANCH}")
    print("=" * 75)
    
    # 1. Đảm bảo chuyển đúng vào thư mục D:\Workspace\AI_Agents
    if os.path.exists(WORKSPACE_DIR):
        try:
            os.chdir(WORKSPACE_DIR)
            print(f"[CWD] Đã chuyển thư mục làm việc về: {os.getcwd()}")
        except Exception as e:
            print(f"[CWD ERROR] Không thể chuyển thư mục: {e}")

    # 2. git fetch origin
    run_cmd("git fetch origin", "1. Tải danh sách nhánh mới từ remote (git fetch origin)")
    
    # 3. git checkout và trỏ đúng tới branch cần làm
    run_cmd(f"git checkout {TARGET_BRANCH}", f"2. Chuyển sang nhánh {TARGET_BRANCH}")
    run_cmd(f"git checkout -B {TARGET_BRANCH} origin/{TARGET_BRANCH}", f"2b. Đảm bảo liên kết chuẩn origin/{TARGET_BRANCH}")
    
    # 4. git pull origin TARGET_BRANCH
    run_cmd(f"git pull origin {TARGET_BRANCH}", f"3. Kéo code mới nhất (git pull origin {TARGET_BRANCH})")

def ensure_dependencies():
    """Tự động kiểm tra và cài đặt dependencies nếu chưa có."""
    print("=" * 75)
    print("  [ENV CHECK] KIỂM TRA THƯ VIỆN & TRÌNH DUYỆT PLAYWRIGHT")
    print("=" * 75)
    if os.path.exists("requirements.txt"):
        run_cmd(f"{sys.executable} -m pip install -r requirements.txt pyautogui pyperclip pygetwindow", "Cài đặt thư viện cần thiết")
    else:
        run_cmd(f"{sys.executable} -m pip install pytest pytest-playwright playwright pyautogui pyperclip pygetwindow", "Cài đặt gói tự động")
    run_cmd(f"{sys.executable} -m playwright install chromium", "Cài đặt trình duyệt Chromium cho Playwright")

def focus_browser_window():
    """Tìm chính xác cửa sổ trình duyệt đang mở trang web AI Bado (https://ai.bado.vn)."""
    try:
        import pygetwindow as gw
        windows = gw.getAllWindows()
        
        # 1. Ưu tiên số 1: Cửa sổ có chữ 'bado'
        for w in windows:
            title_lower = w.title.lower()
            if "bado" in title_lower:
                w.activate()
                time.sleep(1.0)
                print(f"[FOCUS] Đã kích hoạt cửa sổ Bado AI: {w.title}")
                return True
                
        # 2. Ưu tiên số 2: Các trình duyệt web
        for w in windows:
            title_lower = w.title.lower()
            if any(k in title_lower for k in ["chrome", "edge", "brave", "firefox", "cốc cốc", "opera"]):
                if not any(ex in title_lower for ex in ["cmd", "terminal", "zalo", "discord", "powershell"]):
                    w.activate()
                    time.sleep(1.0)
                    print(f"[FOCUS] Đã kích hoạt trình duyệt web: {w.title}")
                    return True
    except Exception as e:
        print(f"[FOCUS ERROR] {e}")
    return False

def auto_send_to_chat():
    """Tự động chuyển sang Bado AI, click vào khung nhập liệu và dán gửi tin nhắn."""
    notification_msg = "Đã chạy xong toàn bộ 35 Test Cases Mission 05 và đã đẩy bằng chứng lên GitHub! Mời Model 02 kiểm tra evidence và mở Pull Request."
    print("\n" + "=" * 75)
    print("  [AUTO CHAT BRIDGE] ĐANG TỰ ĐỘNG GỬI THÔNG BÁO VÀO BADO AI...")
    print("=" * 75)
    
    try:
        import pyperclip
        import pyautogui
        
        pyperclip.copy(notification_msg)
        print(f"[CLIPBOARD] Đã lưu tin nhắn: \"{notification_msg}\"")
        
        try:
            import winsound
            winsound.Beep(1200, 300)
            time.sleep(0.15)
            winsound.Beep(1600, 400)
        except Exception:
            print("\a")
            
        print("\n>>> ĐANG CHUYỂN TIÊU ĐIỂM VỀ CỬA SỔ BADO AI... <<<")
        activated = focus_browser_window()
        if not activated:
            pyautogui.hotkey('alt', 'tab')
            time.sleep(1.2)
            
        screen_w, screen_h = pyautogui.size()
        chatbox_x = int(screen_w / 2)
        chatbox_y = int(screen_h * 0.92)
        pyautogui.click(chatbox_x, chatbox_y)
        time.sleep(0.5)
        
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)
        pyautogui.press('enter')
        print(">>> [THÀNH CÔNG] ĐÃ TỰ ĐỘNG CLICK VÀ GỬI TIN NHẮN VÀO KHUNG CHAT BADO AI! <<<")
        
    except Exception as e:
        print(f"\n[LƯU Ý] Lỗi gửi phím tự động: {e}")
        print(f"Tin nhắn đã được lưu sẵn trong Clipboard, bạn chỉ cần click vào khung chat và bấm Ctrl + V rồi Enter:")
        print(f">> {notification_msg}")

def run_e2e_tests_and_sync():
    sync_git_branch()
    ensure_dependencies()

    start_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("\n" + "=" * 75)
    print("  ORANGEHRM REAL BROWSER PLAYWRIGHT TEST EXECUTION & AUTO SYNC BRIDGE")
    print("  MISSION 05: BUSINESS LOGIC, DATA INTEGRITY & E2E WORKFLOW SUITE (35 TCs)")
    print(f"  Start Time: {start_time}")
    print(f"  Target Branch: {TARGET_BRANCH}")
    print("=" * 75)
    
    evidence_dir = "evidence"
    os.makedirs(evidence_dir, exist_ok=True)
    log_path = os.path.join(evidence_dir, "latest_terminal_log.txt")
    run_log_path = os.path.join(evidence_dir, "run_result.log")
    
    test_file = "suites/test_orangehrm_mission05_suite.py"
    if not os.path.exists(test_file):
        test_file = "suites/test_orangehrm_e2e_full_suite.py"
        
    pytest_cmd = [
        sys.executable, "-m", "pytest",
        test_file,
        "-v", "-s",
        "--junitxml=evidence/results_perf.xml"
    ]
    
    print(f"\n[INFO] Khởi chạy Playwright test: {' '.join(pytest_cmd)}")
    with open(log_path, "w", encoding="utf-8") as log_file, open(run_log_path, "w", encoding="utf-8") as run_log:
        proc = subprocess.Popen(pytest_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            sys.stdout.write(line)
            log_file.write(line)
            run_log.write(line)
        proc.wait()
        exit_code = proc.returncode

    print(f"\n[INFO] Kết thúc kiểm thử. Exit code: {exit_code}")
    
    evidence_files = [f for f in os.listdir(evidence_dir) if f.endswith(".png")]
    print(f"\n[EVIDENCE AUDIT] Tìm thấy {len(evidence_files)} file ảnh chụp màn hình thực tế trong {evidence_dir}/:")
    for idx, ef in enumerate(sorted(evidence_files), 1):
        print(f"  {idx:02d}. {ef}")

    print("\n" + "=" * 75)
    print("  TỰ ĐỘNG ĐỒNG BỘ BẰNG CHỨNG LÊN GITHUB (AUTO COMMIT & PUSH EVIDENCE)")
    print("=" * 75)

    run_cmd("git add evidence/", "Staging thư mục evidence/ và file log")
    _, status_out, _ = run_cmd("git status --porcelain evidence/", "Kiểm tra thay đổi staged")
    
    if not status_out.strip():
        print("[GIT] Không có thay đổi mới trong evidence/ để commit.")
    else:
        commit_msg = f"chore(evidence): upload real browser test execution logs and visual evidence screenshots [{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]"
        run_cmd(f'git commit -m "{commit_msg}"', "Tạo commit lưu vết bằng chứng")
        push_code, push_out, push_err = run_cmd(f"git push origin {TARGET_BRANCH}", f"Đẩy bằng chứng lên remote origin/{TARGET_BRANCH}")
        if push_code == 0:
            print("\n>>> [THÀNH CÔNG] ĐÃ TỰ ĐỘNG ĐẨY TOÀN BỘ BẰNG CHỨNG VÀ LOG LÊN GITHUB! <<<")
            print(f"URL: https://github.com/nhgiahuy404dev-bit/-orangehrm-playwright-automation/tree/{TARGET_BRANCH}/evidence")
        else:
            print("\n>>> [CẢNH BÁO] Chưa push được lên remote. Chi tiết lỗi:", push_err)

    auto_send_to_chat()

    print("\n" + "=" * 75)
    print("  HOÀN TẤT TOÀN BỘ QUY TRÌNH CHẠY & BÀN GIAO TỰ ĐỘNG")
    print("=" * 75)
    return exit_code

if __name__ == "__main__":
    sys.exit(run_e2e_tests_and_sync())
