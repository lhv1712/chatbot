"""P07 web views: SPA + read-only state API + character creation."""

import json
import logging
import os

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.http import JsonResponse
from django.shortcuts import redirect, render

from evennia.accounts.models import AccountDB

import game_data
from typeclasses.characters import Character
from typeclasses.exits import Exit
from typeclasses.items import Item
from typeclasses.quests import Quest
from typeclasses.rooms import Room
from typeclasses.worldstate import get_world_state

GUEST_BACKEND = "evennia.web.utils.backends.CaseInsensitiveModelBackend"

logger = logging.getLogger(__name__)

from ai import gateway  # noqa: E402


def _plain(obj):
    """Recursively convert Evennia SaverList/SaverDict to plain list/dict."""
    if isinstance(obj, dict):
        return {k: _plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_plain(v) for v in obj]
    cls = obj.__class__.__name__
    if cls == "_SaverDict":
        return {k: _plain(v) for k, v in obj.items()}
    if cls == "_SaverList":
        return [_plain(v) for v in obj]
    return obj


def _has_model():
    try:
        from ai import llama

        return bool(llama.list_models())
    except Exception:
        return False


def _daily_state(char):
    qmap = {q["id"]: q.get("title") for q in game_data.quests()}
    quests = char.db.quests or {}
    out = []
    for d in game_data.daily():
        qid = d.get("quest_id")
        state = quests.get(qid) or {}
        out.append(
            {
                "id": qid,
                "title": qmap.get(qid, qid),
                "status": state.get("status", "available"),
            }
        )
    return out


def _ensure_puppet_lock(char, account):
    """Grant the account permission to puppet its character."""
    try:
        cur = char.locks.get("puppet") or ""
    except Exception:
        cur = ""
    if f"pid({account.id})" not in cur:
        char.locks.add(f"puppet:pid({account.id})")


def _link_webclient(request, account):
    """Link the Django session to the Evennia webclient (auto-login on WS).

    The webclient WS reads webclient_authenticated_uid from the Django session.
    The shared-login middleware runs before the view, so when we log the guest
    in inside the view we must set these keys ourselves (mirror the middleware).
    """
    s = request.session
    if not s.session_key:
        s.save()
    s["webclient_authenticated_uid"] = account.id
    s["webclient_authenticated_nonce"] = (s.get("webclient_authenticated_nonce", 0) + 1) % 33
    # Ensure the WS session auto-puppets the active character on login.
    char = _active_char(account)
    if char:
        account.db._last_puppet = char
        _ensure_puppet_lock(char, account)


def _auto_guest(request):
    if not request.user.is_authenticated:
        guest = AccountDB.objects.filter(username="guest").first()
        if guest:
            login(request, guest, backend=GUEST_BACKEND)
            _link_webclient(request, guest)
            return True
    else:
        _link_webclient(request, request.user)
    return request.user.is_authenticated


def game(request):
    _auto_guest(request)
    return render(request, "game/index.html", {"browser_sessid": request.session.session_key})


def guest_play(request):
    _auto_guest(request)
    return redirect("game")


def guest_login(request):
    guest = AccountDB.objects.filter(username="guest").first()
    if guest:
        login(request, guest, backend=GUEST_BACKEND)
        _link_webclient(request, guest)
        return redirect(request.GET.get("next") or "game")
    return LoginView.as_view()(request)


def _active_char(account):
    cid = account.db.active_char_id
    if cid:
        char = Character.objects.filter(id=cid, db_account=account).first()
        if char:
            return char
    return Character.objects.filter(db_account=account).first()


