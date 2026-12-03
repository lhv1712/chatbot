"""AI providers: Google Gemini, Groq, and custom OpenAI-compatible endpoints."""

import json
import urllib.error
import urllib.request

PROVIDERS = {
    "groq": {
        "id": "groq",
        "name": "Groq",
        "kind": "openai",
        "base_url": "https://api.groq.com/openai/v1",
        "default_model": "llama-3.3-70b-versatile",
        "static_models": [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "gemma2-9b-it",
            "mixtral-8x7b-32768",
        ],
    },
    "gemini": {
        "id": "gemini",
        "name": "Google Gemini",
        "kind": "gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "default_model": "gemini-2.0-flash",
        "static_models": [
            "gemini-2.0-flash",
            "gemini-1.5-flash",
            "gemini-1.5-flash-8b",
        ],
    },
    "custom": {
        "id": "custom",
        "name": "OpenAI-compatible (tùy chỉnh)",
        "kind": "openai",
        "base_url": "",
        "default_model": "",
        "static_models": [],
    },
}


def get_provider(provider_id):
    return PROVIDERS.get(provider_id)


def provider_list():
    return [
        {"id": p["id"], "name": p["name"], "default_model": p["default_model"]}
        for p in PROVIDERS.values()
    ]


def _http_json(url, headers=None, timeout=15):
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def list_models(provider_id, api_key, base_url=None):
    """Return available model ids (live fetch, static fallback)."""
    p = get_provider(provider_id)
    if not p:
        return []
    try:
        if p["kind"] == "gemini":
            url = p["base_url"] + "/models?key=" + (api_key or "")
            obj = _http_json(url)
            models = []
            for m in obj.get("models", []):
                name = m.get("name", "")
                if name.startswith("models/"):
                    name = name[len("models/"):]
                if name:
                    models.append(name)
            return models or p["static_models"]
        base = (base_url or p["base_url"]).rstrip("/")
        obj = _http_json(base + "/models", {"Authorization": "Bearer " + (api_key or "")})
        models = [m.get("id") for m in obj.get("data", []) if m.get("id")]
        return models or p["static_models"]
    except Exception:
        return p["static_models"]


def complete(provider_id, api_key, model, base_url, system, user, max_tokens=512, temperature=0.3):
    """Call the provider and return the assistant text. Raises on failure."""
    p = get_provider(provider_id)
    if not p:
        raise ValueError("provider không hợp lệ")
    if p["kind"] == "gemini":
        url = p["base_url"] + "/models/" + model + ":generateContent?key=" + (api_key or "")
        payload = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"maxOutputTokens": max_tokens, "temperature": temperature},
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url, data=data, headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            obj = json.loads(resp.read().decode("utf-8"))
        return obj["candidates"][0]["content"]["parts"][0]["text"]

    base = (base_url or p["base_url"]).rstrip("/")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        base + "/chat/completions",
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + (api_key or ""),
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        obj = json.loads(resp.read().decode("utf-8"))
    return obj["choices"][0]["message"]["content"]