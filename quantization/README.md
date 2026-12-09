# Part 4 - Quantization and Hugging Face

## Objective

Validate the published Q4_K_M GGUF models and
evaluate their suitability for CPU deployment.

## Quantization Method

The fine-tuned LoRA adapters were merged with their
base models and exported using Unsloth and llama.cpp.
Q4_K_M mixed-precision quantization was applied.

## Hugging Face Models

- https://huggingface.co/bassatbassat/elon-lfm2.5-1.2b
- https://huggingface.co/bassatbassat/elon-granite-4.1-3b

Both models were downloaded without authentication
and successfully executed on CPU in GitHub Codespaces.

## Before and After Quantization

Results from the individual training notebooks:

| Model | F16 Size | Q4_K_M Size | Reduction |
|---|---:|---:|---:|
| LFM2.5 | 2.343 GB | 0.731 GB | 68.8% |
| Granite | 6.810 GB | 2.100 GB | 69.2% |

| Model | F16 tok/s | Q4_K_M tok/s |
|---|---:|---:|
| LFM2.5 | 7.697 | 16.123 |
| Granite | 3.091 | 6.181 |

| Model | F16 ROUGE-L | Q4_K_M ROUGE-L |
|---|---:|---:|
| LFM2.5 | 0.090 | 0.129 |
| Granite | 0.106 | 0.078 |

These historical results use 10 test questions.
The combined root notebook contains a different run
with different measurements.

## Independent Codespaces Benchmark

- Hardware: GitHub Codespaces CPU
- CPU threads: 2
- Context size: 2048
- Held-out questions: 20 per model
- Temperature: 0.7
- Seed: 42
- Maximum generated tokens: 128
- Quality metric: ROUGE-L

| Metric | LFM2.5 | Granite |
|---|---:|---:|
| Size (MB) | 730.89 | 2099.50 |
| Average latency (s) | 6.008 | 18.704 |
| Tokens per second | 9.463 | 3.192 |
| Average ROUGE-L | 0.1319 | 0.1396 |

## Deployment Recommendation

LFM2.5 is recommended for CPU deployment because
it provides approximately 2.96 times higher token
throughput and significantly lower latency.

Granite achieved a slightly higher ROUGE-L score,
but the sample is insufficient to establish overall
answer quality or stylistic superiority.

## Deployment Configuration

HF_REPO_ID = Yarahossam3077/elon-lfm2.5-1.2b (V2; same file as bassatbassat/elon-lfm2.5-1.2b, SHA-256 verified)

HF_REVISION = 2425247023a487954a18861f1a8140b04d8c296b

GGUF_FILENAME = elon-lfm2.5-1.2b.Q4_K_M.gguf

BASE_MODEL = unsloth/LFM2.5-1.2B-Instruct

QUANTIZATION = Q4_K_M

Decoding (from the V2 benchmark): top_p 0.9, top_k 0, repeat_penalty 1.15.
These values live in app/config.py.

## Reproduction

From the repository root:

    pip install -r quantization/requirements.txt
    python quantization/benchmark.py

Actual benchmark outputs are saved in results.json.

## Limitations and Ethics

ROUGE-L measures lexical overlap rather than
factual correctness or personality similarity.

The independent benchmark compares two quantized
models, not F16 against Q4_K_M directly.

Generated responses are unofficial simulations
and must not be presented as authentic statements
made by Elon Musk.

Model weights are hosted on Hugging Face and
are not committed to GitHub.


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
