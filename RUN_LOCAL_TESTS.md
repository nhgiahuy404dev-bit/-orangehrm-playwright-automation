# HƯỚNG DẪN THỰC THI CHẠY TRÌNH DUYỆT THẬT & XUẤT ẢNH PNG BẰNG CHỨNG
Mã nguồn kiểm thử tự động hóa nâng cao OrangeHRM (Page Object Model, Playwright, Pytest) đã được chuẩn bị đầy đủ trên branch:
`feature/QA-ADV-EXPLORATORY-STATE-INTEGRATION-SUITE`

## 1. Yêu cầu môi trường
- Python 3.10+
- Trình duyệt Chromium

## 2. Các bước khởi chạy để chụp ảnh thực tế 100% từ website
Chạy các lệnh sau trên terminal của máy tính:

```bash
# 1. Clone repository về máy
git clone https://github.com/nhgiahuy404dev-bit/-orangehrm-playwright-automation.git
cd -orangehrm-playwright-automation

# 2. Chuyển sang nhánh kiểm thử nâng cao
git checkout feature/QA-ADV-EXPLORATORY-STATE-INTEGRATION-SUITE

# 3. Cài đặt các thư viện cần thiết
pip install -r requirements.txt

# 4. Cài đặt trình duyệt Playwright Chromium
playwright install chromium

# 5. Chạy kiểm thử có hiển thị trình duyệt thật (Headed mode)
pytest tests/ -v -s
```

## 3. Vị trí lưu hình ảnh thực tế
Trong quá trình chạy, các file ảnh chụp màn hình nhị phân `.png` thật 100% kèm Draw Box (#10B981) và Test Focus (#E11D48) sẽ được tự động xuất vào thư mục:
`evidence/`
Ví dụ:
- `evidence/TC_AUTH_001_dashboard_verified.png`
- `evidence/TC_ADV_STATE_001_hired_status_locked.png`
- `evidence/TC_ADV_INT_001_directory_reflection.png`

Sau đó, bạn có thể chạy lệnh `git add evidence/*.png && git commit -m "test: add real browser screenshots" && git push` để đưa toàn bộ ảnh thật lên GitHub PR #5.
