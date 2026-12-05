"""P06 AI gateway: orchestrate RAG + memory + model + validation."""

import time

from evennia import settings
from evennia.utils.create import create_object

import game_data
from typeclasses.quests import Quest
from typeclasses.worldstate import get_world_state

from . import config as ai_config
from . import fallback, memory, prompts, rag, validate
from .client import APIClient, AIClient

_client = None


def get_client():
    global _client
    if _client is None:
        cfg = ai_config.load()
        if cfg.get("mode") == "api" and cfg.get("api_key") and cfg.get("model"):
            _client = APIClient(
                cfg.get("provider", "groq"),
                cfg.get("api_key", ""),
                cfg.get("model", ""),
                cfg.get("base_url", ""),
                getattr(settings, "AI_TIMEOUT", 60),
                getattr(settings, "AI_MAX_TOKENS", 512),
                getattr(settings, "AI_TEMPERATURE", 0.3),
            )
        else:
            _client = AIClient(
                getattr(settings, "AI_BASE_URL", "http://127.0.0.1:8080"),
                getattr(settings, "AI_MODEL", "local"),
                getattr(settings, "AI_TIMEOUT", 60),
                getattr(settings, "AI_MAX_TOKENS", 512),
                getattr(settings, "AI_TEMPERATURE", 0.3),
            )
    return _client


def reset_client():
    global _client
    _client = None


def is_enabled():
    cfg = ai_config.load()
    if cfg.get("mode") == "api":
        return bool(cfg.get("api_key") and cfg.get("model"))
    return bool(getattr(settings, "AI_ENABLED", False)) and get_client().available()


def _context(query, k=4):
    return "\n".join(
        f"- {d['text'][:300]}" for d in rag.search(query, k)
    ) or "(không có context)"


def ask(prompt):
    if not is_enabled():
        return "(AI tắt)"
    try:
        return get_client().complete("Bạn là trợ lý game.", prompt)
    except Exception:
        return "(AI lỗi)"


def generate_dialogue(char, npc, text):
    if not is_enabled():
        return fallback.dialogue(npc, text)
    context = _context(text)
    mem = memory.context_block(npc) + "\n" + memory.context_block(char)
    try:
        raw = get_client().complete(
            prompts.DIALOGUE_SYS, prompts.dialogue_prompt(char, npc, text, context, mem)
        )
        data = validate.extract_json(raw) or {}
        reply = data.get("reply") or fallback.dialogue(npc, text)
    except Exception:
        reply = fallback.dialogue(npc, text)
    memory.add_turn(npc, "player", text)
    memory.add_turn(npc, "npc", reply)
    memory.add_turn(char, "npc", npc.name)
    memory.add_turn(char, "npc", reply)
    return reply


def generate_narrative(char):
    if not is_enabled():
        return fallback.narrative(char)
    context = _context(char.location.key if char.location else "")
    try:
        raw = get_client().complete(
            prompts.NARRATIVE_SYS, prompts.narrative_prompt(char, context)
        )
        data = validate.extract_json(raw) or {}
        return data.get("description") or fallback.narrative(char)
    except Exception:
        return fallback.narrative(char)


def generate_event(char):
    context = _context(char.location.key if char.location else "")
    if not is_enabled():
        return {"title": "Sự kiện", "message": fallback.narrative(char)}
    try:
        raw = get_client().complete(
            prompts.EVENT_SYS, prompts.event_prompt(char, context), max_tokens=400
        )
        data = validate.extract_json(raw) or {}
        return {
            "title": data.get("title") or "Sự kiện",
            "message": data.get("message") or fallback.narrative(char),
        }
    except Exception:
        return {"title": "Sự kiện", "message": fallback.narrative(char)}


def process_custom_origin(description):
    """Xử lý mô tả xuất thân custom bằng AI, trả về bonus stats."""
    if not is_enabled():
        return {"bonus": {}, "message": "AI tắt, dùng mặc định."}
    try:
        raw = get_client().complete(
            prompts.DIALOGUE_SYS,
            f"Phân tích mô tả xuất thân sau đây và trả về JSON chỉ có các khóa: bonus (object với atk, def, speed, intelligence, leadership, mỗi giá trị là số nguyên 0-5), message (tóm tắt). Mô tả: {description}",
            max_tokens=200,
        )
        data = validate.extract_json(raw) or {}
        bonus = data.get("bonus") or {}
        # Clamp các giá trị bonus
        keys = ["atk", "def", "speed", "intelligence", "leadership"]
        clean = {}
        for k in keys:
            try:
                v = int(bonus.get(k, 0))
                clean[k] = max(0, min(5, v))
            except Exception:
                clean[k] = 0
        return {"bonus": clean, "message": data.get("message") or "Đã xử lý xuất thân."}
    except Exception:
        return {"bonus": {}, "message": "AI lỗi khi xử lý xuất thân."}


def propose_quest(char):
    context = _context(char.location.key if char.location else "")
    try:
        raw = get_client().complete(
            prompts.QUEST_SYS, prompts.quest_prompt(char, context), max_tokens=800
        )
        data = validate.extract_json(raw)
    except Exception:
        return None
    ok, _ = validate.validate_quest(data)
    if not ok or not data:
        return None

    quest_id = f"quest-ai-{int(time.time())}"
    q = create_object(Quest, key=quest_id, nohome=True)
    q.db.quest_type = data.get("type", "side")
    q.db.level = int(data.get("level", 1))
    stages = []
    for i, stage in enumerate(data.get("stages", []), 1):
        obj = stage.get("objective") or {}
        target = validate.resolve_target(obj.get("kind"), obj.get("target"))
        stages.append(
            {
                "order": i,
                "description": stage.get("description", ""),
                "objective": {
                    "kind": obj.get("kind"),
                    "target": target.id if target else obj.get("target"),
                    "count": int(obj.get("count", 1)),
                },
            }
        )
    q.db.stages = stages
    q.db.rewards = data.get("rewards", [])
    q.db.source = "ai"

    state = get_world_state()
    if state:
        events = list(state.db.world_events or [])
        events.append(
            {
                "day": state.db.day,
                "type": "quest_propose",
                "message": f"AI đề xuất quest {quest_id}",
                "quest_id": quest_id,
            }
        )
        state.db.world_events = events
    return quest_id