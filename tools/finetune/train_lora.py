"""LoRA fine-tune pipeline (optional). Skips cleanly if deps/GPU missing."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "data" / "finetune"


def skip(reason):
    (DOCS / "P06-LORA.md").write_text(
        f"# P06 — LoRA\n\nSkipped: {reason}\n", encoding="utf-8"
    )
    print("LoRA skipped:", reason)


def main():
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
        from peft import LoraConfig, get_peft_model
    except Exception as e:
        skip(f"missing deps ({e.__class__.__name__})")
        return
    if not torch.cuda.is_available():
        skip("no CUDA GPU")
        return

    model_id = "Qwen/Qwen2.5-1.5B-Instruct"
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16)
    lora = LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"], lora_dropout=0.05)
    model = get_peft_model(model, lora)

    data_path = OUT / "dataset.jsonl"
    if not data_path.exists():
        skip("dataset missing; run build_dataset.py")
        return
    rows = [json.loads(l) for l in data_path.read_text(encoding="utf-8").splitlines()]

    def fmt(r):
        return tok(
            f"### {r['instruction']}\n{r['input']}\n{r['output']}",
            truncation=True,
            max_length=512,
        )

    args = TrainingArguments(
        output_dir=str(OUT / "lora"),
        per_device_train_batch_size=4,
        max_steps=200,
        learning_rate=1e-4,
        logging_steps=20,
        save_steps=100,
        fp16=True,
    )
    from transformers import Trainer

    trainer = Trainer(model=model, args=args, train_dataset=[fmt(r) for r in rows])
    trainer.train()
    model.save_pretrained(str(OUT / "lora"))
    (DOCS / "P06-LORA.md").write_text(
        "# P06 — LoRA\n\nTrained adapter at data/finetune/lora\n", encoding="utf-8"
    )
    print("LoRA trained")


if __name__ == "__main__":
    main()