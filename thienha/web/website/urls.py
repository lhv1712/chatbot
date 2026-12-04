"""Website urls: add P07 game SPA + API."""

from django.urls import path

from evennia.web.website.urls import urlpatterns as evennia_website_urlpatterns

from .views import (
    ai_config,
    ai_local_model,
    ai_models,
    game,
    game_activate,
    game_characters,
    game_create,
    game_export,
    game_import,
    game_state,
    guest_login,
    guest_play,
    quest_accept,
    talk,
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
    path("game/api/talk", talk, name="game-talk"),
    path("game/api/quest/accept", quest_accept, name="game-quest-accept"),
]

urlpatterns = urlpatterns + evennia_website_urlpatterns