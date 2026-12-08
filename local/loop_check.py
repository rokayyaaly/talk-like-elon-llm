"""Loop check on every usable test question: does the model repeat itself?

Compares decoding with and without the 4-gram block, because llama.cpp (which serves the GGUF) has
repetition penalty but no no_repeat_ngram_size.
  python local/loop_check.py v2-baseline
"""
import json
import statistics
import sys

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

import common as C

adapter = sys.argv[1] if len(sys.argv) > 1 else "v2-baseline"
_, _, test, _ = C.load_splits()
pool = [p for p in test if C.nwords(p["question"]) >= 4]
qs = [p["question"] for p in pool] + C.SHOWCASE

tok = AutoTokenizer.from_pretrained(C.BASE_ID)
base = AutoModelForCausalLM.from_pretrained(C.BASE_ID, dtype=torch.bfloat16, device_map={"": 0})
src = C.V1_ADAPTER if adapter == "v1" else str(C.RUNS / adapter / "adapter")
model = PeftModel.from_pretrained(base, src).eval()

settings = {
    "full (penalty 1.15 + no repeated 4-grams)": C.DECODE,
    "llama.cpp-compatible (penalty 1.15 only)": dict(C.DECODE, no_repeat_ngram_size=0),
    "greedy, no penalty (the old setting)": dict(do_sample=False),
}
report = {}
for name, dec in settings.items():
    for seed in (42, 43) if dec.get("do_sample") else (42,):
        ans = C.generate(model, tok, qs, decode=dec, seed=seed)
        reps = [C.repetition(a) for a in ans]
        loops = [a for a, r in zip(ans, reps) if r[1]]
        report[f"{name} | seed {seed}"] = dict(
            answers=len(ans), loop_rate=round(len(loops) / len(ans), 3),
            repeated_3gram=round(statistics.mean(r[0] for r in reps), 3),
            avg_words=round(statistics.mean(C.nwords(a) for a in ans), 1),
            empty=sum(not a.strip() for a in ans), loop_examples=[l[:300] for l in loops[:3]])
        r = report[f"{name} | seed {seed}"]
        print(f"{adapter:12s} {name:44s} seed {seed}: loops {r['loop_rate']:.1%} ({len(loops)}/{len(ans)}) "
              f"| repeated 3-grams {r['repeated_3gram']:.3f} | {r['avg_words']} words | empty {r['empty']}")
(C.RUNS / adapter / "loop_check.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
