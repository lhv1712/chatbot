"""Validation for AI JSON output and quest proposals."""

import json
import re

VALID_OBJECTIVE = {"talk", "kill", "collect", "reach"}
VALID_REWARD = {"exp", "currency", "item"}


def extract_json(text):
    if not text:
        return None
    text = re.sub(r"^```(?:json)?", "", text.strip()).strip()
    text = re.sub(r"```$", "", text).strip()
    try:
        return json.loads(text)
    except Exception:
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
    return None


def resolve_target(kind, value):
    from evennia.objects.models import ObjectDB

    if value is None:
        return None
    if kind in ("talk", "kill"):
        return ObjectDB.objects.filter(db_key=str(value)).first()
    if kind == "collect":
        return ObjectDB.objects.filter(db_key=str(value)).first()
    if kind == "reach":
        return ObjectDB.objects.filter(id=value).first() or ObjectDB.objects.filter(db_key=str(value)).first()
    return None


def validate_quest(data):
    if not isinstance(data, dict):
        return False, "JSON không hợp lệ."
    if not data.get("title"):
        return False, "Thiếu title."
    stages = data.get("stages") or []
    if not stages:
        return False, "Thiếu stages."
    for stage in stages:
        obj = stage.get("objective") or {}
        if obj.get("kind") not in VALID_OBJECTIVE:
            return False, f"Objective kind sai: {obj.get('kind')}"
        target = resolve_target(obj.get("kind"), obj.get("target"))
        if not target:
            return False, f"Không tìm thấy target: {obj.get('target')}"
    for r in data.get("rewards") or []:
        if r.get("kind") not in VALID_REWARD:
            return False, f"Reward kind sai: {r.get('kind')}"
    return True, "OK"