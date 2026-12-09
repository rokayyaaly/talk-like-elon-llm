# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/JS with Three.js vendored in `ui/vendor` (no CDN, no build step). The FastAPI service (`app/`) serves the UI at `/` from the same origin as `/chat` and `/health`.

## Users

Course instructors, teammates and demo visitors trying the fine-tuned model. They open one link to the Codespace, ask a few questions, and judge how well a small fine-tuned model imitates Elon Musk's interview style.

## Product Purpose

Talk Like Elon is an end-to-end LLM course project: interview transcripts → LoRA fine-tune (LFM2.5 1.2B) → Q4_K_M GGUF on Hugging Face → FastAPI on CPU → web chat UI. The UI is the part people actually see: success is a visitor getting an in-style answer within seconds and understanding what they are talking to.

## Positioning

A small model that runs on a CPU and was fine-tuned on 1,278 real interview Q&A pairs, with its evaluation published in the README. It does not claim to be Elon Musk.

## Operating Context

- One question per request, with no conversation memory (the API keeps no history).
- CPU inference: an answer takes roughly 4–15 s. The UI must make waiting feel intentional.
- The model loads at startup; `/health` reports the model, base model and quantization.
- Request settings: `max_new_tokens` 1–512 (default 256), `temperature` 0–1.5 (default 0.7, 0 = greedy), optional `seed`.

## Capabilities and Constraints

- Endpoints: `GET /health`, `POST /chat` → `{answer, latency_ms}`, and 422 on invalid input. Questions can be up to 2000 characters.
- The 3D figure is an original stylized founder bust, not a likeness of Elon Musk (confirmed decision).
- The fine-tuned model sometimes loops or invents claims.

## Brand Commitments

- Name: "Talk Like Elon".
- A required disclaimer, visible on the page: this is an unofficial imitation, and answers can contain claims he never made. They must not be presented as his real words.

## Evidence on Hand

- Evaluation numbers in README.md (ROUGE-L, BERTScore, loop rates) and quantization numbers in `quantization/README.md`.
- Model links: `Yarahossam3077/elon-lfm2.5-1.2b` (V2, the Part 4 benchmarked copy of `bassatbassat/elon-lfm2.5-1.2b`) and the LoRA repo `bassatbassat/elon-lfm2.5-1.2b-lora`.
- No testimonials, users or press exist. Do not invent any.

## Product Principles

1. Honesty first: always label it an imitation, and show the real latency and model details.
2. Waiting is part of the experience: CPU inference is slow, so make it legible, not hidden.
3. One link works: no setup for the visitor beyond opening the page.
