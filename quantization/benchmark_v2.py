import json
import time
import random
import os
import gc
import platform
from pathlib import Path
from statistics import mean
from huggingface_hub import HfApi, hf_hub_download
from llama_cpp import Llama
from rouge_score import rouge_scorer

SYSTEM_PROMPT = (
    "You are Elon Musk answering an interviewer's question. "
    "Reply in the first person, in his direct, conversational style: "
    "short sentences, first-principles reasoning, concrete numbers, "
    "and dry humor. Never say that you are an AI."
)

MODELS = {
    "LFM2.5": "elon-lfm2.5-1.2b",
    "Granite": "elon-granite-4.1-3b"
}

data = json.loads(
    Path("data/elon_qa.json").read_text(encoding="utf-8")
)

test = [
    x for x in data
    if x["split"] == "test"
    and len(x["question"].split()) >= 4
]

questions = random.Random(42).sample(test, 20)

scorer = rouge_scorer.RougeScorer(
    ["rougeL"], use_stemmer=True
)

results = {
    "environment": platform.platform(),
    "cpu_threads": 2,
    "quantization": "Q4_K_M",
    "temperature": 0.7,
    "seed": 42,
    "max_tokens": 256,
    "top_p": 0.9,
    "top_k": 0,
    "repeat_penalty": 1.15,
    "system_prompt": SYSTEM_PROMPT,
    "test_questions": len(questions),
    "models": {}
}

for name, repo in MODELS.items():
    print(f"\nTesting {name}...", flush=True)

    api = HfApi()
    target = f"Yarahossam3077/{repo}"
    source = api.model_info(
        f"bassatbassat/{repo}",
        files_metadata=True, token=False
    )
    personal = api.model_info(
        target, files_metadata=True, token=False
    )
    filename = f"{repo}.Q4_K_M.gguf"

    def file_hash(info):
        return next(f.lfs.sha256 for f in info.siblings
                    if f.rfilename == filename)

    assert file_hash(source) == file_hash(personal), "Model mismatch"
    print("SHA256 VERIFIED:", name, flush=True)

    path = hf_hub_download(
        repo_id=target,
        revision=personal.sha,
        filename=f"{repo}.Q4_K_M.gguf",
        token=False
    )

    model = Llama(
        model_path=path,
        n_ctx=2048,
        n_threads=2,
        n_gpu_layers=0,
        verbose=False
    )

    rows = []

    for i, item in enumerate(questions, 1):
        model.reset()
        start = time.perf_counter()

        output = model.create_chat_completion(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": item["question"]}
            ],
            max_tokens=256,
            top_p=0.9,
            top_k=0,
            repeat_penalty=1.15,
            temperature=0.7,
            seed=42
        )

        elapsed = time.perf_counter() - start
        answer = output["choices"][0]["message"]["content"] or ""
        tokens = output["usage"]["completion_tokens"]
        rouge = scorer.score(
            item["answer"], answer
        )["rougeL"].fmeasure

        rows.append({
            "question": item["question"],
            "reference": item["answer"],
            "answer": answer,
            "latency_seconds": elapsed,
            "tokens": tokens,
            "tokens_per_second": tokens / elapsed,
            "rougeL": rouge
        })

        print(
            f"{name}: {i}/{len(questions)} | "
            f"{elapsed:.2f}s | ROUGE-L={rouge:.3f}",
            flush=True
        )

    summary = {
        "size_MB": round(os.path.getsize(path) / 1e6, 2),
        "average_latency": round(
            mean(r["latency_seconds"] for r in rows), 3
        ),
        "tokens_per_second": round(
            sum(r["tokens"] for r in rows) /
            sum(r["latency_seconds"] for r in rows), 3
        ),
        "average_rougeL": round(
            mean(r["rougeL"] for r in rows), 4
        )
    }

    results["models"][name] = {
        "summary": summary,
        "repository": target,
        "revision": personal.sha,
        "sha256": file_hash(personal),
        "details": rows
    }

    Path("quantization/results_v2.json").write_text(
        json.dumps(results, indent=2),
        encoding="utf-8"
    )

    print(name, summary, flush=True)
    model.close()
    del model
    gc.collect()

print("\nBENCHMARK COMPLETED")
