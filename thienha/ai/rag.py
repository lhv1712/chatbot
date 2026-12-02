"""BM25 retrieval over world events/timeline (P06 RAG)."""

import math
import re

import game_data

_TOKEN = re.compile(r"[a-z0-9à-ỹ]+", re.I)
_cache = None


def _tokenize(text):
    return [t.lower() for t in _TOKEN.findall(text or "")]


def _documents():
    docs = []
    for e in game_data.events():
        docs.append(
            {
                "id": e.get("id"),
                "text": f"{e.get('title','')} {e.get('summary','')}",
                "meta": {
                    "kind": "event",
                    "chapter_id": e.get("chapter_id"),
                    "volume": e.get("volume"),
                    "provenance": e.get("provenance", []),
                },
            }
        )
    return docs


def _build():
    docs = _documents()
    for d in docs:
        d["tokens"] = _tokenize(d["text"])
    df = {}
    for d in docs:
        for t in set(d["tokens"]):
            df[t] = df.get(t, 0) + 1
    return docs, df


def _index():
    global _cache
    if _cache is None:
        _cache = _build()
    return _cache


def search(query, k=4):
    docs, df = _index()
    q = _tokenize(query)
    if not q:
        return []
    n = len(docs)
    avgdl = sum(len(d["tokens"]) for d in docs) / max(1, n)
    scores = []
    for d in docs:
        tf = {}
        for t in d["tokens"]:
            tf[t] = tf.get(t, 0) + 1
        score = 0.0
        for t in q:
            if t not in tf:
                continue
            idf = math.log(1 + (n - df.get(t, 0) + 0.5) / (df.get(t, 0) + 0.5))
            score += idf * (tf[t] * 2.2) / (tf[t] + 1.2 * (1 - 0.75 + 0.75 * len(d["tokens"]) / avgdl))
        if score > 0:
            scores.append((score, d))
    scores.sort(key=lambda x: x[0], reverse=True)
    return [{"score": round(s, 3), "text": d["text"], "meta": d["meta"]} for s, d in scores[:k]]