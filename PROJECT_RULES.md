# PROJECT_RULES — Thiên Hạ Kiêu Hùng

## 1. Quy trình mỗi task

### PLAN
- Đọc `PROJECT_RULES.md`, tài liệu kiến trúc liên quan, code hiện có.
- Nêu file sẽ tạo/sửa, phương án kỹ thuật, rủi ro, test & acceptance.
- Chờ người dùng phê duyệt.

### ACT
- Chỉ làm task đã duyệt; không mở rộng phạm vi.
- Không đổi kiến trúc, không sửa module không liên quan.
- Không xóa dữ liệu/migration cũ.
- Không tải model lớn khi chưa được đồng ý.

### VERIFY
- Chạy test phù hợp (`pytest`, `evennia test`).
- Kiểm tra lint/type nếu có.
- Chạy luồng tích hợp liên quan.
- Báo lỗi còn tồn tại, liệt kê file thay đổi.

### COMMIT
- Chỉ commit/push khi người dùng phê duyệt.
- Mỗi task một commit nhỏ, mô tả rõ.
- Không commit secret, model, save, `.venv`.

## 2. Git workflow

- Branch chính: `main`.
- Branch task: `task/<task-id>-<mô-tả>`.
- Commit message: `<Task-ID>: <mô tả ngắn>`.
- PR tiêu đề theo commit; mô tả gồm phạm vi, test, rủi ro.
- Không force-push, không amend commit đã push.

## 3. Test conventions

- Framework: `pytest`; integration: `evennia test`.
- Vị trí: `tests/`; tên file `test_*.py`; hàm `test_*`.
- Mỗi task có ít nhất 1 test; bugfix có test tái hiện.
- Không phụ thuộc mạng/model trong unit test.

## 4. Bảo mật

- Chỉ bind `127.0.0.1`; không mở port ngoài.
- Không log secret; không đưa API key vào frontend.
- AI không truy cập DB; mọi kết quả AI phải validate.
- Save nằm ngoài thư mục cài đặt.

## 5. Ranh giới

- Không sửa repo Streamlit/FastAPI cũ.
- Không commit khi chưa duyệt.
- Không tự chuyển task tiếp theo.