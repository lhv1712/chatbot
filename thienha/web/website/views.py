"""P07 web views: SPA + read-only state API."""

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from typeclasses.exits import Exit
from typeclasses.quests import Quest


def game(request):
    return render(request, "game/index.html", {"browser_sessid": request.session.session_key})


@login_required
def game_state(request):
    account = request.user
    char = None
    if hasattr(account, "get_puppet"):
        try:
            char = account.get_puppet(request.session)
        except Exception:
            char = None
    if not char:
        return JsonResponse({"error": "no puppet"}, status=400)

    exits = []
    if char.location:
        for e in Exit.objects.filter(db_location=char.location):
            dest = None
            if e.db_destination_id:
                from evennia.objects.models import ObjectDB

                dest = ObjectDB.objects.filter(id=e.db_destination_id).first()
            exits.append({"direction": e.key, "to": dest.key if dest else None})

    quests = []
    for qid, state in (char.db.quests or {}).items():
        q = Quest.objects.filter(db_key=qid).first()
        quests.append(
            {
                "id": qid,
                "title": q.db_key if not q else q.db_key,
                "status": state.get("status"),
                "stage": state.get("stage", 1),
            }
        )

    stats = char.effective_stats()
    realm = char.realm_data()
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
                "description": (char.location.db.description if char.location else "") or "",
                "region_id": (char.location.db.region_id if char.location else None),
            },
            "exits": exits,
            "inventory": char.inventory,
            "quests": quests,
            "ai_enabled": bool(getattr(settings, "AI_ENABLED", False)),
        }
    )