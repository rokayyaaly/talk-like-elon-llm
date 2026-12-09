"""Run the same /chat requests on the unquantized model and on the Q4_K_M API, side by side.

Unquantized model = base model (unsloth/LFM2.5-1.2B-Instruct, full precision) + the
published LoRA adapter, merged in memory. No F16 GGUF is published, so this is the
"before quantization" model.

Usage (from the repository root, with the API running on port 8000):

    pip install -r quantization/requirements-unquantized.txt
    python quantization/compare_unquantized.py                       # built-in requests
    python quantization/compare_unquantized.py --requests my.json    # your own requests
    python quantization/compare_unquantized.py --no-api              # unquantized only

The requests file is a JSON list of /chat request bodies, e.g.
    [{"question": "What do you think about Mars?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42}]

Use temperature 0 to compare the two models: sampled answers differ between llama.cpp
and transformers even with the same seed, because they use different random generators.
"""

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import config  # noqa: E402  (same system prompt and decoding settings as the API)

LORA_REPO = "bassatbassat/elon-lfm2.5-1.2b-lora"

DEFAULT_REQUESTS = [
    {"question": "What do you think about Mars?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42},
    {"question": "Why did you buy Twitter?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42},
    {"question": "How do you think about building rockets from first principles?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42},
    {"question": "What worries you most about artificial intelligence?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42},
]


def load_unquantized():
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(LORA_REPO)  # carries the training chat template
    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    model = AutoModelForCausalLM.from_pretrained(config.BASE_MODEL, torch_dtype=dtype)
    model = PeftModel.from_pretrained(model, LORA_REPO).merge_and_unload()
    model.to("cuda" if torch.cuda.is_available() else "cpu").eval()
    return tokenizer, model


def ask_unquantized(tokenizer, model, req):
    import torch

    messages = [
        {"role": "system", "content": config.SYSTEM_PROMPT},
        {"role": "user", "content": req["question"].strip()},
    ]
    inputs = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True, return_tensors="pt", return_dict=True
    ).to(model.device)

    temperature = req.get("temperature", config.DEFAULT_TEMPERATURE)
    gen = dict(
        max_new_tokens=req.get("max_new_tokens", config.DEFAULT_MAX_NEW_TOKENS),
        repetition_penalty=config.REPEAT_PENALTY,
        pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
    )
    if temperature > 0:
        gen.update(do_sample=True, temperature=temperature, top_p=config.TOP_P, top_k=config.TOP_K)
        if req.get("seed") is not None:
            torch.manual_seed(req["seed"])
    else:
        gen.update(do_sample=False)

    start = time.perf_counter()
    with torch.no_grad():
        out = model.generate(**inputs, **gen)
    latency_ms = round((time.perf_counter() - start) * 1000)
    answer = tokenizer.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    return {"answer": answer, "latency_ms": latency_ms}


def ask_api(api_url, req):
    body = json.dumps(req).encode()
    r = urllib.request.Request(
        f"{api_url.rstrip('/')}/chat", data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(r, timeout=600) as resp:
        return json.load(resp)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--requests", type=Path, help="JSON list of /chat request bodies")
    p.add_argument("--api-url", default="http://localhost:8000", help="running Q4_K_M API")
    p.add_argument("--no-api", action="store_true", help="only run the unquantized model")
    p.add_argument("--out", type=Path, default=Path("quantization/unquantized_vs_q4.json"))
    args = p.parse_args()

    requests = json.loads(args.requests.read_text()) if args.requests else DEFAULT_REQUESTS

    print("Loading unquantized model (base + LoRA)...", flush=True)
    tokenizer, model = load_unquantized()

    rows = []
    for i, req in enumerate(requests, 1):
        row = {"request": req, "unquantized": ask_unquantized(tokenizer, model, req)}
        if not args.no_api:
            row["q4_k_m_api"] = ask_api(args.api_url, req)
        rows.append(row)

        print(f"\n=== [{i}/{len(requests)}] {req['question']}")
        print(f"--- unquantized ({row['unquantized']['latency_ms']} ms)\n{row['unquantized']['answer']}")
        if "q4_k_m_api" in row:
            print(f"--- Q4_K_M API ({row['q4_k_m_api']['latency_ms']} ms)\n{row['q4_k_m_api']['answer']}")

    args.out.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {args.out}")


if __name__ == "__main__":
    main()
