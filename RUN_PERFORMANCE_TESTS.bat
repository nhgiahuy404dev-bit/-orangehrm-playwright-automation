@echo off
chcp 65001 >nul
echo ======================================================================
echo   🚀 QA MISSION 03: RUN PERFORMANCE & RELIABILITY PLAYWRIGHT TESTS
echo ======================================================================

set PYTHONPATH=.

echo.
echo [1/4] Kéo mã nguồn mới nhất từ nhánh feature...
git pull origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE

if not exist evidence mkdir evidence

echo.
echo [2/4] KHỞI CHẠY KIỂM THỬ HIỆU NĂNG & ĐỘ TIN CẬY TRÊN TRÌNH DUYỆT THẬT (HEADED)...
echo       (Quan sát trình duyệt đo Web Vitals, ngắt mạng thử nghiệm, đo RAM)
echo.

pytest tests/test_perf_vitals.py tests/test_perf_network_resilience.py tests/test_perf_memory_endurance.py -v -s --headed --junitxml=evidence/results_perf.xml

echo.
echo [3/4] TỰ ĐỘNG LƯU TRỮ VÀ GỬI BẰNG CHỨNG ẢNH THẬT .PNG & METRICS LÊN GITHUB...
git add evidence/*.png evidence/*.json evidence/results_perf.xml
git commit -m "perf: upload real browser png evidence and CDP performance metrics"
git push origin feature/QA-MISSION-03-PERFORMANCE-RELIABILITY-SUITE

echo.
echo ======================================================================
echo   ✅ HOÀN TẤT! Model 03 đã cập nhật toàn bộ kết quả lên GitHub.
echo ======================================================================
pause
