"""Talk Like Elon - FastAPI service.

Run from the repository root:
    uvicorn app.main:app --host 0.0.0.0 --port 8000
"""

import hashlib
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from huggingface_hub import hf_hub_download
from llama_cpp import Llama
from pydantic import BaseModel, Field, StringConstraints

from app import config

# One model for the whole process, loaded at startup. llama.cpp is not thread-safe,
# so requests take turns on it.
state: dict = {}
model_lock = threading.Lock()


def download_model() -> str:
    """Return the local path of the GGUF file, downloading it from Hugging Face if needed."""
    path = hf_hub_download(
        repo_id=config.HF_REPO_ID, filename=config.GGUF_FILENAME, revision=config.HF_REVISION
    )
    if config.GGUF_SHA256:
        digest = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                digest.update(chunk)
        if digest.hexdigest() != config.GGUF_SHA256:
            raise RuntimeError(
                f"{config.GGUF_FILENAME} does not match the benchmarked V2 model "
                f"(sha256 {digest.hexdigest()}, expected {config.GGUF_SHA256})"
            )
    return path


@asynccontextmanager
async def lifespan(app: FastAPI):
    path = download_model()
    state["llm"] = Llama(
        model_path=path,
        n_ctx=config.N_CTX,
        n_threads=config.N_THREADS,
        n_gpu_layers=0,  # CPU only
        verbose=False,
    )
    yield
    state.pop("llm").close()


app = FastAPI(
    title="Talk Like Elon",
    description=(
        "Answers questions in the style of Elon Musk with a fine-tuned, Q4_K_M-quantized model (LFM2.5 1.2B V2). "
        "Unofficial imitation: answers can contain claims he never made."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# The browser UI calls the API directly from another origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=config.MAX_QUESTION_CHARS),
    ] = Field(examples=["What do you think about Mars?"])
    max_new_tokens: int = Field(
        default=config.DEFAULT_MAX_NEW_TOKENS, ge=1, le=config.MAX_NEW_TOKENS_LIMIT, strict=True
    )
    temperature: float = Field(default=config.DEFAULT_TEMPERATURE, ge=0.0, le=config.MAX_TEMPERATURE)
    seed: Optional[int] = Field(default=None, strict=True)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"question": "What do you think about Mars?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42}
            ]
        }
    }


class ChatResponse(BaseModel):
    answer: str
    latency_ms: int


class HealthResponse(BaseModel):
    status: str
    model: str
    model_version: str
    revision: str
    base_model: str
    quantization: str


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        model=config.HF_REPO_ID,
        model_version=config.MODEL_VERSION,
        revision=config.HF_REVISION,
        base_model=config.BASE_MODEL,
        quantization=config.QUANTIZATION,
    )


# A plain `def` endpoint runs in FastAPI's thread pool, so a long generation
# does not block /health or /docs.
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    # Every question is answered on its own: no conversation history.
    messages = [
        {"role": "system", "content": config.SYSTEM_PROMPT},
        {"role": "user", "content": req.question},
    ]
    with model_lock:
        start = time.perf_counter()
        out = state["llm"].create_chat_completion(
            messages=messages,
            max_tokens=req.max_new_tokens,
            temperature=req.temperature,  # 0 = greedy
            top_p=config.TOP_P,
            top_k=config.TOP_K,
            min_p=config.MIN_P,
            repeat_penalty=config.REPEAT_PENALTY,
            # llama.cpp seeds are 32-bit unsigned; fold any integer into that range.
            seed=None if req.seed is None else req.seed % 2**32,
        )
        latency_ms = round((time.perf_counter() - start) * 1000)
    answer = (out["choices"][0]["message"]["content"] or "").strip()
    return ChatResponse(answer=answer, latency_ms=latency_ms)


# The web chat UI (ui/) at "/". Mounted last so /chat, /health and /docs keep priority.
UI_DIR = Path(__file__).resolve().parent.parent / "ui"
if UI_DIR.is_dir():
    app.mount("/", StaticFiles(directory=UI_DIR, html=True), name="ui")
