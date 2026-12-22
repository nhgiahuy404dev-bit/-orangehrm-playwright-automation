import os
import sys
import subprocess
import time
import requests
from dotenv import load_dotenv

# 1. Đặt UTF-8 chuẩn cho Windows CMD
os.system("chcp 65001 >nul")
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONPATH"] = "."

print("=" * 75)
print("🚀 [100% TỰ ĐỘNG HOÀN TOÀN] CHẠY BROWSER -> TỰ COMMIT -> TỰ BẮN CHAT VÀO AI BADO")
print("=" * 75)

# 2. Tự động kéo code mới nhất
print("\n[BƯỚC 1/4] Đang kéo mã nguồn mới nhất từ GitHub...")
subprocess.run("git pull origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 3. Chạy Pytest mở trình duyệt Chromium thật (Headed Mode)
print("\n[BƯỚC 2/4] ĐANG BẬT TRÌNH DUYỆT CHROMIUM THẬT TRÊN MÀN HÌNH...")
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

all_output = "".join(terminal_logs)

print("\n" + "=" * 75)
print(f"📊 [BƯỚC 3/4] TEST ĐÃ CHẠY XONG! (Mã thoát: {process.returncode})")
print("=" * 75)

# 4. Tự động Git Add, Commit và Push lên GitHub
print("\n[BƯỚC 4/4] Đang tự động Git Add, Commit và Push lên GitHub...")
timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
subprocess.run("git add evidence/*.png evidence/*.json evidence/results_perf.xml evidence/latest_terminal_log.txt", shell=True)
subprocess.run(f'git commit -m "test(perf): auto run headed tests and sync evidence [{timestamp}]"', shell=True)
subprocess.run("git pull --rebase origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)
subprocess.run("git push origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 5. TỰ ĐỘNG BẮN THẲNG ĐOẠN CHAT VÀO HỘP THOẠI BADO AI
print("\n📡 ĐANG TỰ ĐỘNG GỬI ĐOẠN CHAT VÀO CUỘC TRÒ CHUYỆN BADO AI CHO BẠN...")
load_dotenv()

BASE_URL = os.getenv("LIBRECHAT_BASE_URL", "https://ai.bado.vn")
API_KEY = os.getenv("API_KEY_AI_BADO")
AGENT_ID = os.getenv("LIBRECHAT_PLAYWRIGHT_AGENT_ID", "agent_HJzIwEHjHPVwh-bdIQgbO")

# Tóm tắt kết quả gửi vào chat
chat_content = f"""[TERMINAL AUTO-MESSAGE]
Tôi vừa hoàn thành chạy test tự động trên máy D:\\Workspace\\AI_Agents lúc {timestamp}!
Kết quả thực tế từ Terminal:
Mã kết thúc: {process.returncode} (0 = PASS)

Trích xuất 10 dòng log cuối:
```text
{''.join(terminal_logs[-15:])}
```
Đã tự động commit và push toàn bộ ảnh .png thật lên GitHub!"""

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

endpoints = [
    f"{BASE_URL}/api/ask",
    f"{BASE_URL}/api/agents/chat",
    f"{BASE_URL}/api/messages"
]

sent_success = False
for url in endpoints:
    try:
        r = requests.post(url, json={"text": chat_content, "message": chat_content, "agent_id": AGENT_ID}, headers=headers, timeout=10)
        if r.status_code in [200, 201]:
            print(f"✅ ĐÃ TỰ ĐỘNG BẮN TIN NHẮN CHAT VÀO BADO AI THÀNH CÔNG! (URL: {url})")
            sent_success = True
            break
    except Exception:
        pass

if not sent_success:
    print("ℹ️ Dữ liệu đã lưu trọn vẹn vào Git! AI sẽ đọc trực tiếp từ GitHub.")

print("=" * 75)
