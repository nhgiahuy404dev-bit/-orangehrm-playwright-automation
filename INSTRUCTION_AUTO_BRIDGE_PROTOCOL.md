# QUY TRÌNH & ĐẶC TẢ GIAO THỨC AUTO CHAT BRIDGE (BRIDGE PROTOCOL INSTRUCTION)

## 1. TẠI SAO `auto_chat_bridge.py` PHẢI ĐẢM NHẬN TRỌN GÓI: CHẠY TEST + GHI LOG + COMMIT & PUSH EVIDENCE?

Trong hệ thống kiểm thử đa tác tử AI (Multi-Agent QA System), việc tách rời môi trường thực thi (Local Terminal) và môi trường phân tích/quản lý (Cloud AI Orchestrator) thường dẫn đến rủi ro:
1. **Rủi ro mất tính toàn vẹn (Loss of Evidence):** Nếu người dùng chạy test cục bộ nhưng quên `git add`, `git commit` và `git push`, các file ảnh `.png` thực tế chỉ nằm ở máy cá nhân (`D:\Workspace\AI_Agents\evidence\`). AI trên Cloud sẽ không truy cập được ảnh thật.
2. **Nguyên tắc "Zero-Missing Visual Evidence":** Để ngăn chặn việc báo cáo kết quả giả tạo (fake PASS), Model 04 (Reviewer) và Model 05 (Orchestrator) chỉ chấp nhận kết quả kiểm thử khi có đường dẫn ảnh thật trên GitHub (`https://raw.githubusercontent.com/...`).
3. **Tự động hóa khép kín (End-to-End Closed Loop):** Người dùng chỉ cần gõ đúng 01 câu lệnh duy nhất:
   `python auto_chat_bridge.py`
   Toàn bộ chu trình từ: Khởi chạy trình duyệt thật $\rightarrow$ Inject Draw Box/Focus $\rightarrow$ Chụp ảnh $\rightarrow$ Ghi log $\rightarrow$ Đẩy trực tiếp lên nhánh Git được thực hiện hoàn toàn tự động trong một lần chạy.

---

## 2. QUY CHUẨN CÁC BƯỚC THỰC THI BÊN TRONG `auto_chat_bridge.py`

Mỗi lần `auto_chat_bridge.py` được kích hoạt, nó bắt buộc phải tuần tự hoàn thành 4 nhiệm vụ:

### BƯỚC 1: KHỞI TẠO & THỰC THI PLAYWRIGHT
- Tạo thư mục `evidence/` nếu chưa có.
- Gọi lệnh Pytest thực thi bộ kịch bản E2E:
  `python -m pytest suites/test_orangehrm_e2e_full_suite.py -v -s --junitxml=evidence/results_perf.xml`
- Mở trình duyệt Chromium thực tế để người dùng quan sát trực quan từng tương tác.

### BƯỚC 2: GHI VẾT NHẬT KÝ THỰC (REAL EXECUTION LOGGING)
- Không chỉ in ra màn hình Terminal (STDOUT/STDERR), script bắt buộc chuyển hướng toàn bộ stream log vào 2 tệp:
  - `evidence/latest_terminal_log.txt`: Nhật ký chi tiết của phiên chạy mới nhất.
  - `evidence/run_result.log`: Tệp lưu vết lịch sử phục vụ đối soát.

### BƯỚC 3: KIỂM KÊ BẰNG CHỨNG TRỰC QUAN (VISUAL EVIDENCE AUDIT)
- Quét toàn bộ thư mục `evidence/` để đếm và in ra danh sách các file ảnh `.png`.
- Đối chiếu xem có đủ tối thiểu 15 file ảnh bằng chứng chuẩn tương ứng với 15 Test Cases hay không:
  1. `01_auth_login_success.png`
  2. `02_auth_login_invalid_credential.png`
  3. `03_auth_login_empty_validation.png`
  4. `04_dash_overview_and_navigation.png`
  5. `05_pim_add_employee_success.png`
  6. `06_pim_update_personal_details_persistence.png`
  7. `07_pim_search_employee_by_id.png`
  8. `08_pim_search_reset_filter.png`
  9. `09_leave_apply_success.png`
  10. `10_leave_my_leave_status_check.png`
  11. `11_leave_apply_validation_error.png`
  12. `12_recruit_add_candidate_success.png`
  13. `13_recruit_shortlist_state_transition.png`
  14. `14_admin_search_system_users.png`
  15. `15_directory_search_employee_card.png`

### BƯỚC 4: TỰ ĐỘNG ĐỒNG BỘ LÊN REMOTE GIT (AUTO GIT SYNC)
- Tự động phát hiện tên nhánh hiện tại:
  `git rev-parse --abbrev-ref HEAD`
- Thực hiện thêm các tệp evidence vào staging:
  `git add evidence/`
- Tự động tạo commit với timestamp:
  `git commit -m "chore(evidence): upload real browser test execution logs and visual evidence screenshots [YYYY-MM-DD HH:MM:SS]"`
- Đẩy trực tiếp lên remote repository:
  `git push origin <branch>`
- In ra đường link xác thực trên GitHub để người dùng và AI Agent có thể kiểm tra ngay lập tức.

---

## 3. HƯỚNG DẪN DÀNH CHO TESTER / USER
Khi QA Orchestrator ra thông báo kích hoạt Stage 03, Tester chỉ cần mở Terminal tại thư mục dự án và thực hiện:
```cmd
git pull origin feat/orangehrm-e2e-real-user-workflows
python auto_chat_bridge.py
```
Sau khi dòng chữ `>>> [THÀNH CÔNG] ĐÃ ĐẨY BẰNG CHỨNG VÀ LOG THỰC TẾ LÊN GITHUB! <<<` xuất hiện, toàn bộ dữ liệu đã sẵn sàng trên Git để Model 02 cập nhật Pull Request và Model 04 tiến hành Review phát hành.
