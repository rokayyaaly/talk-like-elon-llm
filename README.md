# talk-like-elon-llm

End-to-end LLM pipeline fine-tuned on Elon Musk interview transcripts using Unsloth (LoRA), quantized to 4-bit GGUF, hosted on Hugging Face, and served via a FastAPI + Codespaces backend with a web chat UI.

> This is an unofficial imitation. The models copy Elon Musk's style and can invent claims he never made. Do not present their output as his real words.

## Models (Hugging Face)

All models are public. Collection: [Talk Like Elon](https://huggingface.co/collections/bassatbassat/talk-like-elon-6b11728a277a03907adf4f5d)

| Model | Base model | Merged model + GGUF (Q4_K_M) | LoRA adapter only |
|---|---|---|---|
| LFM2.5 1.2B (**v2**) | `unsloth/LFM2.5-1.2B-Instruct` | [bassatbassat/elon-lfm2.5-1.2b](https://huggingface.co/bassatbassat/elon-lfm2.5-1.2b), file `elon-lfm2.5-1.2b.Q4_K_M.gguf` | [bassatbassat/elon-lfm2.5-1.2b-lora](https://huggingface.co/bassatbassat/elon-lfm2.5-1.2b-lora) |
| Granite 4.1 3B | `unsloth/granite-4.1-3b` | [bassatbassat/elon-granite-4.1-3b](https://huggingface.co/bassatbassat/elon-granite-4.1-3b), file `elon-granite-4.1-3b.Q4_K_M.gguf` | [bassatbassat/elon-granite-4.1-3b-lora](https://huggingface.co/bassatbassat/elon-granite-4.1-3b-lora) |

The LFM2.5 repos hold **v2** (the `v2-baseline` run below, trained on dataset v2). It replaced v1 in the same repos, so existing links and the API pick it up; v1 is still in each repo's commit history. Use the anti-loop answer settings below with it.

The GGUF files run on CPU with llama.cpp or llama-cpp-python. The LoRA repos need the matching base model to load.

The system prompt used in training and evaluation is the one in `app/config.py` so the API and the model match.

## Data

- `data/elon_qa.json`: the only question/answer file (Part 1, 1,278 pairs).
- `data/raw_interviews.json`: the 57 raw transcripts Part 1 scraped. Part 1 rebuilds `elon_qa.json` from this file.
- Root copies of `elon_qa.json`, `train.json`, and `test.json` were removed. Every pair in those files is already inside `data/elon_qa.json`. The old train/test files used a different split that overlaps the real test set.
- The published runs below dropped questions shorter than 4 words, then split by whole interview (`source_title`):
  - Train: 988 pairs
  - Validation: 113 pairs (3 interviews), used for loss and early checks
  - Test: 131 pairs (the dataset's `test` split), used for the final evaluation
- The notebook now drops questions of 8 words or fewer from train and validation only (reply fragments such as "And then?"). The test set is unchanged. That change has not been re-run yet, so the numbers below are from the earlier split.

### Dataset v2 (`data/elon_qa_v2.json`)

Built by `python scripts/build_qa_v2.py` from `data/raw_interviews.json`. The site has no more English transcripts than the 57 already scraped, so v2 gets more out of the same transcripts:

- Answers up to 400 words are kept (v1 dropped everything over 200 words, which removed Elon's longest and most substantive replies).
- Short follow-up questions ("You want to beat Gary.") carry the previous exchange in a `context` field instead of being trained without it.
- Answers under 12 words are dropped (v1: 8); duplicates from the split-part posts are matched on the answer too.
- The test split is the v1 test split, unchanged (131 pairs), so results stay comparable.

Result: 1,118 training-pool pairs with 85k answer words (v1: 1,147 pairs, 62k words); 707 pairs have context. `notebooks/notebook.ipynb` now trains on v2 with 5 epochs (best checkpoint kept), learning rate 1e-4, LoRA dropout 0.05, NEFTune noise and a 1,536-token length, and its sampled answers use repetition penalty 1.15 with no repeated 4-grams. v2 has not been trained on yet.

## Training

- Unsloth LoRA, rank 16, alpha 16, learning rate 2e-4, 3 epochs (186 steps), effective batch size 16, seed 42.
- Loss is computed on the answer tokens only; the prompt is masked.
- Hardware: Kaggle 2x T4 (one GPU used per run).
- LFM2.5 1.2B: 16-bit LoRA, about 6 min. Granite 4.1 3B: 4-bit base, about 16 min.

Validation loss (cross-entropy on the validation split):

| Model | Base | Fine-tuned | Perplexity (base → fine-tuned) |
|---|---|---|---|
| LFM2.5 1.2B | 4.24 | 2.69 | 69.5 → 14.7 |
| Granite 4.1 3B | 3.61 | 2.43 | 37.1 → 11.4 |

## Evaluation

All rows use the same 50 test questions (from 5 interviews). Each answer is compared with Elon's real reply.

- **Metrics:** ROUGE-L, cosine similarity (all-MiniLM-L6-v2), BERTScore F1 (roberta-large), average answer length in words, repeated 3-gram share, and loop rate (answers where a 4-gram repeats 3 or more times).
- **Sampled decoding:** temperature 0.7, top_p 1.0, top_k 0, repetition penalty 1.05. Values are the mean of two seeds (42 and 43).

| Model | Decoding | ROUGE-L | Cosine | BERTScore F1 | Avg words | Repeated 3-gram | Loop rate |
|---|---|---|---|---|---|---|---|
| LFM2.5 1.2B | base | 0.123 | 0.336 | 0.837 | 68.3 | 0.015 | 0.00 |
| LFM2.5 1.2B | fine-tuned | 0.134 | 0.263 | 0.842 | 66.1 | 0.036 | 0.09 |
| Granite 4.1 3B | base | 0.114 | 0.359 | 0.833 | 80.0 | 0.012 | 0.01 |
| Granite 4.1 3B | fine-tuned | 0.131 | 0.314 | 0.842 | 79.7 | 0.031 | 0.05 |

Reference length: real Elon answers average about 79 words.

### Greedy decoding (first check)

Greedy decoding was the first evaluation setting. It is listed here because the fine-tuned models loop badly under it.

| Model | Decoding | ROUGE-L | Cosine | BERTScore F1 | Avg words | Repeated 3-gram | Loop rate |
|---|---|---|---|---|---|---|---|
| LFM2.5 1.2B | base | 0.122 | 0.331 | 0.838 | 67.9 | 0.026 | 0.02 |
| LFM2.5 1.2B | fine-tuned | 0.130 | 0.254 | 0.833 | 68.0 | 0.607 | 0.78 |
| Granite 4.1 3B | base | 0.118 | 0.332 | 0.834 | 82.5 | 0.020 | 0.00 |
| Granite 4.1 3B | fine-tuned | 0.133 | 0.301 | 0.834 | 68.8 | 0.517 | 0.74 |

Findings:

- **Sampling fixes the looping.** Under greedy decoding, 78% (LFM) and 74% (Granite) of fine-tuned answers loop. With sampling, the loop rate drops to 9% and 5%.
- **Fine-tuned models are slightly closer to Elon's answers than the base models** on ROUGE-L (+0.011 LFM, +0.017 Granite, sampled) and BERTScore (+0.5 and +0.8 points).
- **Cosine similarity is lower for the fine-tuned models** (0.263 vs 0.336; 0.314 vs 0.359). Cosine rewards generic, on-topic wording, so the base models score higher on it.
- **Granite's earlier numbers did not reproduce.** The earlier Granite fine-tuned result (ROUGE-L 0.150, 51 words) was not reproduced in this evaluation, which gives 0.133 ROUGE-L and 68.8 words under greedy decoding. The base-model numbers match. The difference is probably the 4-bit base used during training versus the fp16 base used here. Treat 0.150 as unreliable.

### Is the BERTScore good?

Not on its own. Every row, including the untrained base models, scores 0.83 to 0.84. roberta-large BERTScore (without baseline rescaling) gives high values to any fluent, on-topic English text, so an absolute value near 0.84 says little. The fine-tuned gain is small (about 0.5 to 0.8 points), and we have not measured its noise yet. BERTScore also measures topical overlap, not whether the answer sounds like Elon. Judge it by the gap to the base model, and to a random-answer baseline, not by the raw value.

### Quantization (10 questions, CPU)

| Model | F16 size | Q4_K_M size | F16 speed | Q4_K_M speed |
|---|---|---|---|---|
| LFM2.5 1.2B | 2.34 GB | 0.73 GB | 7.7 tok/s | 16.1 tok/s |
| Granite 4.1 3B | 6.81 GB | 2.10 GB | 3.1 tok/s | 6.2 tok/s |

Quality differences between F16 and Q4_K_M were measured on only 10 questions and move in both directions, so they are not a reliable quality result.

## Answer settings for the API (stops the loops)

Greedy decoding makes the fine-tuned models repeat themselves. Use sampling with a repetition penalty:

| Setting | llama.cpp / llama-cpp-python | transformers |
|---|---|---|
| Temperature | `temperature=0.7` | `temperature=0.7, do_sample=True` |
| Top-p | `top_p=0.9` | `top_p=0.9, top_k=0` |
| Repetition penalty | `repeat_penalty=1.15` | `repetition_penalty=1.15` |
| No repeated 4-grams | not available | `no_repeat_ngram_size=4` |
| Answer length (optional) | `max_tokens=130` | `max_new_tokens=130` |

Loop rate on 134 questions (test set + fixed questions), 2 seeds; the real Elon transcripts score 6% on the same check:

| Model | Greedy (old setting) | Penalty 1.15 only (llama.cpp) | Penalty 1.15 + no repeated 4-grams |
|---|---|---|---|
| v1 LFM (published) | 59% | 0–1.5% | 0–0.7% |
| v2 LFM (local, dataset v2) | 77% | 2.2–3.7% | 0.7–2.2% |

## Local LFM experiments (`local/`)

LFM2.5 1.2B trained locally on one 8 GB laptop GPU (RTX 5070) with transformers + PEFT, about 8 minutes per run. Outputs go to `~/elon-runs/` (not in the repo).

```bash
cd local
PYTHON=path/to/python bash run_exp.sh v2-baseline                    # train with the notebook's v2 settings
PYTHON=path/to/python bash run_exp.sh base --generate-only base --negatives 400   # base answers (needed for the style score)
python evaluate.py base v1 v2-baseline                                # comparison table
python loop_check.py v2-baseline                                      # loop rate on all test questions
```

Results on 50 test questions. Style is a classifier's probability that an answer is a real Elon answer (trained on Elon's training answers against the base model's answers). Meaning is the embedding similarity to Elon's real answer.

| Model | Style | Meaning | Avg words | Note |
|---|---|---|---|---|
| Real Elon answers | 0.93 | 1.00 | 79 | ceiling |
| Base LFM (no fine-tuning) | 0.08 | 0.34 | 73 | chatbot voice |
| v1 (published) | 0.85 | 0.26 | 123 | |
| **v2** (dataset v2, 5 epochs, best checkpoint at epoch 2) | **0.89** | 0.28 | 123 | best voice |
| v2 + retrieval of Elon's past answers (trained) | 0.88 | 0.28 | 102 | closer to his real views on common topics |
| Other variants (temperature, length, LoRA rank 32, no short answers) | 0.87–0.90 | 0.24–0.27 | 97–141 | no gain beyond noise |

Conclusion: the 1.2B model copies Elon's voice well and no longer loops with the settings above, but it invents facts. Meaning scores differ by about 0.03 between runs from sampling alone, so the variants are not meaningfully different. A larger model (Qwen3-8B, `RUN = "qwen8b"` in the notebook) is the next step for content.

## Notebooks

Stored in `notebooks/`:

- `talk-like-elon-lfm.ipynb`: full run for LFM2.5 1.2B (with outputs).
- `talk-like-elon-granite.ipynb`: full run for Granite 4.1 3B (with outputs).
- `talk-like-elon-sampled-eval.ipynb`: sampled re-evaluation with BERTScore (with outputs). Writes `eval_sampled_results.json`.
- `notebook.ipynb`: the single template notebook, with the config switch `RUN = "lfm"`, `"granite"` or `"qwen8b"` (Qwen3-8B split across both Kaggle T4s). Trains on dataset v2 and writes an `examples_<RUN>.txt` file with 20 test answers.

All runs were executed on Kaggle (GPU). The Hugging Face token is read from the Kaggle secret `HF_TOKEN`.

## Status

- Part 1 (dataset): `data/elon_qa.json`
- Part 2 (modelling): done. Two models trained, evaluated, exported to GGUF, and published. The run with outputs is `notebook.ipynb` at the repository root.
- Part 4 (quantization): V2 benchmark in `quantization/results_v2.json`. LFM2.5 V2 is the model the API serves.
- Part 5 (service): `app/main.py`, `app/config.py`, `requirements.txt`, `.devcontainer/devcontainer.json`
- Part 6 (interface): `ui/`
- Report: `report.pdf`


## Part 4 - Published Quantized Models

| Model | Format | Size | Hugging Face |
|---|---|---|---|
| LFM2.5 1.2B | GGUF Q4_K_M | 731 MB | [Download Model](https://huggingface.co/Yarahossam3077/elon-lfm2.5-1.2b) |
| Granite 4.1 3B | GGUF Q4_K_M | 2.10 GB | [Download Model](https://huggingface.co/Yarahossam3077/elon-granite-4.1-3b) |

Republished and validated by Yarahossam3077 using GitHub Codespaces, based on the original team-trained models.


## Updated Part 4 Benchmark - V2

LFM2.5 was updated to V2. Granite remains unchanged.
Both published GGUF models were verified using SHA-256
and benchmarked on GitHub Codespaces.

| Metric | LFM2.5 V2 | Granite |
|---|---:|---:|
| Size (MB) | 730.89 | 2099.50 |
| Average latency (s) | 8.182 | 19.929 |
| Tokens/sec | 11.226 | 3.375 |
| ROUGE-L | 0.1177 | 0.1417 |

### Benchmark Settings

- 20 held-out questions per model
- CPU threads: 2
- Temperature: 0.7
- Top-p: 0.9
- Top-k: 0
- Repetition penalty: 1.15
- Maximum tokens: 256
- Seed: 42

### Updated Hugging Face Models

- https://huggingface.co/Yarahossam3077/elon-lfm2.5-1.2b
- https://huggingface.co/Yarahossam3077/elon-granite-4.1-3b

LFM2.5 V2 is recommended for CPU deployment,
with 3.33x higher token throughput than Granite.

Updated benchmark: quantization/benchmark_v2.py
Updated results: quantization/results_v2.json

Previous benchmark results are retained for reference.
Decoding settings differ between the two experiments,
so changes cannot be attributed solely to model weights.
