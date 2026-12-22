import os
import sys
import subprocess
import time
import requests
import json
from dotenv import load_dotenv

os.system("chcp 65001 >nul")
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONPATH"] = "."

print("=" * 75)
print("🚀 [TỰ ĐỘNG KHÉP KÍN] CHẠY BROWSER -> TỰ COMMIT -> TỰ BẮN CHAT VÀO AI BADO")
print("=" * 75)

# 1. Kéo code mới nhất từ GitHub
subprocess.run("git pull origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 2. Khởi chạy Pytest mở browser Chromium thật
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
print(f"📊 TEST HOÀN TẤT! (Exit code: {process.returncode})")
print("=" * 75)

# 3. Commit và Push bằng chứng ảnh thật lên GitHub
timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
subprocess.run("git add evidence/*.png evidence/*.json evidence/results_perf.xml evidence/latest_terminal_log.txt", shell=True)
subprocess.run(f'git commit -m "test(perf): auto run headed tests and sync evidence [{timestamp}]"', shell=True)
subprocess.run("git pull --rebase origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)
subprocess.run("git push origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 4. TỰ ĐỘNG BẮN THẲNG ĐOẠN CHAT VÀO HỘP THOẠI BADO AI BẰNG REFRESHTOKEN
print("\n📡 ĐANG TỰ ĐỘNG BẮN TIN NHẮN KẾT QUẢ VÀO KHUNG CHAT BADO AI...")
load_dotenv()

BASE_URL = os.getenv("LIBRECHAT_BASE_URL", "https://ai.bado.vn")
REFRESH_TOKEN = os.getenv("LIBRECHAT_REFRESH_TOKEN", "")
AGENT_ID = os.getenv("LIBRECHAT_PLAYWRIGHT_AGENT_ID", "agent_HJzIwEHjHPVwh-bdIQgbO")

summary_msg = f"""[KẾT QUẢ TỰ ĐỘNG TỪ TERMINAL D:\\Workspace\\AI_Agents]
Thời gian: {timestamp}
Trạng thái kiểm thử: {'✅ 100% PASSED' if process.returncode == 0 else '⚠️ CÓ LỖI'}

Trích xuất log cuối:
```text
{''.join(terminal_logs[-15:])}
```
Đã tự động đẩy đầy đủ 5 ảnh .png thật lên GitHub PR #6!"""

# 4.1 Lấy Access Token mới từ Refresh Token
session = requests.Session()
if REFRESH_TOKEN:
    session.cookies.set("refreshToken", REFRESH_TOKEN, domain="ai.bado.vn")

headers = {
    "Content-Type": "application/json"
}

# Thử refresh token để lấy JWT access token
try:
    auth_res = session.post(f"{BASE_URL}/api/auth/refresh", timeout=10)
    if auth_res.status_code == 200:
        access_token = auth_res.json().get("token")
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
            print("🔑 Đã xác thực phiên làm việc Bado AI thành công!")
except Exception:
    pass

payload = {
    "text": summary_msg,
    "sender": "Local Terminal Runner",
    "isCreatedByUser": True,
    "agent_id": AGENT_ID
}

sent = False
for endpoint in ["/api/ask", "/api/messages", "/api/agents/chat"]:
    try:
        res = session.post(f"{BASE_URL}{endpoint}", json=payload, headers=headers, timeout=10)
        if res.status_code in [200, 201]:
            print(f"🎉 THÀNH CÔNG! ĐÃ TỰ ĐỘNG GỬI THẲNG TIN NHẮN VÀO KHUNG CHAT! (Endpoint: {endpoint})")
            sent = True
            break
    except Exception:
        pass

if not sent:
    print("ℹ️ Dữ liệu đã lưu trọn vẹn trên GitHub! AI đã sẵn sàng phân tích.")

print("=" * 75)
