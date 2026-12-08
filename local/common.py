"""Shared pieces for local LFM training and evaluation (same split, prompt and decoding as notebooks/notebook.ipynb)."""
import collections
import json
import pathlib
import random
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNS = pathlib.Path.home() / "elon-runs"          # adapters, generations, results (outside the repo)
BASE_ID = "unsloth/LFM2.5-1.2B-Instruct"
V1_ADAPTER = "bassatbassat/elon-lfm2.5-1.2b-lora"  # the published v1 model, for comparison
SEED = 42

SYSTEM_PROMPT = (
    "You are Elon Musk answering an interviewer's question. Reply in the first person, "
    "in his direct, conversational style: short sentences, first-principles reasoning, "
    "concrete numbers, and dry humor. Never say that you are an AI."
)
DECODE = dict(do_sample=True, temperature=0.7, top_p=0.9, top_k=0,
              repetition_penalty=1.15, no_repeat_ngram_size=4)
SHOWCASE = ["What do you think about Mars?", "Why did you buy Twitter?",
            "What advice would you give to a young engineer?", "Are you worried about AI?",
            "How do you manage your time?", "What's the hardest part of building rockets?"]


def norm_ws(s):
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


def nwords(s):
    return len(s.split())


def load_splits(data_file=ROOT / "data" / "elon_qa_v2.json", val_fraction=0.10, min_train_q_words=9, n_eval=50):
    """Same cleaning and splits as the notebook: train / val (whole interviews) / test, plus the 50-question eval set."""
    raw = json.loads(pathlib.Path(data_file).read_text(encoding="utf-8"))
    for p in raw:
        p["question"], p["answer"], p["source_title"] = norm_ws(p["question"]), norm_ws(p["answer"]), norm_ws(p["source_title"])
        p["context"] = [dict(m, content=norm_ws(m["content"])) for m in p.get("context", [])]
    key = lambda p: re.sub(r"\W+", " ", (p["question"] + " || " + p["answer"]).lower()).strip()
    test = [p for p in raw if p["split"] == "test"]
    test_q = {re.sub(r"\W+", " ", p["question"].lower()).strip() for p in test}
    test_a = {re.sub(r"\W+", " ", p["answer"].lower()).strip() for p in test}
    seen, pool = set(), []
    for p in (p for p in raw if p["split"] == "train"):
        k = key(p)
        if k in seen:
            continue
        seen.add(k)
        if (re.sub(r"\W+", " ", p["question"].lower()).strip() in test_q
                or re.sub(r"\W+", " ", p["answer"].lower()).strip() in test_a):
            continue
        if nwords(p["question"]) < min_train_q_words and not p["context"]:
            continue
        pool.append(p)
    rng = random.Random(SEED)
    by_src = collections.defaultdict(list)
    for p in pool:
        by_src[p["source_title"]].append(p)
    target = round(val_fraction * len(pool))
    titles = sorted(by_src); rng.shuffle(titles)
    val_titles, n_val = [], 0
    for t in titles:
        if n_val >= target:
            break
        if n_val + len(by_src[t]) <= 1.3 * target:
            val_titles.append(t); n_val += len(by_src[t])
    val = [p for p in pool if p["source_title"] in val_titles]
    train = [p for p in pool if p["source_title"] not in val_titles]
    eval_pool = [p for p in test if nwords(p["question"]) >= 4]
    eval_set = random.Random(SEED).sample(eval_pool, min(n_eval, len(eval_pool)))
    return train, val, test, eval_set


class Retriever:
    """Finds Elon's real answers to the most similar questions (memory for retrieval-augmented prompts)."""

    def __init__(self, pairs, k=3, max_words=90):
        from sentence_transformers import SentenceTransformer
        self.pairs, self.k, self.max_words = pairs, k, max_words
        self.emb = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
        self.keys = self.emb.encode([p["question"] + " " + p["answer"] for p in pairs],
                                    convert_to_tensor=True, normalize_embeddings=True)

    def system_for(self, questions, exclude_titles=None):
        from sentence_transformers import util
        q = self.emb.encode(questions, convert_to_tensor=True, normalize_embeddings=True)
        hits = util.semantic_search(q, self.keys, top_k=self.k + 40)
        out = []
        for i, hs in enumerate(hits):
            ex = (exclude_titles or [None] * len(questions))[i]
            chosen = [self.pairs[h["corpus_id"]] for h in hs
                      if self.pairs[h["corpus_id"]]["source_title"] != ex][: self.k]
            notes = "\n".join(f"- Asked: {p['question'][:200]}\n  You said: {' '.join(p['answer'].split()[:self.max_words])}"
                              for p in chosen)
            out.append(SYSTEM_PROMPT + "\n\nThings you have said in earlier interviews (use them if they are relevant, "
                       "and keep your own voice):\n" + notes)
        return out


