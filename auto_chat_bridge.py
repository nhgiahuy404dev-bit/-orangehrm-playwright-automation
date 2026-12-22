import os
import sys
import subprocess
import time

# 1. Đặt UTF-8 chuẩn cho Windows CMD để chống vỡ font
os.system("chcp 65001 >nul")
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONPATH"] = "."

print("=" * 75)
print("🚀 [100% TỰ ĐỘNG KHÉP KÍN] CHẠY BROWSER -> TỰ COMMIT -> TỰ PUSH CHO AI ĐỌC")
print("=" * 75)

# 2. Tự động kéo code mới nhất từ GitHub
print("\n[BƯỚC 1/4] Đang kéo mã nguồn mới nhất từ GitHub...")
subprocess.run("git pull origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

# 3. Chạy Pytest mở trình duyệt Chromium thật (Headed Mode)
print("\n[BƯỚC 2/4] ĐANG BẬT TRÌNH DUYỆT CHROMIUM THẬT TRÊN MÀN HÌNH...")
print("           (Quan sát trình duyệt tự thao tác đo Web Vitals, ngắt mạng, đo RAM)")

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

# Chạy test và đồng thời ghi log vào file evidence/latest_terminal_log.txt để AI đọc
with open("evidence/latest_terminal_log.txt", "w", encoding="utf-8") as log_file:
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in process.stdout:
        sys.stdout.write(line)
        log_file.write(line)
    process.wait()

print("\n" + "=" * 75)
print(f"📊 [BƯỚC 3/4] TEST ĐÃ CHẠY XONG! (Mã thoát: {process.returncode})")
print("=" * 75)

# 4. TỰ ĐỘNG GIT ADD, TỰ COMMIT, TỰ PUSH TẤT CẢ LÊN GITHUB
print("\n[BƯỚC 4/4] Đang tự động Git Add, Commit và Push toàn bộ log & ảnh lên GitHub...")
timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

# Add toàn bộ bằng chứng ảnh .png thật, file log text và file số liệu json/xml
subprocess.run("git add evidence/*.png evidence/*.json evidence/results_perf.xml evidence/latest_terminal_log.txt", shell=True)

commit_msg = f"test(perf): auto upload terminal execution log and real png evidence [{timestamp}]"
subprocess.run(f'git commit -m "{commit_msg}"', shell=True)

print("🚀 Đang đẩy dữ liệu lên GitHub...")
subprocess.run("git pull --rebase origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)
push_result = subprocess.run("git push origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE", shell=True)

if push_result.returncode == 0:
    print("\n" + "=" * 75)
    print("✅ HOÀN TẤT 100%! ĐÃ TỰ ĐỘNG PUSH TOÀN BỘ LOG CHẠY VÀ ẢNH .PNG LÊN GITHUB!")
    print("👉 Bây giờ bạn chỉ cần quay lại cửa sổ Chat và nói: 'đọc đi'!")
    print("   AI sẽ vào file latest_terminal_log.txt đọc từng dòng log thực tế vừa chạy trên máy bạn!")
    print("=" * 75)
else:
    print("\n⚠️ Có thông báo từ Git, vui lòng kiểm tra lại kết nối mạng.")
