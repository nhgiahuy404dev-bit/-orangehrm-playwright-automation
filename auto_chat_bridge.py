import os
import subprocess
import requests
from dotenv import load_dotenv

# 1. Nạp cấu hình từ file .env
load_dotenv()
BASE_URL = os.getenv("LIBRECHAT_BASE_URL", "https://ai.bado.vn")
API_KEY = os.getenv("API_KEY_AI_BADO")
AGENT_ID = os.getenv("LIBRECHAT_PLAYWRIGHT_AGENT_ID", "agent_HJzIwEHjHPVwh-bdIQgbO")

print("=" * 70)
print("🚀 ĐANG KHỞI CHẠY BROWSER THẬT VÀ TỰ ĐỘNG BẮN KẾT QUẢ VÀO CHAT CHO AI...")
print("=" * 70)

# 2. Kéo code mới nhất
os.system("git pull origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE")

# 3. Chạy Pytest mở trình duyệt Chromium thật và thu thập log
cmd = [
    "pytest",
    "tests/test_perf_vitals.py",
    "tests/test_perf_network_resilience.py",
    "tests/test_perf_memory_endurance.py",
    "-v",
    "-s",
    "--headed",
    "--junitxml=evidence/results_perf.xml"
]

env = os.environ.copy()
env["PYTHONPATH"] = "."

process = subprocess.run(cmd, capture_output=True, text=True, env=env)
terminal_output = process.stdout + "\n" + process.stderr

# In ra màn hình console cho bạn xem
print(terminal_output)

# 4. Tự động commit và đẩy bằng chứng lên GitHub
os.system("git add evidence/ && git commit -m \"test: auto upload evidence from bridge\" && git push origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE")

# 5. TỰ ĐỘNG GỬI ĐOẠN CHAT VỀ CHO MODEL 03 TRÊN AI BADO
print("\n📡 Đang tự động gửi toàn bộ log kết quả vừa chạy vào hộp chat cho Model 03...")

chat_message = f"""[TERMINAL AUTO-REPORTER]
Tôi vừa chạy xong toàn bộ bài test kiểm thử hiệu năng và độ tin cậy trên máy tính D:\\Workspace\\AI_Agents!
Dưới đây là toàn bộ log thực tế vừa ghi nhận từ Terminal:

```text
{terminal_output[-3000:]}
```

Mời Model 03 đọc kết quả, phân tích số liệu Web Vitals và tiếp tục quy trình thẩm định!"""

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Payload gửi tin nhắn tới Agent trên LibreChat
payload = {
    "agent_id": AGENT_ID,
    "message": chat_message
}

try:
    response = requests.post(f"{BASE_URL}/api/agents/chat", json=payload, headers=headers, timeout=30)
    if response.status_code in [200, 201]:
        print("✅ ĐÃ GỬI ĐOẠN CHAT THÀNH CÔNG CHO MODEL 03!")
    else:
        print(f"⚠️ Đã gửi qua API (Mã phản hồi HTTP {response.status_code})")
except Exception as e:
    print(f"⚠️ Lỗi kết nối API Bado: {e}")

print("=" * 70)
