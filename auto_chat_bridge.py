import os
import sys
import subprocess
import time
from dotenv import load_dotenv

# 1. Đặt UTF-8 chuẩn cho Windows CMD để chống vỡ font
os.system("chcp 65001 >nul")
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONPATH"] = "."

print("=" * 75)
print("🚀 [100% TỰ ĐỘNG] CHẠY TRÌNH DUYỆT THẬT -> TỰ TEST -> TỰ COMMIT -> TỰ PUSH CHO AI")
print("=" * 75)

# 2. Tự động kéo code mới nhất đã fix từ GitHub
print("\n[BƯỚC 1/4] Đang kéo mã nguồn mới nhất từ GitHub...")
subprocess.run("git pull origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 3. Chạy Pytest mở trình duyệt Chromium thật (Headed Mode)
print("\n[BƯỚC 2/4] ĐANG BẬT TRÌNH DUYỆT CHROMIUM THẬT TRÊN MÀN HÌNH...")
print("           (Hãy quan sát trình duyệt tự thao tác đo Web Vitals, ngắt mạng, đo RAM)")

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

# Chạy test và in trực tiếp ra màn hình cho bạn xem
process = subprocess.run(cmd, text=True)

print("\n" + "=" * 75)
print("📊 [BƯỚC 3/4] ĐÃ CHẠY XONG! BẮT ĐẦU TỰ ĐỘNG ĐÓNG GÓI BẰNG CHỨNG...")
print("=" * 75)

# 4. TỰ ĐỘNG GIT ADD, TỰ COMMIT, TỰ PUSH LÊN GITHUB
print("\n[BƯỚC 4/4] Đang tự động Git Add, Commit và Push lên GitHub cho Model 03 đọc...")
timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

# Add toàn bộ bằng chứng ảnh .png thật và file số liệu json/xml
subprocess.run("git add evidence/*.png evidence/*.json evidence/results_perf.xml", shell=True)

# Tự động commit với thông điệp có timestamp
commit_msg = f"test(perf): auto run headed tests and upload real png evidence [{timestamp}]"
subprocess.run(f'git commit -m "{commit_msg}"', shell=True)

# Tự động rebase và push lên nhánh tính năng
print("🚀 Đang đẩy dữ liệu lên GitHub...")
subprocess.run("git pull --rebase origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)
push_result = subprocess.run("git push origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

if push_result.returncode == 0:
    print("\n" + "=" * 75)
    print("✅ HOÀN TẤT 100%! ĐÃ TỰ ĐỘNG PUSH TOÀN BỘ ẢNH .PNG THẬT VÀ SỐ LIỆU LÊN GITHUB!")
    print("🤖 Model 03 đã có thể đọc được ngay trên GitHub mà bạn không cần gõ thêm lệnh nào!")
    print("=" * 75)
else:
    print("\n⚠️ Có thông báo từ Git, vui lòng kiểm tra lại kết nối mạng.")
