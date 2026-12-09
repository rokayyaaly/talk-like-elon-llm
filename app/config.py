"""Service settings. Values match the published model and the training notebook."""

import os

# Quantized fine-tuned model on Hugging Face (downloaded at startup, never committed to git).
# LFM2.5 V2 was chosen for CPU serving: 3.33x the token throughput of Granite in Codespaces
# (Part 4 V2 benchmark, quantization/README.md and quantization/results_v2.json).
# The repo and revision are the exact ones that benchmark ran on; the file's SHA-256 matches
# the original upload in bassatbassat/elon-lfm2.5-1.2b. Override both with environment variables.
HF_REPO_ID = os.environ.get("HF_REPO_ID", "Yarahossam3077/elon-lfm2.5-1.2b")
HF_REVISION = os.environ.get("HF_REVISION", "2425247023a487954a18861f1a8140b04d8c296b")
GGUF_FILENAME = "elon-lfm2.5-1.2b.Q4_K_M.gguf"
# Checked at startup; set GGUF_SHA256="" to skip (e.g. when pointing HF_REPO_ID at another file).
GGUF_SHA256 = os.environ.get(
    "GGUF_SHA256", "71d44d3e0a57b61384f5716d886b9ca763700ec040bb425a8935c8ad6a772631"
)
MODEL_VERSION = "v2"
BASE_MODEL = "unsloth/LFM2.5-1.2B-Instruct"
QUANTIZATION = "Q4_K_M"

# Same system prompt as training and evaluation (notebook.ipynb), so the API matches the model.
SYSTEM_PROMPT = (
    "You are Elon Musk answering an interviewer's question. Reply in the first person, "
    "in his direct, conversational style: short sentences, first-principles reasoning, "
    "concrete numbers, and dry humor. Never say that you are an AI."
)

# Request defaults and limits (project contract).
DEFAULT_MAX_NEW_TOKENS = 256
DEFAULT_TEMPERATURE = 0.7
MAX_QUESTION_CHARS = 2000
MAX_NEW_TOKENS_LIMIT = 512
MAX_TEMPERATURE = 1.5

# llama.cpp runtime (CPU only).
# Context large enough for any valid request: a character can take up to 4 byte-level
# tokens (e.g. emoji or rare scripts), plus the system prompt, chat template and the answer.
N_CTX = 4 * MAX_QUESTION_CHARS + 256 + MAX_NEW_TOKENS_LIMIT  # 8768
N_THREADS = int(os.environ.get("N_THREADS", os.cpu_count() or 2))

# Decoding settings of the Part 4 V2 benchmark and the README "Answer settings for the API":
# repetition penalty 1.15 cuts the V2 model's loop rate from 77% (greedy) to 2-4%.
TOP_P = 0.9
TOP_K = 0  # 0 = disabled
MIN_P = 0.0
REPEAT_PENALTY = 1.15
