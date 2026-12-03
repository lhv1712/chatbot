"""LLM client for llama.cpp (OpenAI-compatible) with graceful failure."""

import json
import urllib.error
import urllib.request


class AIClient:
    def __init__(self, base_url, model="local", timeout=60, max_tokens=512, temperature=0.3):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.temperature = temperature

    def available(self):
        try:
            req = urllib.request.Request(self.base_url + "/health", method="GET")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status < 500
        except Exception:
            return False

    def complete(self, system, user, max_tokens=None, temperature=None):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self.temperature if temperature is None else temperature,
            "max_tokens": self.max_tokens if max_tokens is None else max_tokens,
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + "/v1/chat/completions",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            obj = json.loads(resp.read().decode("utf-8"))
        return obj["choices"][0]["message"]["content"]

    def embeddings(self, texts):
        payload = {"model": self.model, "input": texts}
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + "/v1/embeddings",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            obj = json.loads(resp.read().decode("utf-8"))
        return [item["embedding"] for item in obj.get("data", [])]


class APIClient:
    """LLM client backed by a hosted provider (Gemini / Groq / custom)."""

    def __init__(self, provider, api_key, model, base_url="", timeout=60, max_tokens=512, temperature=0.3):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.temperature = temperature

    def available(self):
        return bool(self.api_key and self.model)

    def complete(self, system, user, max_tokens=None, temperature=None):
        from . import providers

        return providers.complete(
            self.provider,
            self.api_key,
            self.model,
            self.base_url,
            system,
            user,
            self.max_tokens if max_tokens is None else max_tokens,
            self.temperature if temperature is None else temperature,
        )

    def embeddings(self, texts):
        raise RuntimeError("API embeddings không hỗ trợ")