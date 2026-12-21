# Evidence - Test Execution Visual Artifacts

Tập tin ghi nhận bằng chứng kiểm thử trực quan (Visual Artifacts), mô tả Draw Box, Test Focus và Playwright trace tương ứng cho từng Test Case ID.

| TC ID | Test Case | Status | Visual Evidence File | Annotation Type | Kết quả kiểm tra |
|---|---|:---:|---|---|---|
| **TC_AUTH_001** | Valid login with demo credentials | **PASS** | `evidence/TC_AUTH_001_dashboard_verified.png` | Draw Box (`#00FF00`) | Đăng nhập thành công, chuyển hướng `/dashboard/index`, đóng khung header Dashboard |
| **TC_AUTH_002** | Reject invalid password with alert | **PASS** | `evidence/TC_AUTH_002_alert_invalid_credentials.png` | Draw Box (`#FF0000`) | Hiển thị alert banner "Invalid credentials", đóng khung viền đỏ |
| **TC_AUTH_003** | Empty credentials trigger inline 'Required' | **PASS** | `evidence/TC_AUTH_003_inline_required_displayed.png` | Draw Box (`#FF0000`) | 2 nhãn "Required" hiển thị dưới ô input Username & Password |
| **TC_AUTH_004** | Logout & Session Invalidation | **PASS** | `evidence/TC_AUTH_004_session_logged_out.png` | Test Focus (`#FFA500`) | Mở user dropdown, click Logout, session bị xóa và quay về login page |
| **TC_AUTH_005** | Unauthenticated direct access redirected | **PASS** | `evidence/traces/trace.zip` | Route Guard / Playwright Trace | Chặn truy cập trực tiếp URL Dashboard khi chưa auth, redirect về Login |
