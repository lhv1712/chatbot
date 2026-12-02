# P06 — AI Game Master: Kết quả

**Ngày:** 02/12/2026

## 1. AI Gateway

- `thienha/ai/`: client (llama.cpp OpenAI-compatible), rag (BM25), memory (short 6 + facts 20), prompts, validate, fallback, gateway.
- Settings: `AI_ENABLED=false` mặc định, `AI_BASE_URL=127.0.0.1:8080`, `AI_MODEL=local`, `AI_LORA=None`.
- `scripts/ai_server.ps1`: start llama.cpp + optional `--lora`.

## 2. Tích hợp

- `talk <npc>` dùng AI; fallback greeting khi AI tắt.
- `ai <prompt>`, `narrative`.
- Quest proposal: AI JSON → validate → tạo Quest catalog + world_event.

## 3. RAG/Memory

- BM25 trên 1075 events; topK=4.
- Memory: 6 turn + 20 facts; không phình.

## 4. LoRA

- Pipeline: `tools/finetune/{build_dataset,train_lora,export_adapter}.py`.
- Dataset: 1075 mẫu (`data/finetune/dataset.jsonl`).
- Train: **skipped** (missing torch/transformers/peft) → `docs/P06-LORA.md`.

## 5. Benchmark

- `scripts/benchmark_ai.py` → `docs/P06-BENCHMARK.md`.
- **10/10 success**, avg **1122 ms**.

## 6. Test

- `evennia test --settings settings.py .` → **24 tests OK** (fake client, no model).
- `pytest` → **1 passed**.

## 7. Kết luận

P06 PASS: AI gateway, RAG, memory, NPC dialogue, narrative, quest proposal, fallback, benchmark. LoRA pipeline sẵn, train skipped do thiếu deps/GPU. AI tắt mặc định.