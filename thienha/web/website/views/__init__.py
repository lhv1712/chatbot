"""P07 web views: SPA + read-only state API + character creation."""

import json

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
    item_map = {it["id"]: it.get("name") for it in game_data.items()}
    quest_map = {q["id"]: q.get("title") for q in game_data.quests()}
    from ai.client import AIClient

    local_ready = AIClient(getattr(settings, "AI_BASE_URL", "http://127.0.0.1:8080")).available()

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
                "name": npc.name,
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
            },
            "room": {
                "key": char.location.key if char.location else None,
                "name": (world_map.get(char.location.key) or char.location.name) if char.location else None,
                "description": (char.location.db.description if char.location else "") or "",
                "region_id": (char.location.db.region_id if char.location else None),
            },
            "exits": exits,
            "inventory": [item_map.get(i, i) for i in char.inventory],
            "quests": quests,
            "npcs": npcs,
            "ai_enabled": bool(getattr(settings, "AI_ENABLED", False)),
            "ai_local_ready": bool(local_ready),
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
    return {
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

    name = str(data.get("name") or "").strip()
    if not (2 <= len(name) <= 20):
        return JsonResponse({"error": "Tên phải 2–20 ký tự."}, status=400)
    base = name
    if Character.objects.filter(db_account=account, db_key__iexact=name).exists():
        name = f"{base} (import)"
        n = 2
        while Character.objects.filter(db_account=account, db_key__iexact=name).exists():
            name = f"{base} ({n})"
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
    """Upload a .gguf model, save it, and start llama.cpp (best-effort)."""
    import sys
    from pathlib import Path

    root = str(Path(__file__).resolve().parents[4])
    if root not in sys.path:
        sys.path.insert(0, root)
    from launcher import config as lcfg
    from launcher import paths, process as lproc

    f = request.FILES.get("file")
    if not f:
        return JsonResponse({"error": "Không có file."}, status=400)
    name = (f.name or "model.gguf").replace("/", "_").replace("\\", "_")
    if not name.lower().endswith(".gguf"):
        return JsonResponse({"error": "Chỉ chấp nhận file .gguf."}, status=400)

    paths.MODELS.mkdir(parents=True, exist_ok=True)
    dest = paths.MODELS / name
    with open(dest, "wb") as out:
        for chunk in f.chunks():
            out.write(chunk)

    cfg = lcfg.load()
    cfg["model_path"] = str(dest)
    lcfg.save(cfg)

    started = False
    try:
        lproc.start_llama(cfg)
        started = True
    except Exception:
        started = False

    return JsonResponse({"ok": True, "path": str(dest), "started": started})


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
    return JsonResponse({"ok": True, "reply": reply, "offers": offers})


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