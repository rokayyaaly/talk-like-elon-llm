"""Compare runs in ~/elon-runs on the same 50 test questions.

  python local/evaluate.py base v1 v2-baseline ...      # prints a table, writes ~/elon-runs/compare.md

Style score: a classifier (TF-IDF word + character n-grams, logistic regression) trained to tell
Elon's real training answers from the base model's answers to the same training questions.
It reports the mean probability that an answer is "real Elon". The real test answers are scored too,
as the ceiling. It needs a run named "base" generated with --negatives.
"""
import json
import statistics
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, make_pipeline

import common as C

runs = sys.argv[1:] or ["base"]
train, val, test, eval_set = C.load_splits()
refs = [p["answer"] for p in eval_set]
gens = {r: json.loads((C.RUNS / r / "generations.json").read_text(encoding="utf-8")) for r in runs}
logs = {r: json.loads((C.RUNS / r / "log.json").read_text(encoding="utf-8")) for r in runs}

# ---- style classifier ----
neg = json.loads((C.RUNS / "base" / "generations.json").read_text(encoding="utf-8")).get("train_answers")
clf = None
if neg:
    pos = [p["answer"] for p in train]
    clf = make_pipeline(
        FeatureUnion([("w", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
                      ("c", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True))]),
        LogisticRegression(max_iter=2000, C=2.0, class_weight="balanced"))
    clf.fit(pos + neg, [1] * len(pos) + [0] * len(neg))


def style(texts):
    return statistics.mean(clf.predict_proba(texts)[:, 1]) if clf else float("nan")


from sentence_transformers import SentenceTransformer, util
_emb = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
_q_emb = _emb.encode([p["question"] for p in eval_set], convert_to_tensor=True)
_ref_emb = _emb.encode(refs, convert_to_tensor=True)


def row(name, ans, log=None):
    reps = [C.repetition(a) for a in ans]
    a_emb = _emb.encode(ans, convert_to_tensor=True)
    return dict(
        run=name,
        style=style(ans),
        relevance=util.cos_sim(a_emb, _q_emb).diagonal().mean().item(),   # answer stays on the question's topic
        meaning=util.cos_sim(a_emb, _ref_emb).diagonal().mean().item(),    # says something like what Elon said
        rougeL=statistics.mean(C.rouge_l(r, a) for r, a in zip(refs, ans)),
        words=statistics.mean(C.nwords(a) for a in ans),
        loops=statistics.mean(1.0 if x[1] else 0.0 for x in reps),
        rep3=statistics.mean(x[0] for x in reps),
        filler=C.filler_rate(ans),
        distinct2=C.distinct2(ans),
        ai_tells=C.ai_tells(ans),
        val_loss=(log or {}).get("best_val_loss"),
        minutes=(log or {}).get("train_minutes"),
    )


rows = [row("REAL ELON (test answers)", refs)] + [row(r, gens[r]["eval"], logs[r]) for r in runs]
cols = ["run", "style", "relevance", "meaning", "rougeL", "words", "loops", "rep3", "filler", "distinct2", "ai_tells", "val_loss", "minutes"]
fmt = lambda v: "-" if v is None else (f"{v:.3f}" if isinstance(v, float) else str(v))
lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
lines += ["| " + " | ".join(fmt(r[c]) for c in cols) + " |" for r in rows]
table = "\n".join(lines)
print(table)
print("\nstyle = classifier P(real Elon), higher is better | loops = share of answers with a 4-gram repeated 3+ times"
      "\nfiller = filler words per 1k words | ai_tells = share of answers with chatbot phrasing/markdown")
(C.RUNS / "compare.md").write_text(table + "\n", encoding="utf-8")
