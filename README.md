# talk-like-elon-llm

End-to-end LLM pipeline fine-tuned on Elon Musk interview transcripts using Unsloth (LoRA), quantized to 4-bit GGUF, hosted on Hugging Face, and served via a FastAPI + Codespaces backend with a web chat UI.

> This is an unofficial imitation. The models copy Elon Musk's style and can invent claims he never made. Do not present their output as his real words.

## Models (Hugging Face)

All models are public. Collection: [Talk Like Elon](https://huggingface.co/collections/bassatbassat/talk-like-elon-6b11728a277a03907adf4f5d)

| Model | Base model | Merged model + GGUF (Q4_K_M) | LoRA adapter only |
|---|---|---|---|
| LFM2.5 1.2B | `unsloth/LFM2.5-1.2B-Instruct` | [bassatbassat/elon-lfm2.5-1.2b](https://huggingface.co/bassatbassat/elon-lfm2.5-1.2b), file `elon-lfm2.5-1.2b.Q4_K_M.gguf` | [bassatbassat/elon-lfm2.5-1.2b-lora](https://huggingface.co/bassatbassat/elon-lfm2.5-1.2b-lora) |
| Granite 4.1 3B | `unsloth/granite-4.1-3b` | [bassatbassat/elon-granite-4.1-3b](https://huggingface.co/bassatbassat/elon-granite-4.1-3b), file `elon-granite-4.1-3b.Q4_K_M.gguf` | [bassatbassat/elon-granite-4.1-3b-lora](https://huggingface.co/bassatbassat/elon-granite-4.1-3b-lora) |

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

## Notebooks

Stored in `notebooks/`:

- `talk-like-elon-lfm.ipynb`: full run for LFM2.5 1.2B (with outputs).
- `talk-like-elon-granite.ipynb`: full run for Granite 4.1 3B (with outputs).
- `talk-like-elon-sampled-eval.ipynb`: sampled re-evaluation with BERTScore (with outputs). Writes `eval_sampled_results.json`.
- `notebook.ipynb`: the single template notebook, with the config switch `RUN = "lfm"` or `"granite"`.

All runs were executed on Kaggle (GPU). The Hugging Face token is read from the Kaggle secret `HF_TOKEN`.

## Status

- Part 1 (dataset): `data/elon_qa.json`
- Part 2 (modelling): done. Two models trained, evaluated, exported to GGUF, and published.
- Still to do: API (`app/`), web UI (`ui/`), `requirements.txt`, `.devcontainer/`, `report.pdf`.


## Part 4 - Published Quantized Models

| Model | Format | Size | Hugging Face |
|---|---|---|---|
| LFM2.5 1.2B | GGUF Q4_K_M | 731 MB | [Download Model](https://huggingface.co/Yarahossam3077/elon-lfm2.5-1.2b) |
| Granite 4.1 3B | GGUF Q4_K_M | 2.10 GB | [Download Model](https://huggingface.co/Yarahossam3077/elon-granite-4.1-3b) |

Republished and validated by Yarahossam3077 using GitHub Codespaces, based on the original team-trained models.
