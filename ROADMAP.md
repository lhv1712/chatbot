# ROADMAP — Thiên Hạ Kiêu Hùng

**Ngày:** 02/12/2026

## 1. Nguyên tắc

- Game chạy được khi AI tắt.
- Evennia/Python là nguồn dữ liệu có thẩm quyền.
- AI chỉ sinh nội dung, không đổi state.
- Chỉ bind localhost; save ngoài thư mục cài đặt.
- Mỗi task có phạm vi, nghiệm thu, test riêng; không tự commit.

## 2. Các phase

| Phase | Mục tiêu | Đầu ra chính | Phụ thuộc |
|---|---|---|---|
| **P00** Kiểm toán & chuẩn hóa | Chốt hiện trạng, kiến trúc, quy ước | AUDIT, ARCHITECTURE, ROADMAP, TASKS, PROJECT_RULES, CI | — |
| **P01** Evennia Core | Game server local đầu tiên | Project Evennia, room/exit/command, web client | P00 |
| **P02** Game Engine | Logic không phụ thuộc AI | Character, stats, cultivation, combat, inventory | P01 |
| **P03** World Engine | Thế giới mở | Region/location, NPC, map, faction, world time | P02 |
| **P04** Importer & Canonical | Đưa dữ liệu truyện vào game | Importer, canonical đã duyệt | P01, P03 |
| **P05** Quest & Timeline | Nhiệm vụ, tiến triển | Quest state machine, rewards, timeline | P02, P03 |
| **P06** AI Game Master | AI local | llama.cpp, AI Gateway, prompt/RAG, fallback | P02, P04 |
| **P07** Local Web Client | Frontend RPG | Story panel, dashboard, map, inventory, quest | P01, P05 |
| **P08** Windows Launcher | Khởi động desktop | PySide6 launcher, process manager, backup | P06, P07 |
| **P09** Packaging & Release | Bộ cài Windows | Installer, offline test, upgrade test | P08 |

## 3. MVP (mục 13 kế hoạch)

1 nhân vật tự tạo → 1 khu khởi đầu → 3–5 địa điểm → 3 NPC → thuộc tính → 1 cảnh giới + tu vi → 1 quest chính + vài phụ → chiến đấu đơn giản → hội thoại AI → story panel + dashboard → launcher start/stop → SQLite save/load.

Vòng lặp đạt: **Tạo nhân vật → khám phá → gặp NPC → trò chuyện → nhận quest → chiến đấu/thu thập → hoàn thành → lưu → thoát → tiếp tục.**

## 4. Mốc kiểm thử

- P01: browser kết nối local, đăng nhập, di chuyển.
- P02: tạo nhân vật, xem thuộc tính, tu luyện, chiến đấu, item.
- P04: import idempotent, có provenance.
- P06: AI tắt vẫn chơi; AI trả JSON hợp lệ.
- P08: Start/Stop/Continue; backup/restore.
- P09: cài đặt offline, upgrade không mất save.

## 5. Tiến độ hiện tại

- P00: Completed (T01–T04).
- P01: Completed (Evennia core local, localhost-only, web client OK).
- P02: Completed (stats, cultivation, deterministic combat, inventory, trade, save/load).
- P03: Completed (327 locations, 365 NPC, 15 factions, map, world time/event).
- P04: Completed (401 quests, 95 offices, 1075 timeline/events; review PASS).
- P05: Completed (quest state machine, objectives, rewards, timeline events).
- P06: Completed (AI gateway, RAG, memory, dialogue, quest proposal, benchmark 10/10; LoRA skipped).
- P07: Completed (SPA /game, REST state, WebSocket, reconnect, AI toggle).
- P08: Completed (PySide6 full launcher, health, backup, auto-update).
- P09: Completed (PyInstaller/Inno scripts, portable/no-registry, model setup guide).