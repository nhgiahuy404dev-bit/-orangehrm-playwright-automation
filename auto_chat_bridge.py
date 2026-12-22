import subprocess
import sys
import os
import datetime

def run_cmd(cmd, description=""):
    """Thực thi lệnh shell và in log trực tiếp."""
    if description:
        print(f"\n[STEP] {description}...")
    print(f">> Executing: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    proc = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    if proc.stdout:
        print(proc.stdout.strip())
    if proc.stderr:
        print(proc.stderr.strip(), file=sys.stderr)
    return proc.returncode, proc.stdout, proc.stderr

def run_e2e_tests_and_sync():
    """
    AUTO CHAT BRIDGE PROTOCOL:
    1. Chạy toàn bộ Playwright Test Suite trên trình duyệt thật.
    2. Ghi nhật ký đầy đủ ra console và file evidence/latest_terminal_log.txt.
    3. Kiểm kê 100% tệp ảnh chụp thực tế (.png) trong evidence/.
    4. Tự động Git Add, Commit và Push toàn bộ bằng chứng & log lên GitHub remote.
    """
    start_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("=" * 75)
    print("  ORANGEHRM REAL BROWSER PLAYWRIGHT TEST EXECUTION & AUTO SYNC BRIDGE")
    print(f"  Start Time: {start_time}")
    print("=" * 75)
    
    # 1. Đảm bảo thư mục evidence tồn tại
    evidence_dir = "evidence"
    os.makedirs(evidence_dir, exist_ok=True)
    log_path = os.path.join(evidence_dir, "latest_terminal_log.txt")
    run_log_path = os.path.join(evidence_dir, "run_result.log")
    
    # 2. Chạy pytest
    pytest_cmd = [
        sys.executable, "-m", "pytest",
        "suites/test_orangehrm_e2e_full_suite.py",
        "-v", "-s",
        "--junitxml=evidence/results_perf.xml"
    ]
    
    print("\n[INFO] Bắt đầu khởi chạy Playwright browser và thực thi 15 Test Cases...")
    with open(log_path, "w", encoding="utf-8") as log_file, open(run_log_path, "w", encoding="utf-8") as run_log:
        proc = subprocess.Popen(pytest_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            sys.stdout.write(line)
            log_file.write(line)
            run_log.write(line)
        proc.wait()
        exit_code = proc.returncode

    print(f"\n[INFO] Kết thúc kiểm thử. Exit code: {exit_code}")
    
    # 3. Kiểm kê số lượng ảnh chụp màn hình nhị phân .png
    evidence_files = [f for f in os.listdir(evidence_dir) if f.endswith(".png")]
    print(f"\n[EVIDENCE AUDIT] Tìm thấy {len(evidence_files)} file ảnh chụp màn hình thực tế trong {evidence_dir}/:")
    for idx, ef in enumerate(sorted(evidence_files), 1):
        print(f"  {idx:02d}. {ef}")

    # 4. Tự động kiểm tra branch hiện tại
    _, branch_name, _ = run_cmd("git rev-parse --abbrev-ref HEAD", "Lấy tên branch hiện tại")
    branch = branch_name.strip() if branch_name else "feat/orangehrm-e2e-real-user-workflows"
    print(f"[GIT] Nhánh hiện tại: {branch}")

    # 5. Tự động Git Add, Commit và Push Evidence & Logs lên Remote
    print("\n" + "=" * 75)
    print("  TỰ ĐỘNG ĐỒNG BỘ BẰNG CHỨNG LÊN GITHUB (AUTO COMMIT & PUSH EVIDENCE)")
    print("=" * 75)

    # Git add evidence folder & logs
    run_cmd("git add evidence/", "Staging thư mục evidence/ và file log")
    
    # Kiểm tra trạng thái staged
    _, status_out, _ = run_cmd("git status --porcelain evidence/", "Kiểm tra thay đổi staged")
    if not status_out.strip():
        print("[GIT] Không có thay đổi mới trong evidence/ để commit.")
    else:
        commit_msg = f"chore(evidence): upload real browser test execution logs and visual evidence screenshots [{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]"
        run_cmd(f'git commit -m "{commit_msg}"', "Tạo commit lưu vết bằng chứng")
        
        # Git Push
        push_code, push_out, push_err = run_cmd(f"git push origin {branch}", f"Đẩy bằng chứng lên remote origin/{branch}")
        if push_code == 0:
            print("\n>>> [THÀNH CÔNG] ĐÃ ĐẨY BẰNG CHỨNG VÀ LOG THỰC TẾ LÊN GITHUB! <<<")
            print(f"URL: https://github.com/nhgiahuy404dev-bit/-orangehrm-playwright-automation/tree/{branch}/evidence")
        else:
            print("\n>>> [CẢNH BÁO] Chưa push được lên remote. Chi tiết lỗi:", push_err)

    print("\n" + "=" * 75)
    print("  HOÀN TẤT CHU KỲ KIỂM THỬ VÀ ĐỒNG BỘ DỮ LIỆU THỰC TẾ")
    print("=" * 75)
    return exit_code

if __name__ == "__main__":
    sys.exit(run_e2e_tests_and_sync())
