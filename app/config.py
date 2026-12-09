"""Service settings. Values match the published model and the training notebook."""

import os

# Quantized fine-tuned model on Hugging Face (downloaded at startup, never committed to git).
# LFM2.5 was chosen for CPU serving: ~3x faster than Granite in Codespaces (see quantization/README.md).
HF_REPO_ID = "bassatbassat/elon-lfm2.5-1.2b"
GGUF_FILENAME = "elon-lfm2.5-1.2b.Q4_K_M.gguf"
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

# Decoding settings from the sampled evaluation (README "Evaluation"): they cut the
# fine-tuned model's loop rate from 78% (greedy, no penalty) to 9%.
TOP_P = 1.0
TOP_K = 0  # 0 = disabled
MIN_P = 0.0
REPEAT_PENALTY = 1.05
