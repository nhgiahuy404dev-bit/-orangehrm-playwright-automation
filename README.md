# AI QA Agent System

Hệ thống điều phối 5 Model QA cho Windows, sử dụng LibreChat/Bado AI browser session,
Playwright và workflow state JSON.

## Khởi chạy

```powershell
cd D:\Workspace\AI_Agents
python -m pip install -r requirements.txt
python -m playwright install chromium
python main.py
```

Lần đầu chạy, cửa sổ trình duyệt sẽ mở trang `https://ai.bado.vn`.
Đăng nhập bằng tài khoản công ty. Phiên đăng nhập được lưu trong
`workspace/.librechat_profile/`.

## Cách hoạt động

1. MODEL 01 phân tích request và tạo Test Case.
2. Engine dừng tại gate 1 chờ duyệt.
3. MODEL 02 kiểm tra Git và chuẩn bị kế hoạch.
4. Engine dừng tại gate 2.
5. MODEL 03 thực thi smoke test Playwright thực tế.
6. Engine dừng tại gate 3.
7. MODEL 04 review độc lập.
8. Commit, push, PR và merge đều yêu cầu approval riêng.

Không thực hiện commit/push/PR/merge khi chưa có Git repository và authorization.

## Trạng thái workflow

Mỗi Request tạo một file:

```text
workspace/workflow_state/REQ-*.json
```

Resume trạng thái bằng:

```powershell
python main.py --resume REQ-20261219-120118-424f21
```

## Kiểm thử

```powershell
python -m compileall -q main.py orchestrator agents tests
python -m pytest -q tests/test_orangehrm_login.py --browser chromium --headed
```

## Phân quyền

- Model 02 chỉ quản lý branch/commit/push/PR.
- Model 04 là người duyệt merge.
- Cả 4 thao tác Git/GitHub đều mặc định bị chặn.
- Không lưu API key trong chat, log hoặc source control.