def make_messages(question, answer=None, context=None, system=SYSTEM_PROMPT):
    msgs = [{"role": "system", "content": system}] + list(context or []) + [{"role": "user", "content": question}]
    if answer is not None:
        msgs.append({"role": "assistant", "content": answer})
    return msgs


def encode_pair(tok, p, max_len, system=SYSTEM_PROMPT):
    """Prompt tokens masked with -100, loss on the answer only."""
    system = p.get("system", system)
    prompt =tok.apply_chat_template(make_messages(p["question"], context=p.get("context"), system=system),
                                     tokenize=False, add_generation_prompt=True)
    full = tok.apply_chat_template(make_messages(p["question"], p["answer"], p.get("context"), system=system), tokenize=False)
    assert full.startswith(prompt)
    pi = tok(prompt, add_special_tokens=False)["input_ids"]
    ci = tok(full[len(prompt):], add_special_tokens=False)["input_ids"]
    if len(pi) + len(ci) > max_len:
        return None
    return dict(input_ids=pi + ci, labels=[-100] * len(pi) + ci, attention_mask=[1] * (len(pi) + len(ci)))


def generate(model, tok, questions, contexts=None, max_new_tokens=200, bs=8, seed=SEED, decode=DECODE, system=SYSTEM_PROMPT,
             systems=None):
    """systems: one system prompt per question (retrieval); otherwise `system` for all."""
    import torch
    contexts = contexts or [None] * len(questions)
    systems = systems or [system] * len(questions)
    tok.padding_side = "left"
    outs = []
    for i in range(0, len(questions), bs):
        prompts = [tok.apply_chat_template(make_messages(q, context=c, system=s), tokenize=False, add_generation_prompt=True)
                   for q, c, s in zip(questions[i:i + bs], contexts[i:i + bs], systems[i:i + bs])]
        enc = tok(prompts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        torch.manual_seed(seed + i)
        with torch.no_grad():
            gen = model.generate(**enc, max_new_tokens=max_new_tokens, pad_token_id=tok.pad_token_id, **decode)
        outs += [tok.decode(g[enc["input_ids"].shape[1]:], skip_special_tokens=True).strip() for g in gen]
    tok.padding_side = "right"
    return outs


# ---------- metrics ----------
FILLERS = ["i think", "i mean", "you know", "sort of", "kind of", "like", "yeah", "well", "basically", "actually"]


def rouge_l(ref, pred):
    a, b = re.findall(r"\w+", ref.lower()), re.findall(r"\w+", pred.lower())
    if not a or not b:
        return 0.0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    lcs = prev[-1]
    if lcs == 0:
        return 0.0
    p, r = lcs / len(b), lcs / len(a)
    return 2 * p * r / (p + r)


def repetition(text):
    w = re.findall(r"\w+|[^\w\s]", text.lower())
    tri = list(zip(w, w[1:], w[2:]))
    quad = collections.Counter(zip(w, w[1:], w[2:], w[3:]))
    return (1 - len(set(tri)) / len(tri) if tri else 0.0), any(c >= 3 for c in quad.values())


def filler_rate(texts):
    words = sum(nwords(t) for t in texts) or 1
    low = " ".join(t.lower() for t in texts)
    return 1000 * sum(len(re.findall(r"\b" + f + r"\b", low)) for f in FILLERS) / words


def distinct2(texts):
    bi = [b for t in texts for b in zip(t.lower().split(), t.lower().split()[1:])]
    return len(set(bi)) / len(bi) if bi else 0.0


def ai_tells(texts):
    """Share of answers that sound like a chatbot, not a person talking."""
    pat = re.compile(r"\b(as an ai|language model|i'm elon musk|as elon musk|here's|in summary|great question|"
                     r"certainly|absolutely!|let me break|first,|second,|\*\*|^- |\n- |#)", re.I | re.M)
    return sum(bool(pat.search(t)) for t in texts) / max(1, len(texts))
