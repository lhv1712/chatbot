"""Short-term + long-term AI memory on characters/NPCs."""

SHORT_LIMIT = 6
FACT_LIMIT = 20


def get_memory(obj):
    mem = obj.db.ai_memory
    if not mem:
        mem = {"short": [], "facts": []}
        obj.db.ai_memory = mem
    return mem


def add_turn(obj, role, text):
    mem = get_memory(obj)
    short = list(mem.get("short") or [])
    short.append({"role": role, "text": text})
    mem["short"] = short[-SHORT_LIMIT:]
    obj.db.ai_memory = mem


def add_fact(obj, fact):
    mem = get_memory(obj)
    facts = list(mem.get("facts") or [])
    if fact and fact not in facts:
        facts.append(fact)
    mem["facts"] = facts[-FACT_LIMIT:]
    obj.db.ai_memory = mem


def context_block(obj):
    mem = get_memory(obj)
    lines = []
    for fact in mem.get("facts") or []:
        lines.append(f"- {fact}")
    for turn in mem.get("short") or []:
        lines.append(f"{turn['role']}: {turn['text']}")
    return "\n".join(lines)