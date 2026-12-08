"""Train an LFM2.5-1.2B LoRA locally (or only generate with the base / v1 model) and save its answers.

  python local/train.py --name v2-baseline                    # train with the notebook's v2 settings
  python local/train.py --name base --generate-only base      # base model, no training
  python local/train.py --name v1   --generate-only v1        # the published v1 adapter

Writes ~/elon-runs/<name>/: adapter/ (if trained), log.json, generations.json.
"""
import argparse
import json
import math
import time

import torch
from datasets import Dataset
from peft import LoraConfig, PeftModel, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, DataCollatorForSeq2Seq, Trainer, TrainingArguments

import common as C

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--generate-only", choices=["base", "v1", "adapter"])
ap.add_argument("--adapter", help="with --generate-only adapter: a run name in ~/elon-runs or a path")
ap.add_argument("--data", default=str(C.ROOT / "data" / "elon_qa_v2.json"))
ap.add_argument("--epochs", type=float, default=5)
ap.add_argument("--lr", type=float, default=1e-4)
ap.add_argument("--r", type=int, default=16)
ap.add_argument("--alpha", type=int, default=16)
ap.add_argument("--dropout", type=float, default=0.05)
ap.add_argument("--neftune", type=float, default=5)
ap.add_argument("--max-len", type=int, default=1536)
ap.add_argument("--batch", type=int, default=2)
ap.add_argument("--accum", type=int, default=8)
ap.add_argument("--eval-steps", type=int, default=20)
ap.add_argument("--min-answer-words", type=int, default=0, help="drop shorter training answers")
ap.add_argument("--no-context", action="store_true", help="ignore the context field")
ap.add_argument("--system", default=None, help="override the system prompt")
ap.add_argument("--rep-penalty", type=float, default=None)
ap.add_argument("--temperature", type=float, default=None)
ap.add_argument("--max-new", type=int, default=200, help="max new tokens per answer")
ap.add_argument("--rag", type=int, default=0, help="put Elon's answers to the K most similar training questions in the system prompt")
ap.add_argument("--negatives", type=int, default=0,
                help="also answer N training questions (base model: negatives for the style classifier)")
args = ap.parse_args()

out = C.RUNS / args.name
out.mkdir(parents=True, exist_ok=True)
system = args.system or C.SYSTEM_PROMPT
decode = dict(C.DECODE)
if args.rep_penalty is not None: decode["repetition_penalty"] = args.rep_penalty
if args.temperature is not None: decode["temperature"] = args.temperature

train, val, test, eval_set = C.load_splits(args.data)
if args.no_context:
    for p in train + val:
        p["context"] = []
if args.min_answer_words:
    train = [p for p in train if C.nwords(p["answer"]) >= args.min_answer_words]
print(f"train {len(train)} | val {len(val)} | eval {len(eval_set)}")
retr = None
if args.rag:
    retr = C.Retriever(train + val, k=args.rag)
    if not args.generate_only:          # training examples only see memories from OTHER interviews, like the test
        for ds in (train, val):
            for p, s in zip(ds, retr.system_for([p["question"] for p in ds], [p["source_title"] for p in ds])):
                p["system"] = s

tok = AutoTokenizer.from_pretrained(C.BASE_ID)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(C.BASE_ID, dtype=torch.bfloat16, device_map={"": 0})
log = dict(args=vars(args), decode=decode, system=system)

if args.generate_only == "v1":
    model = PeftModel.from_pretrained(model, C.V1_ADAPTER)
elif args.generate_only == "adapter":
    path = C.RUNS / args.adapter / "adapter"
    model = PeftModel.from_pretrained(model, str(path if path.exists() else args.adapter))
elif not args.generate_only:
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(
        r=args.r, lora_alpha=args.alpha, lora_dropout=args.dropout, bias="none", task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "out_proj", "in_proj", "w1", "w2", "w3"]))
    model.print_trainable_parameters()

    def build(ds):
        enc = [e for e in (C.encode_pair(tok, p, args.max_len, system) for p in ds) if e]
        return Dataset.from_list(enc)
    train_ds, val_ds = build(train), build(val)
    steps = math.ceil(len(train_ds) / (args.batch * args.accum)) * args.epochs
    targs = TrainingArguments(
        output_dir=str(out / "ckpt"), per_device_train_batch_size=args.batch, per_device_eval_batch_size=2,
        gradient_accumulation_steps=args.accum, num_train_epochs=args.epochs, learning_rate=args.lr,
        lr_scheduler_type="cosine", warmup_steps=max(1, round(0.05 * steps)), weight_decay=0.01,
        optim="adamw_torch_fused", bf16=True, logging_steps=5, eval_strategy="steps", eval_steps=args.eval_steps,
        save_strategy="steps", save_steps=args.eval_steps, save_total_limit=2, load_best_model_at_end=True,
        metric_for_best_model="eval_loss", greater_is_better=False,
        neftune_noise_alpha=args.neftune or None, seed=C.SEED, report_to="none", dataloader_num_workers=0)
    trainer = Trainer(model=model, args=targs, train_dataset=train_ds, eval_dataset=val_ds,
                      data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100))
    base_loss = trainer.evaluate()["eval_loss"]
    t0 = time.time()
    trainer.train()
    log.update(train_minutes=round((time.time() - t0) / 60, 1), base_val_loss=base_loss,
               best_val_loss=trainer.state.best_metric, best_checkpoint=trainer.state.best_model_checkpoint,
               steps=trainer.state.global_step, history=trainer.state.log_history,
               peak_gpu_gb=round(torch.cuda.max_memory_allocated() / 1e9, 2))
    print(f"val loss {base_loss:.4f} -> {trainer.state.best_metric:.4f} | best {trainer.state.best_model_checkpoint} "
          f"| {log['train_minutes']} min | peak {log['peak_gpu_gb']} GB")
    model.save_pretrained(str(out / "adapter"))
    if hasattr(model, "disable_adapter"):
        model.config.use_cache = True

model.eval()
t0 = time.time()
ev_q = [p["question"] for p in eval_set]
gens = dict(
    eval=C.generate(model, tok, ev_q, decode=decode, system=system, max_new_tokens=args.max_new,
                    systems=retr.system_for(ev_q) if retr else None),
    showcase=C.generate(model, tok, C.SHOWCASE, decode=decode, system=system, max_new_tokens=args.max_new,
                        systems=retr.system_for(C.SHOWCASE) if retr else None),
)
if args.negatives:
    import random
    neg = random.Random(1).sample(train, min(args.negatives, len(train)))
    gens["train_questions"] = [p["question"] for p in neg]
    gens["train_answers"] = C.generate(model, tok, gens["train_questions"], decode=decode, system=system)
log["generate_seconds"] = round(time.time() - t0)
(out / "generations.json").write_text(json.dumps(gens, ensure_ascii=False, indent=1), encoding="utf-8")
(out / "log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(f"saved {out} ({log['generate_seconds']}s generating)")