@login_required
def game_state(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)

    world_map = {loc["id"]: loc.get("name") for loc in game_data.world().get("locations", [])}
    item_map = {it["id"]: it for it in game_data.items()}
    quest_map = {q["id"]: q.get("title") for q in game_data.quests()}
    npc_name_map = {n["id"]: n.get("name") for n in game_data.npcs()}
    from ai import llama

    local_ready = llama.is_ready()

    exits = []
    if char.location:
        for e in Exit.objects.filter(db_location=char.location):
            dest = None
            if e.db_destination_id:
                from evennia.objects.models import ObjectDB

                dest = ObjectDB.objects.filter(id=e.db_destination_id).first()
            exits.append({"direction": e.key, "to": (world_map.get(dest.key) or dest.key) if dest else None})

    quests = []
    for qid, state in (char.db.quests or {}).items():
        quests.append(
            {
                "id": qid,
                "title": quest_map.get(qid, qid),
                "status": state.get("status"),
                "stage": state.get("stage", 1),
            }
        )

    stats = char.effective_stats()
    realm = char.realm_data()

    from typeclasses.quests import Quest

    npcs = []
    for npc in [c for c in Character.objects.all() if c.db.is_npc]:
        loc_key = npc.location.key if npc.location else None
        here = bool(npc.db_location_id and char.db_location_id and npc.db_location_id == char.db_location_id)
        offers = []
        if here:
            for qid in npc.db.quest_ids or []:
                q = Quest.objects.filter(db_key=qid).first()
                if q and q.is_available(char):
                    offers.append({"id": qid, "title": quest_map.get(qid, qid)})
        npcs.append(
            {
                "id": npc.id,
                "name": npc_name_map.get(npc.key) or npc.name,
                "location": world_map.get(loc_key) or (npc.location.name if npc.location else "?"),
                "here": here,
                "quests": offers,
            }
        )

    return JsonResponse(
        {
            "char": {
                "name": char.name,
                "realm": realm.get("name", char.realm),
                "exp": char.exp,
                "exp_to_next": char.exp_to_next(),
                "gold": char.gold,
                "stats": stats,
                "cultivation": char.cultivation,
                "cultivation_max": char.cultivation_max(),
                "mana": char.mana,
                "max_mana": char.max_mana,
            },
            "room": {
                "key": char.location.key if char.location else None,
                "name": (world_map.get(char.location.key) or char.location.name) if char.location else None,
                "description": (char.location.db.description if char.location else "") or "",
                "region_id": (char.location.db.region_id if char.location else None),
            },
            "exits": exits,
            "inventory": [
                {
                    "id": i,
                    "name": (item_map.get(i) or {}).get("name", i),
                    "type": (item_map.get(i) or {}).get("type"),
                    "stats": (item_map.get(i) or {}).get("stats") or {},
                    "price": (item_map.get(i) or {}).get("price") or 0,
                    "description": (item_map.get(i) or {}).get("description") or "",
                }
                for i in char.inventory
            ],
            "quests": quests,
            "npcs": npcs,
            "reputation": _plain(char.reputation),
            "materials": _plain(char.materials),
            "spawn": char.spawn,
            "daily": _daily_state(char),
            "ai_enabled": bool(getattr(settings, "AI_ENABLED", False)),
            "ai_local_ready": bool(local_ready),
            "ai_has_model": _has_model(),
        }
    )


@login_required
def game_characters(request):
    account = request.user
    active = _active_char(account)
    chars = Character.objects.filter(db_account=account)
    return JsonResponse(
        {
            "characters": [
                {"id": c.id, "name": c.name, "active": bool(active and c.id == active.id)}
                for c in chars
            ],
            "active_id": active.id if active else None,
            "origins": game_data.player().get("origins", []),
            "attribute_points": game_data.player().get("attribute_points", 5),
        }
    )


