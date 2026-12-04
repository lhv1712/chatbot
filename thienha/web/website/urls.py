"""Website urls: add P07 game SPA + API."""

from django.urls import path

from evennia.web.website.urls import urlpatterns as evennia_website_urlpatterns

from .views import (
    ai_config,
    ai_local_model,
    ai_models,
    ai_start,
    api_map,
    app_manifest,
    char_delete,
    events,
    game,
    game_activate,
    game_characters,
    game_create,
    game_export,
    game_import,
    game_state,
    guest_login,
    guest_play,
    item_action,
    quest_accept,
    service_worker,
    slot_delete,
    slot_restore,
    slot_save,
    slots,
    story_director,
    talk,
    travel,
)

urlpatterns = [
    path("auth/login/", guest_login, name="login"),
    path("game/", game, name="game"),
    path("game/play", guest_play, name="game-play"),
    path("game/api/state", game_state, name="game-state"),
    path("game/api/characters", game_characters, name="game-characters"),
    path("game/api/create", game_create, name="game-create"),
    path("game/api/activate", game_activate, name="game-activate"),
    path("game/api/export", game_export, name="game-export"),
    path("game/api/import", game_import, name="game-import"),
    path("game/api/ai/config", ai_config, name="game-ai-config"),
    path("game/api/ai/models", ai_models, name="game-ai-models"),
    path("game/api/ai/local_model", ai_local_model, name="game-ai-local-model"),
    path("game/api/ai/start", ai_start, name="game-ai-start"),
    path("game/api/talk", talk, name="game-talk"),
    path("game/api/quest/accept", quest_accept, name="game-quest-accept"),
    path("game/api/item/action", item_action, name="game-item-action"),
    path("game/api/map", api_map, name="game-map"),
    path("game/api/travel", travel, name="game-travel"),
    path("game/api/slots", slots, name="game-slots"),
    path("game/api/slots/save", slot_save, name="game-slot-save"),
    path("game/api/slots/restore", slot_restore, name="game-slot-restore"),
    path("game/api/slots/delete", slot_delete, name="game-slot-delete"),
    path("game/api/char/delete", char_delete, name="game-char-delete"),
    path("game/api/events", events, name="game-events"),
    path("game/api/story/director", story_director, name="game-story-director"),
    path("sw.js", service_worker, name="service-worker"),
    path("manifest.webmanifest", app_manifest, name="app-manifest"),
]

urlpatterns = urlpatterns + evennia_website_urlpatterns