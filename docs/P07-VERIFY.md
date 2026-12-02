# P07 — Local Web Client: Kết quả

**Ngày:** 02/12/2026

## 1. SPA

- `GET /game/` → SPA `web/templates/game/index.html` + `web/static/game/{app.js,style.css}` (vanilla, dark, desktop-first).
- Panels: story log, status, map (text exits), inventory, quest journal, AI toggle, connection badge.
- WebSocket Evennia `/webclient/socket` (protocol `[cmdname,args,kwargs]`), auto-reconnect 3s ×5, fetch lại state.
- AI toggle gửi `ai on|off`; narrative gửi `narrative`.

## 2. API

- `GET /game/api/state` (login required) trả `{char, room, exits, inventory, quests, ai_enabled}`.
- Anonymous → redirect login.

## 3. Test

- `evennia test --settings settings.py .` → **26 tests OK** (redirect anonymous, API state with puppet).
- `pytest` → **1 passed**.

## 4. Kết luận

P07 PASS: SPA tại /game, REST state + WebSocket realtime, reconnect, AI toggle. Chưa map đồ họa/mobile. Sẵn sàng P08 launcher.