@login_required
def game_create(request):
    account = request.user
    try:
        data = json.loads(request.body or "{}")
    except Exception:
        return JsonResponse({"error": "JSON không hợp lệ"}, status=400)

    name = (data.get("name") or "").strip()
    origin_id = data.get("origin") or ""
    attrs = data.get("attrs") or {}
    if not (2 <= len(name) <= 20):
        return JsonResponse({"error": "Tên phải 2–20 ký tự."}, status=400)
    if Character.objects.filter(db_account=account, db_key__iexact=name).exists():
        return JsonResponse({"error": "Tên đã tồn tại."}, status=400)

    origins = {o["id"]: o for o in game_data.player().get("origins", [])}
    if origin_id not in origins:
        return JsonResponse({"error": "Origin không hợp lệ."}, status=400)

    points = int(game_data.player().get("attribute_points", 5))
    keys = ["atk", "def", "speed", "intelligence", "leadership"]
    used = 0
    for k in keys:
        try:
            v = int(attrs.get(k, 0))
        except Exception:
            return JsonResponse({"error": f"Điểm {k} không hợp lệ."}, status=400)
        if v < 0:
            return JsonResponse({"error": f"Điểm {k} phải >= 0."}, status=400)
        used += v
    if used > points:
        return JsonResponse({"error": f"Chỉ có {points} điểm."}, status=400)

    base = dict(game_data.base_stats())
    bonus = origins[origin_id].get("bonus", {})
    stats = {
        "hp": base.get("hp", 100) + bonus.get("hp", 0),
        "atk": base.get("atk", 10) + bonus.get("atk", 0) + int(attrs.get("atk", 0)),
        "def": base.get("def", 8) + bonus.get("def", 0) + int(attrs.get("def", 0)),
        "speed": base.get("speed", 10) + bonus.get("speed", 0) + int(attrs.get("speed", 0)),
        "intelligence": base.get("intelligence", 10) + bonus.get("intelligence", 0) + int(attrs.get("intelligence", 0)),
        "leadership": base.get("leadership", 5) + bonus.get("leadership", 0) + int(attrs.get("leadership", 0)),
    }
    stats["max_hp"] = stats["hp"]

    start = Room.objects.filter(db_key="duong-phu").first()
    char = Character.objects.create(
        db_key=name,
        db_typeclass_path="typeclasses.characters.Character",
        db_location=start,
        db_home=start,
    )
    char.account = account
    _ensure_puppet_lock(char, account)
    char.db.stats = stats
    char.db.realm = game_data.player().get("start_realm", "realm-1")
    char.db.exp = 0
    char.db.gold = 0
    char.db.inventory = []
    char.db.equipment = {"weapon": None, "armor": None}
    char.db.traits = []
    char.db.quests = {}
    char.db.flags = {}

    starter = game_data.player().get("start_items") or ["oi-thuong-han-hai"]
    for item_id in starter:
        if Item.objects.filter(db_key=item_id).exists():
            char.add_item(item_id)
    char.save()

    account.db.active_char_id = char.id
    account.db._last_puppet = char
    account.save()

    state = get_world_state()
    if state:
        events = list(state.db.world_events or [])
        events.append(
            {
                "day": state.db.day,
                "type": "char_create",
                "message": f"tạo nhân vật {name}",
                "quest_id": None,
            }
        )
        state.db.world_events = events

    return JsonResponse({"ok": True, "char_id": char.id, "name": name})


@login_required
def ai_custom_origin(request):
    """Xử lý mô tả xuất thân custom bằng AI, trả về bonus stats."""
    if request.method != "POST":
        return JsonResponse({"error": "Chỉ hỗ trợ POST."}, status=405)
    try:
        data = json.loads(request.body or "{}")
        description = (data.get("description") or "").strip()
    except Exception:
        return JsonResponse({"error": "JSON không hợp lệ."}, status=400)
    if not description:
        return JsonResponse({"error": "Vui lòng nhập mô tả xuất thân."}, status=400)
    result = gateway.process_custom_origin(description)
    return JsonResponse(result)


@login_required
def game_activate(request):
    account = request.user
    try:
        data = json.loads(request.body or "{}")
        char_id = int(data.get("char_id"))
    except Exception:
        return JsonResponse({"error": "char_id không hợp lệ."}, status=400)
    char = Character.objects.filter(id=char_id, db_account=account).first()
    if not char:
        return JsonResponse({"error": "Không có nhân vật."}, status=404)
    account.db.active_char_id = char.id
    account.db._last_puppet = char
    account.save()
    return JsonResponse({"ok": True, "active_id": char.id})


# ----------------------------------------------------------------------
# P10 import / export
# ----------------------------------------------------------------------

_EXPORT_FORMAT = "thienha-character"
_EXPORT_VERSION = 1
_STAT_KEYS = ["hp", "max_hp", "atk", "def", "speed", "intelligence", "leadership"]


def _clamp_int(value, low=0, high=99999):
    try:
        v = int(value)
    except (TypeError, ValueError):
        return low
    return max(low, min(high, v))


def _char_to_dict(char):
    return _plain(
        {
            "name": char.name,
            "realm": char.realm,
            "exp": char.exp,
            "gold": char.gold,
            "stats": dict(char.stats),
            "inventory": list(char.inventory),
            "equipment": dict(char.equipment),
            "traits": list(char.db.traits or []),
            "quests": dict(char.db.quests or {}),
            "flags": dict(char.db.flags or {}),
            "location": char.location.key if char.location else None,
        }
    )


