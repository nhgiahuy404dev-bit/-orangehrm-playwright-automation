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

REM 4. Khởi chạy Playwright: VỪA HIỂN THỊ CỬA SỔ TRÌNH DUYỆT THẬT, VỪA XUẤT LOG
echo.
echo [2/4] ĐANG BẬT CỬA SỔ TRÌNH DUYỆT CHROMIUM TRỰC TIẾP TRÊN MÀN HÌNH...
echo       (Bạn sẽ nhìn thấy chuột tự click và tự điền form trên OrangeHRM)
echo.

REM Chạy trực tiếp hiển thị màn hình trình duyệt (Headed Mode)
pytest tests/test_adv_state_transition.py -k test_adv_state_001_candidate_lifecycle -v -s --headed --junitxml=evidence/results.xml

REM Lưu log chạy vào file để đồng bộ cho AI
echo [TEST COMPLETED] > run_result.log
echo Execution finished on local machine >> run_result.log

REM 5. Tự động commit log và ảnh .png thật lên Git để Model 03 tự đọc
echo.
echo [3/4] Đang tự động gửi kết quả và ảnh .png thật lên GitHub cho Model 03...
git add run_result.log evidence/*.png evidence/results.xml
git commit -m "test: auto upload real execution log and browser png screenshots"
git push origin feature/QA-ADV-EXPLORATORY-STATE-INTEGRATION-SUITE

echo.
echo ======================================================================
echo   ✅ HOÀN TẤT! Model 03 đã có thể tự động đọc kết quả trên GitHub.
echo ======================================================================
pause
