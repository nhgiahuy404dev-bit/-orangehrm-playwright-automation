import subprocess
import sys
import os
import datetime

TARGET_BRANCH = "feature/orangehrm-e2e-workflow-testing"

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
    """Tự động fetch, chuyển đúng branch mục tiêu và pull code mới nhất."""
    print("=" * 75)
    print(f"  [GIT SYNC] ĐỒNG BỘ MÃ NGUỒN VỀ NHÁNH: {TARGET_BRANCH}")
    print("=" * 75)
    run_cmd("git fetch origin", "Tải danh sách nhánh mới từ GitHub")
    run_cmd(f"git checkout -B {TARGET_BRANCH} origin/{TARGET_BRANCH}", f"Chuyển sang nhánh {TARGET_BRANCH}")
    run_cmd(f"git pull origin {TARGET_BRANCH}", f"Kéo code mới nhất từ origin/{TARGET_BRANCH}")

def ensure_dependencies():
    """Tự động kiểm tra và cài đặt dependencies nếu chưa có."""
    print("=" * 75)
    print("  [ENV CHECK] KIỂM TRA THƯ VIỆN & TRÌNH DUYỆT PLAYWRIGHT")
    print("=" * 75)
    if os.path.exists("requirements.txt"):
        run_cmd(f"{sys.executable} -m pip install -r requirements.txt", "Cài đặt thư viện requirements.txt")
    run_cmd(f"{sys.executable} -m playwright install chromium", "Cài đặt trình duyệt Chromium cho Playwright")

def run_e2e_tests_and_sync():
    """
    ALL-IN-ONE AUTO CHAT BRIDGE:
    1. Tự đồng bộ Git branch & pull code mới nhất.
    2. Tự kiểm tra & cài đặt dependencies / Playwright browser.
    3. Chạy toàn bộ Playwright Test Suite trên trình duyệt thật.
    4. Ghi log ra latest_terminal_log.txt.
    5. Tự động Git Add, Commit và Push toàn bộ 13 ảnh .png lên GitHub remote.
    """
    # Bước 1: Đồng bộ git
    sync_git_branch()
    
    # Bước 2: Kiểm tra dependencies
    ensure_dependencies()

    start_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("\n" + "=" * 75)
    print("  ORANGEHRM REAL BROWSER PLAYWRIGHT TEST EXECUTION & AUTO SYNC BRIDGE")
    print(f"  Start Time: {start_time}")
    print(f"  Target Branch: {TARGET_BRANCH}")
    print("=" * 75)
    
    # Bước 3: Tạo thư mục evidence
    evidence_dir = "evidence"
    os.makedirs(evidence_dir, exist_ok=True)
    log_path = os.path.join(evidence_dir, "latest_terminal_log.txt")
    run_log_path = os.path.join(evidence_dir, "run_result.log")
    
    # Bước 4: Chạy test suite bằng pytest
    test_file = "suites/test_orangehrm_e2e_full_suite.py"
    if not os.path.exists(test_file):
        test_file = "tests"  # fallback nếu chạy thư mục tests
        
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
    
    # Bước 5: Kiểm kê ảnh bằng chứng .png
    evidence_files = [f for f in os.listdir(evidence_dir) if f.endswith(".png")]
    print(f"\n[EVIDENCE AUDIT] Tìm thấy {len(evidence_files)} file ảnh chụp màn hình thực tế trong {evidence_dir}/:")
    for idx, ef in enumerate(sorted(evidence_files), 1):
        print(f"  {idx:02d}. {ef}")

    # Bước 6: Tự động Commit & Push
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

    print("\n" + "=" * 75)
    print("  HOÀN TẤT TOÀN BỘ QUY TRÌNH CHẠY & BÀN GIAO TỰ ĐỘNG")
    print("=" * 75)
    return exit_code

if __name__ == "__main__":
    sys.exit(run_e2e_tests_and_sync())
