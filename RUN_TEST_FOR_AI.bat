@echo off
chcp 65001 >nul
echo ======================================================================
echo   🚀 QA AUTOMATION - CHẠY TEST TRÌNH DUYỆT THẬT & TỰ ĐỘNG BÁO CHO AI
echo ======================================================================

REM 1. Đặt đường dẫn làm việc
set PYTHONPATH=.

REM 2. Kéo code mới nhất từ GitHub
echo.
echo [1/4] Đang cập nhật code mới nhất từ GitHub...
git pull origin feature/QA-ADV-EXPLORATORY-STATE-INTEGRATION-SUITE

REM 3. Tạo thư mục chứa bằng chứng ảnh thật
if not exist evidence mkdir evidence

REM 4. Khởi chạy Playwright trên trình duyệt Chromium thật (Headed)
echo.
echo [2/4] Đang bật trình duyệt Chromium thật trên màn hình của bạn...
echo       (Hãy quan sát trình duyệt tự thao tác trên web OrangeHRM)
pytest tests/test_adv_state_transition.py -k test_adv_state_001_candidate_lifecycle -v -s > run_result.log 2>&1

REM 5. Hiển thị kết quả ra màn hình CMD cho bạn xem
echo.
echo [3/4] KẾT QUẢ THỰC THI TRÊN TERMINAL:
echo ----------------------------------------------------------------------
type run_result.log
echo ----------------------------------------------------------------------

REM 6. Tự động commit log và ảnh .png thật lên Git để Model 03 tự đọc
echo.
echo [4/4] Đang tự động gửi kết quả và ảnh .png thật lên GitHub cho Model 03...
git add run_result.log evidence/*.png
git commit -m "test: auto upload real execution log and browser png screenshots"
git push origin feature/QA-ADV-EXPLORATORY-STATE-INTEGRATION-SUITE

echo.
echo ======================================================================
echo   ✅ HOÀN TẤT! Model 03 đã có thể tự động đọc kết quả trên GitHub.
echo ======================================================================
pause
