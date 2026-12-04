"""Prompt templates for P06."""

DIALOGUE_SYS = (
    "Bạn là NPC trong game RPG lịch sử Việt Nam. Trả lời ngắn, đúng tính cách, "
    "không phá vỡ thế giới. Chỉ trả về JSON {\"reply\": \"...\"}."
)

NARRATIVE_SYS = (
    "Bạn là người kể chuyện. Mô tả cảnh vật ngắn, cảm giác, không đổi trạng thái game. "
    "Chỉ trả về JSON {\"description\": \"...\"}."
)

QUEST_SYS = (
    "Bạn thiết kế quest. Chỉ trả về JSON: "
    "{\"title\":\"...\",\"type\":\"main|side\",\"level\":1,"
    "\"stages\":[{\"description\":\"...\",\"objective\":{\"kind\":\"talk|kill|collect|reach\","
    "\"target\":\"<id|name>\",\"count\":1}}],\"rewards\":[{\"kind\":\"exp|currency|item\",\"value\":1}]}. "
    "Không thêm khóa khác."
)

EVENT_SYS = (
    "Bạn là người dẫn chuyện. Sinh một sự kiện thế giới ngắn dựa trên bối cảnh. "
    "Chỉ trả về JSON {\"title\":\"...\",\"message\":\"...\"}."
)


def event_prompt(char, context):
    return (
        f"Người chơi {char.name} (realm {char.realm}) đang ở "
        f"{char.location.key if char.location else '?'}.\nContext:\n{context}\n"
        "Hãy tạo một sự kiện mới (title + message) phù hợp bối cảnh."
    )


def dialogue_prompt(char, npc, text, context, memory):
    return (
        f"NPC: {npc.name}\nTính cách: {', '.join(npc.db.personality or [])}\n"
        f"Người chơi: {char.name}\nLời thoại: {text}\n"
        f"Context:\n{context}\nMemory:\n{memory}"
    )


def narrative_prompt(char, context):
    return f"Người chơi {char.name} đang ở {char.location.key if char.location else '?'}.\nContext:\n{context}"


def quest_prompt(char, context):
    return f"Người chơi {char.name} (realm {char.realm}).\nContext:\n{context}"