@login_required
def game_export(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    from datetime import datetime, timezone

    return JsonResponse(
        {
            "format": _EXPORT_FORMAT,
            "version": _EXPORT_VERSION,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "character": _char_to_dict(char),
        }
    )


@login_required
def game_import(request):
    account = request.user
    if len(request.body or b"") > 1_000_000:
        return JsonResponse({"error": "File quá lớn (tối đa 1 MB)."}, status=413)
    try:
        payload = json.loads(request.body or "{}")
    except Exception:
        return JsonResponse({"error": "JSON không hợp lệ."}, status=400)
    if not isinstance(payload, dict) or payload.get("format") != _EXPORT_FORMAT:
        return JsonResponse({"error": "Định dạng không hợp lệ."}, status=400)
    if int(payload.get("version", 0)) != _EXPORT_VERSION:
        return JsonResponse({"error": "Phiên bản không hỗ trợ."}, status=400)
    data = payload.get("character")
    if not isinstance(data, dict):
        return JsonResponse({"error": "Thiếu dữ liệu nhân vật."}, status=400)

    name = str(data.get("name") or "").strip()[:20].strip()
    if len(name) < 2:
        return JsonResponse({"error": "Tên phải 2–20 ký tự."}, status=400)
    base = name
    if Character.objects.filter(db_account=account, db_key__iexact=name).exists():
        suffix = " (import)"
        name = base[: 20 - len(suffix)] + suffix
        n = 2
        while Character.objects.filter(db_account=account, db_key__iexact=name).exists():
            suffix = f" ({n})"
            name = base[: 20 - len(suffix)] + suffix
            n += 1

    realm_ids = {r["id"] for r in game_data.realms()}
    realm = data.get("realm")
    if realm not in realm_ids:
        realm = game_data.player().get("start_realm", "realm-1")

    raw_stats = data.get("stats") if isinstance(data.get("stats"), dict) else {}
    stats = {k: _clamp_int(raw_stats.get(k, 0)) for k in _STAT_KEYS}
    if not stats.get("max_hp"):
        stats["max_hp"] = stats.get("hp", 100)

    inventory = []
    for item_id in data.get("inventory") or []:
        if isinstance(item_id, str) and Item.objects.filter(db_key=item_id).exists():
            inventory.append(item_id)

    raw_eq = data.get("equipment") if isinstance(data.get("equipment"), dict) else {}
    equipment = {"weapon": None, "armor": None}
    for slot in ("weapon", "armor"):
        item_id = raw_eq.get(slot)
        if isinstance(item_id, str) and Item.objects.filter(db_key=item_id).exists():
            equipment[slot] = item_id

    traits = [t for t in (data.get("traits") or []) if isinstance(t, str)]
    quests = data.get("quests") if isinstance(data.get("quests"), dict) else {}
    flags = data.get("flags") if isinstance(data.get("flags"), dict) else {}

    start = Room.objects.filter(db_key="duong-phu").first()
    loc = Room.objects.filter(db_key=data.get("location")).first() if data.get("location") else None
    start = loc or start

    char = Character.objects.create(
        db_key=name,
        db_typeclass_path="typeclasses.characters.Character",
        db_location=start,
        db_home=start,
    )
    char.account = account
    _ensure_puppet_lock(char, account)
    char.db.stats = stats
    char.db.realm = realm
    char.db.exp = _clamp_int(data.get("exp", 0))
    char.db.gold = _clamp_int(data.get("gold", 0))
    char.db.inventory = inventory
    char.db.equipment = equipment
    char.db.traits = traits
    char.db.quests = quests
    char.db.flags = flags
    char.db.combat = None
    char.save()

    account.db.active_char_id = char.id
    account.db._last_puppet = char
    account.save()

    state = get_world_state()
    if state:
        events = list(state.db.world_events or [])
        events.append(
            {
                "day": state.db.day,
                "type": "char_import",
                "message": f"nhập nhân vật {name}",
                "quest_id": None,
            }
        )
        state.db.world_events = events

    return JsonResponse({"ok": True, "char_id": char.id, "name": name})


# ----------------------------------------------------------------------
# AI API configuration
# ----------------------------------------------------------------------


@login_required
def ai_config(request):
    from ai import config as ai_cfg
    from ai import providers

    if request.method == "POST":
        try:
            data = json.loads(request.body or "{}")
        except Exception:
            return JsonResponse({"error": "JSON không hợp lệ."}, status=400)
        mode = data.get("mode", "local")
        provider = data.get("provider", "groq")
        if mode not in ("local", "api"):
            return JsonResponse({"error": "Mode không hợp lệ."}, status=400)
        if providers.get_provider(provider) is None:
            return JsonResponse({"error": "Nhà cung cấp không hợp lệ."}, status=400)
        base_url = (data.get("base_url") or "").strip()
        if provider == "custom" and mode == "api" and not base_url:
            return JsonResponse({"error": "Custom cần base URL."}, status=400)
        cfg = ai_cfg.load()
        key = data.get("api_key") or ""
        if key:
            cfg["api_key"] = key
        cfg["mode"] = mode
        cfg["provider"] = provider
        cfg["model"] = (data.get("model") or "").strip()
        cfg["base_url"] = base_url
        ai_cfg.save(cfg)
        from ai import gateway

        gateway.reset_client()
        return JsonResponse({"ok": True})

    cfg = ai_cfg.load()
    return JsonResponse(
        {
            "mode": cfg.get("mode"),
            "provider": cfg.get("provider"),
            "model": cfg.get("model"),
            "base_url": cfg.get("base_url"),
            "has_key": bool(cfg.get("api_key")),
            "providers": providers.provider_list(),
        }
    )


@login_required
def ai_models(request):
    from ai import config as ai_cfg
    from ai import providers

    pid = request.GET.get("provider") or "groq"
    cfg = ai_cfg.load()
    key = request.GET.get("key") or cfg.get("api_key", "")
    base_url = request.GET.get("base_url") or cfg.get("base_url", "")
    models = providers.list_models(pid, key, base_url)
    return JsonResponse({"models": models})


@login_required
def ai_local_model(request):
    """Upload a .gguf, save it, and start llama.cpp immediately."""
    from ai import llama

    f = request.FILES.get("file")
    if not f:
        return JsonResponse({"error": "Không có file."}, status=400)
    name = (f.name or "model.gguf").replace("/", "_").replace("\\", "_")
    if not name.lower().endswith(".gguf"):
        return JsonResponse({"error": "Chỉ chấp nhận file .gguf."}, status=400)

    try:
        llama.MODELS.mkdir(parents=True, exist_ok=True)
        dest = llama.MODELS / name
        with open(dest, "wb") as out:
            for chunk in f.chunks():
                out.write(chunk)
        logger.info("Model uploaded: %s (%.1f MB)", dest, f.size / 1024 / 1024)
    except Exception as e:
        logger.exception("Failed to save uploaded model %s", name)
        return JsonResponse({"error": f"Không lưu được file: {e}"}, status=500)

    cfg = llama.load()
    cfg["model"] = str(dest)
    llama.save(cfg)

    started = False
    error = None
    try:
        llama.start(cfg)
        started = True
    except Exception as e:
        error = str(e)
        logger.exception("Failed to start llama for model %s", dest)

    return JsonResponse(
        {"ok": True, "model": str(dest), "started": started, "error": error, "ready": llama.is_ready()}
    )


@login_required
def ai_start(request):
    from ai import llama

    cfg = llama.load()
    try:
        data = json.loads(request.body or "{}")
    except Exception:
        data = {}
    if data.get("model"):
        cfg["model"] = data["model"]
        llama.save(cfg)
    if not cfg.get("model"):
        return JsonResponse({"error": "Chưa có model"}, status=400)
    started = False
    error = None
    try:
        llama.start(cfg)
        started = True
    except Exception as e:
        error = str(e)
    return JsonResponse({"ok": True, "started": started, "error": error, "ready": llama.is_ready()})


@login_required
def llama_status(request):
    from ai import llama

    return JsonResponse(llama.status())


@login_required
def llama_stop(request):
    from ai import llama

    return JsonResponse({"ok": True, "stopped": llama.stop()})


@login_required
def talk(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    try:
        data = json.loads(request.body or "{}")
        npc_id = int(data.get("npc_id"))
    except Exception:
        return JsonResponse({"error": "npc_id không hợp lệ."}, status=400)
    npc = Character.objects.filter(id=npc_id).first()
    if not npc or not npc.db.is_npc:
        return JsonResponse({"error": "Không có NPC."}, status=404)
    if not char.db_location_id or npc.db_location_id != char.db_location_id:
        loc = npc.location.name if npc.location else "?"
        return JsonResponse({"error": f"NPC ở {loc}. Hãy tới đó để nói chuyện."}, status=400)

    char.progress_quest("talk", npc.id)
    from ai import gateway

    text = data.get("text") or (npc.db.dialogue or {}).get("greeting", "...")
    reply = gateway.generate_dialogue(char, npc, text)

    from typeclasses.quests import Quest

    qmap = {q["id"]: q.get("title") for q in game_data.quests()}
    offers = []
    for qid in npc.db.quest_ids or []:
        q = Quest.objects.filter(db_key=qid).first()
        if q and q.is_available(char):
            offers.append({"id": qid, "title": qmap.get(qid, qid)})
    return JsonResponse(
        {
            "ok": True,
            "reply": reply,
            "offers": offers,
            "topics": [dict(t) for t in ((npc.db.dialogue or {}).get("topics") or [])],
            "relationship": dict(npc.db.relationship or {}),
        }
    )


@login_required
def quest_accept(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    try:
        data = json.loads(request.body or "{}")
        qid = str(data.get("quest_id"))
    except Exception:
        return JsonResponse({"error": "quest_id không hợp lệ."}, status=400)
    ok, msg = char.accept_quest(qid)
    return JsonResponse({"ok": ok, "message": msg}, status=200 if ok else 400)


# ----------------------------------------------------------------------
# v0.2.0 gameplay: shop / craft / reputation / daily
# ----------------------------------------------------------------------


@login_required
def shop(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)

    if request.method == "POST":
        try:
            data = json.loads(request.body or "{}")
            item_id = str(data.get("item_id"))
        except Exception:
            return JsonResponse({"error": "dữ liệu không hợp lệ."}, status=400)
        item = Item.objects.filter(db_key=item_id).first()
        if not item:
            return JsonResponse({"ok": False, "message": "Không có item này."}, status=404)
        price = int(item.db.price or 0)
        if char.gold < price:
            return JsonResponse({"ok": False, "message": "Không đủ vàng."}, status=400)
        char.db.gold = char.gold - price
        char.add_item(item_id)
        return JsonResponse({"ok": True, "message": f"Đã mua {item_id} với {price} vàng."})

    imap = {it["id"]: it for it in game_data.items()}
    items = [
        {
            "id": it.db_key,
            "name": (imap.get(it.db_key) or {}).get("name", it.db_key),
            "price": int(it.db.price or 0),
            "type": it.db.item_type,
        }
        for it in Item.objects.all()
    ]
    return JsonResponse({"items": items, "gold": char.gold})


@login_required
def craft(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)

    if request.method == "POST":
        try:
            data = json.loads(request.body or "{}")
            recipe_id = str(data.get("recipe_id"))
        except Exception:
            return JsonResponse({"error": "dữ liệu không hợp lệ."}, status=400)
        ok, msg = char.craft(recipe_id)
        return JsonResponse({"ok": ok, "message": msg}, status=200 if ok else 400)

    return JsonResponse(
        {
            "recipes": _plain(game_data.recipes()),
            "materials": _plain(char.materials),
            "gold": char.gold,
        }
    )


@login_required
def reputation(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    fmap = {f["id"]: f.get("name", f["id"]) for f in game_data.factions()}
    rep = char.reputation
    return JsonResponse(
        {
            "reputation": [
                {"id": fid, "name": fmap.get(fid, fid), "value": val}
                for fid, val in rep.items()
            ]
        }
    )


@login_required
def daily(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)

    if request.method == "POST":
        try:
            data = json.loads(request.body or "{}")
            qid = str(data.get("quest_id"))
        except Exception:
            return JsonResponse({"error": "dữ liệu không hợp lệ."}, status=400)
        ok, msg = char.accept_daily(qid)
        return JsonResponse({"ok": ok, "message": msg}, status=200 if ok else 400)

    char.refresh_daily()
    return JsonResponse({"daily": _daily_state(char)})


# ----------------------------------------------------------------------
# Inventory interaction
# ----------------------------------------------------------------------


@login_required
def item_action(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    try:
        data = json.loads(request.body or "{}")
        item_id = str(data.get("item_id"))
        action = str(data.get("action"))
    except Exception:
        return JsonResponse({"error": "dữ liệu không hợp lệ."}, status=400)
    if item_id not in char.inventory:
        return JsonResponse({"error": "Không có item trong túi."}, status=400)

    item = Item.objects.filter(db_key=item_id).first()
    if action == "equip":
        ok = char.equip(item_id)
        msg = "Đã trang bị." if ok else "Không thể trang bị."
    elif action == "unequip":
        ok = char.unequip(item.db.item_type if item else "")
        msg = "Đã gỡ." if ok else "Slot không hợp lệ."
    elif action == "use":
        stats = (item.db.item_stats if item else {}) or {}
        if "hp" in stats:
            cur = dict(char.stats)
            cur["hp"] = min(cur.get("max_hp", cur.get("hp", 100)), cur.get("hp", 0) + int(stats["hp"]))
            char.db.stats = cur
            char.remove_item(item_id)
            ok, msg = True, "Đã dùng item."
        else:
            ok, msg = False, "Item này không dùng được."
    elif action == "sell":
        price = int(((item.db.price if item else 0) or 0) * 0.6)
        char.remove_item(item_id)
        char.db.gold = char.gold + price
        ok, msg = True, f"Đã bán được {price} vàng."
    elif action == "drop":
        char.remove_item(item_id)
        ok, msg = True, "Đã bỏ item."
    else:
        ok, msg = False, "Hành động không hợp lệ."
    return JsonResponse({"ok": ok, "message": msg}, status=200 if ok else 400)


# ----------------------------------------------------------------------
# Map & travel
# ----------------------------------------------------------------------


@login_required
def api_map(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    wmap = {loc["id"]: loc for loc in game_data.world().get("locations", [])}
    rooms = [{"key": k, "name": v.get("name", k), "region": v.get("region_id", "")} for k, v in wmap.items()]
    exits = []
    if char.location:
        from evennia.objects.models import ObjectDB

        for e in Exit.objects.filter(db_location=char.location):
            dest = ObjectDB.objects.filter(id=e.db_destination_id).first() if e.db_destination_id else None
            exits.append(
                {
                    "direction": e.key,
                    "to_key": dest.key if dest else None,
                    "to_name": (wmap.get(dest.key, {}).get("name") or dest.name) if dest else None,
                }
            )
    cur = wmap.get(char.location.key, {}) if char.location else {}
    return JsonResponse(
        {
            "current": {"key": char.location.key if char.location else None, "name": cur.get("name"), "region": cur.get("region_id")},
            "rooms": rooms,
            "exits": exits,
        }
    )


@login_required
def travel(request):
    import time

    account = request.user
    char = _active_char(account)
    if not char or not char.location:
        return JsonResponse({"error": "no character"}, status=400)
    try:
        data = json.loads(request.body or "{}")
        target_key = data.get("room_key")
        direction = data.get("direction")
    except Exception:
        return JsonResponse({"error": "dữ liệu không hợp lệ."}, status=400)

    from evennia.objects.models import ObjectDB

    start = char.location
    if direction:
        e = Exit.objects.filter(db_location=start, db_key=direction).first()
        target = ObjectDB.objects.filter(id=e.db_destination_id).first() if e and e.db_destination_id else None
    else:
        target = Room.objects.filter(db_key=target_key).first()
    if not target:
        return JsonResponse({"error": "Không tìm thấy đích."}, status=404)
    if target == start:
        return JsonResponse({"ok": True, "path": []})

    # BFS over exits
    from collections import deque

    q = deque([start])
    prev = {start.id: None}
    while q:
        room = q.popleft()
        if room.id == target.id:
            break
        for e in Exit.objects.filter(db_location=room):
            if not e.db_destination_id:
                continue
            nxt = ObjectDB.objects.filter(id=e.db_destination_id).first()
            if nxt and nxt.id not in prev:
                prev[nxt.id] = room.id
                q.append(nxt)
    if target.id not in prev:
        return JsonResponse({"error": "Không có đường tới đó."}, status=400)

    path = []
    cur = target.id
    while cur is not None:
        path.append(ObjectDB.objects.get(id=cur))
        cur = prev[cur]
    path.reverse()

    names = []
    for dest in path[1:]:
        char.move_to(dest)
        names.append(dest.key)
        time.sleep(0.25)
    return JsonResponse({"ok": True, "path": names})


# ----------------------------------------------------------------------
# Save slots + delete
# ----------------------------------------------------------------------


def _saves_dir(account):
    from pathlib import Path

    d = Path(__file__).resolve().parents[3] / "data" / "saves" / str(account.id)
    d.mkdir(parents=True, exist_ok=True)
    return d


@login_required
def slots(request):
    account = request.user
    out = []
    for f in _saves_dir(account).glob("*.json"):
        try:
            with open(f, encoding="utf-8") as fh:
                meta = json.load(fh)
            out.append({"name": f.stem, "created_at": meta.get("created_at"), "char_name": meta.get("character", {}).get("name")})
        except Exception:
            continue
    return JsonResponse({"slots": out})


@login_required
def slot_save(request):
    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    try:
        name = str(json.loads(request.body or "{}").get("name") or "").strip()
    except Exception:
        name = ""
    if not name:
        return JsonResponse({"error": "Tên slot không hợp lệ."}, status=400)
    from datetime import datetime, timezone

    payload = {"created_at": datetime.now(timezone.utc).isoformat(), "character": _char_to_dict(char)}
    with open(_saves_dir(account) / f"{name}.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return JsonResponse({"ok": True, "name": name})


@login_required
def slot_restore(request):
    account = request.user
    try:
        name = str(json.loads(request.body or "{}").get("name") or "").strip()
    except Exception:
        name = ""
    f = _saves_dir(account) / f"{name}.json"
    if not f.exists():
        return JsonResponse({"error": "Không có slot."}, status=404)
    with open(f, encoding="utf-8") as fh:
        data = json.load(fh).get("character") or {}
    name = _unique_name(account, data.get("name") or "NhanVat")
    start = Room.objects.filter(db_key="duong-phu").first()
    char = Character.objects.create(db_key=name, db_typeclass_path="typeclasses.characters.Character", db_location=start, db_home=start)
    char.account = account
    _ensure_puppet_lock(char, account)
    char.db.stats = data.get("stats") or char.db.stats
    char.db.realm = data.get("realm") or "realm-1"
    char.db.exp = int(data.get("exp") or 0)
    char.db.gold = int(data.get("gold") or 0)
    char.db.inventory = data.get("inventory") or []
    char.db.equipment = data.get("equipment") or {"weapon": None, "armor": None}
    char.db.traits = data.get("traits") or []
    char.db.quests = data.get("quests") or {}
    char.db.flags = data.get("flags") or {}
    char.save()
    account.db.active_char_id = char.id
    account.db._last_puppet = char
    account.save()
    return JsonResponse({"ok": True, "char_id": char.id, "name": name})


def _unique_name(account, base):
    base = (base or "NhanVat")[:20].strip() or "NhanVat"
    name = base
    if Character.objects.filter(db_account=account, db_key__iexact=name).exists():
        suffix = " (restored)"
        name = base[: 20 - len(suffix)] + suffix
        n = 2
        while Character.objects.filter(db_account=account, db_key__iexact=name).exists():
            suffix = f" (restored {n})"
            name = base[: 20 - len(suffix)] + suffix
            n += 1
    return name


@login_required
def slot_delete(request):
    account = request.user
    try:
        name = str(json.loads(request.body or "{}").get("name") or "").strip()
    except Exception:
        name = ""
    f = _saves_dir(account) / f"{name}.json"
    if f.exists():
        f.unlink()
    return JsonResponse({"ok": True})


@login_required
def char_delete(request):
    account = request.user
    try:
        char_id = int(json.loads(request.body or "{}").get("char_id"))
    except Exception:
        return JsonResponse({"error": "char_id không hợp lệ."}, status=400)
    char = Character.objects.filter(id=char_id, db_account=account).first()
    if not char:
        return JsonResponse({"error": "Không có nhân vật."}, status=404)
    if account.db.active_char_id == char.id:
        account.db.active_char_id = None
        account.db._last_puppet = None
        account.save()
    char.delete()
    return JsonResponse({"ok": True})


# ----------------------------------------------------------------------
# World events + AI story director
# ----------------------------------------------------------------------


@login_required
def events(request):
    from typeclasses.worldstate import get_world_state

    state = get_world_state()
    return JsonResponse(
        {
            "timeline": _plain(game_data.timeline()[-20:]),
            "events": _plain((state.db.events if state else [])[-20:]),
        }
    )


@login_required
def story_director(request):
    from ai import gateway
    from typeclasses.worldstate import get_world_state

    account = request.user
    char = _active_char(account)
    if not char:
        return JsonResponse({"error": "no character"}, status=400)
    ev = gateway.generate_event(char)
    state = get_world_state()
    if state:
        events = list(state.db.events or [])
        events.append({"day": state.db.day, "type": "story", "message": ev.get("message", ""), "title": ev.get("title", "")})
        state.db.events = events
    return JsonResponse({"ok": True, "event": ev})


# ----------------------------------------------------------------------
# PWA
# ----------------------------------------------------------------------

_SW_JS = """
const CACHE = 'thienha-v3';
const SHELL = ['/game/', '/static/game/style.css', '/static/game/app.js'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.pathname.startsWith('/game/api/')) return;
  e.respondWith(caches.match(e.request).then(r => r || fetch(e.request).then(resp => {
    const copy = resp.clone();
    caches.open(CACHE).then(c => c.put(e.request, copy));
    return resp;
  }).catch(() => caches.match('/game/'))));
});
"""


def service_worker(request):
    from django.http import HttpResponse

    return HttpResponse(_SW_JS, content_type="application/javascript")


def app_manifest(request):
    return JsonResponse(
        {
            "name": "Thiên Hạ Kiêu Hùng",
            "short_name": "THKH",
            "start_url": "/game/",
            "display": "standalone",
            "background_color": "#0b0d12",
            "theme_color": "#0b0d12",
            "icons": [{"src": "/static/game/icon.svg", "sizes": "any", "type": "image/svg+xml"}],
        }
    )