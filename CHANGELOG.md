# Changelog

## v0.2.0 — Gameplay Update

Thêm 6 hệ thống gameplay mới (vẫn chơi được khi AI tắt):

- **Tu luyện & đột phá**: lệnh `cultivate` sinh tu vi; `breakthrough` đột phá cảnh giới theo tỉ lệ (thuộc tính + RNG seed); thất bại mất một phần tu vi, không chết.
- **Cửa hàng NPC**: mua/bán qua UI (modal Cửa hàng) ngoài lệnh `buy`/`sell`.
- **Chiến đấu & loot**: địch đánh trả mỗi vòng; kỹ năng có tiêu hao mana/HP + cooldown; HP về 0 → gục ngã, hồi sinh tại điểm khởi đầu, mất 10% vàng (không mất item); thắng → rơi loot theo `loot.json`.
- **Danh vọng faction**: lưu danh vọng theo 15 faction; chế tạo cộng danh vọng Dương gia.
- **Chế tạo / luyện đan**: công thức trong `recipes.json`, dùng nguyên liệu + vàng để tạo vật phẩm.
- **Quest hằng ngày & world event**: quest lặp lại theo ngày thế giới (`daily.json`), làm mới khi `world advance`.

Sửa lỗi kèm theo:
- Upload model `.gguf` lớn (1–2 GB) không còn `TypeError: Failed to fetch` (tắt `DATA_UPLOAD_MAX_MEMORY_SIZE`).
- Thông báo lỗi mạng rõ ràng hơn cho upload model.

## v0.1.0 — Portable

- Bản portable relocatable (CPython embeddable + Evennia + PySide6 + game dir).
- Web-owned local model runner (`ai/llama.py`), cấu hình AI trong modal.