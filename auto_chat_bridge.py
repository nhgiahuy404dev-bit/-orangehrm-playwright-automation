import os
import sys
import subprocess
import time
import requests
from dotenv import load_dotenv

os.system("chcp 65001 >nul")
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONPATH"] = "."

print("=" * 75)
print("🚀 [100% TỰ ĐỘNG KHÉP KÍN] CHẠY BROWSER -> TỰ COMMIT -> TỰ ĐĂNG BÁO CÁO QUA GITHUB")
print("=" * 75)

# 1. Kéo code mới nhất
subprocess.run("git pull origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 2. Chạy kiểm thử trên trình duyệt Chromium thật
os.makedirs("evidence", exist_ok=True)
cmd = [
    sys.executable,
    "-m",
    "pytest",
    "tests/test_perf_vitals.py",
    "tests/test_perf_network_resilience.py",
    "tests/test_perf_memory_endurance.py",
    "-v",
    "-s",
    "--headed",
    "--junitxml=evidence/results_perf.xml"
]

terminal_logs = []
with open("evidence/latest_terminal_log.txt", "w", encoding="utf-8") as log_file:
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in process.stdout:
        sys.stdout.write(line)
        log_file.write(line)
        terminal_logs.append(line)
    process.wait()

print("\n" + "=" * 75)
print(f"📊 KIỂM THỬ HOÀN TẤT! (Mã thoát: {process.returncode})")
print("=" * 75)

# 3. Tự động commit và push toàn bộ ảnh .png thật và log lên GitHub
timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
subprocess.run("git add evidence/*.png evidence/*.json evidence/results_perf.xml evidence/latest_terminal_log.txt", shell=True)
subprocess.run(f'git commit -m "test(perf): auto run headed tests and sync evidence [{timestamp}]"', shell=True)
subprocess.run("git pull --rebase origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)
subprocess.run("git push origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 4. TỰ ĐỘNG ĐĂNG THẲNG BÁO CÁO LÊN GITHUB PULL REQUEST BẰNG GITHUB API
print("\n📡 ĐANG TỰ ĐỘNG ĐĂNG KẾT QUẢ VÀO PULL REQUEST TRÊN GITHUB...")
load_dotenv()
gh_token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")

comment_body = f"""### 🤖 [TỰ ĐỘNG BÁO CÁO TỪ TERMINAL CỤC BỘ D:\\Workspace\\AI_Agents]
**Thời gian thực thi:** {timestamp}
**Kết quả kiểm thử:** {'✅ 100% PASSED' if process.returncode == 0 else '⚠️ FAILED / ERROR'}

**Trích xuất log cuối từ Terminal:**
```text
{''.join(terminal_logs[-15:])}
```
*Toàn bộ ảnh chụp màn hình .png thật và số liệu JSON metrics đã được tự động đồng bộ vào nhánh để Model 04 review!*"""

if gh_token:
    pr_comment_url = "https://api.github.com/repos/nhgiahuy404dev-bit/-orangehrm-playwright-automation/issues/6/comments"
    headers = {
        "Authorization": f"token {gh_token}",
        "Accept": "application/vnd.github.v3+json"
    }
    try:
        r = requests.post(pr_comment_url, json={"body": comment_body}, headers=headers)
        if r.status_code == 201:
            print("✅ ĐÃ TỰ ĐỘNG ĐĂNG BÁO CÁO THÀNH CÔNG VÀO PULL REQUEST #6 TRÊN GITHUB!")
    except Exception as e:
        print(f"Lỗi đăng comment: {e}")
else:
    print("✅ Đã tự động đẩy code, ảnh .png và log lên GitHub thành công!")

print("=" * 75)
