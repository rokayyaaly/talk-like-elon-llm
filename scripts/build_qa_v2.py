"""Build data/elon_qa_v2.json from data/raw_interviews.json.

Run from the repo root:  python scripts/build_qa_v2.py

What changes compared with v1 (notebooks/dataset_prep.ipynb -> data/elon_qa.json):

1. Long answers are kept. v1 dropped every answer over 200 words, which removed
   Elon's most substantive replies. v2 keeps answers up to 400 words (about 550
   tokens, so a pair still fits a 1536-token training length).
2. Follow-ups keep their context. In v1, pairs such as
   "You want to beat Gary." -> "We want to beat Gary. He's not a patient little fellow..."
   were trained with no context, which teaches the model to answer with empty filler.
   v2 attaches the previous exchange (interviewer turn + Elon turn) as `context`
   when the question is short or is not a question. Those that have no previous
   exchange are dropped.
3. Answers shorter than 12 words are dropped (v1: 8). They are mostly "Yeah, exactly."
4. Duplicates are found on the answer as well as the question. The site has the
   same interview both as one long post and as split parts.
5. The test set is the v1 test set, unchanged (same 131 pairs), so results stay
   comparable with the published numbers. Training pairs from test interviews,
   and any training answer that shares a 12-word run with a test answer, are removed.

The parsing rules (speaker patterns, cleaning) are the same as in v1.
"""
import collections
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw_interviews.json"
V1 = ROOT / "data" / "elon_qa.json"
OUT = ROOT / "data" / "elon_qa_v2.json"

MIN_A_WORDS, MAX_A_WORDS = 12, 400
MAX_Q_WORDS = 200
NEEDS_CONTEXT_Q_WORDS = 12        # questions shorter than this (or without "?") get the previous exchange
MIN_Q_WORDS_NO_CONTEXT = 4        # without a previous exchange, shorter questions are dropped
CONTEXT_MAX_WORDS = 120           # each context turn is cut to its last N words
OVERLAP_N = 12                    # n-gram size for the train/test overlap check

# ---------- parsing and cleaning: same rules as v1 ----------
TURN = re.compile(r"^\s*(?:\[?\(?\d{1,2}:\d{2}(?::\d{2})?\)?\]?\s*)?"
                  r"(?P<spk>[A-Z][\w\.\-' ]{1,40}?)\s*(?:[\(\[]\s*\d{1,2}:\d{2}(?::\d{2})?\s*[\)\]])?\s*:\s*(?P<txt>.*)$")
TIME = re.compile(r"[\(\[]\s*\d{1,2}:\d{2}(?::\d{2})?\s*[\)\]]")
UNCLEAR = re.compile(r"\(\s*[…\.]{1,3}\s*(?:\d{1,2}:\d{2}(?::\d{2})?)?\s*\)|\[(?:inaudible|crosstalk|unintelligible)[^\]]*\]", re.I)
STAGE = re.compile(r"[\[\(][^\]\)]*\b(?:laugh\w*|applause|audience|music|chuckl\w*|pause)\b[^\]\)]*[\]\)]", re.I)


def is_musk(spk):
    s = spk.lower().strip()
    return "musk" in s or s in {"elon", "em"}


def clean(t):
    t = UNCLEAR.sub(" ", t)
    t = TIME.sub(" ", t)
    t = STAGE.sub(" ", t)
    t = t.replace("’", "'").replace("“", '"').replace("”", '"').replace("\xa0", " ")
    return re.sub(r"\s+", " ", t).strip()


def parse_turns(text):
    text = re.sub(r"\n\s*:", ":", text)   # Khan Academy style: name on one line, ": text" on the next
    turns = []
    for line in text.split("\n"):
        m = TURN.match(line)
        if m and len(m["spk"].split()) <= 4:
            turns.append(["Elon" if is_musk(m["spk"]) else "Other", m["txt"]])
        elif turns:
            turns[-1][1] += " " + line
    merged = []
    for who, txt in turns:
        if merged and merged[-1][0] == who:
            merged[-1][1] += " " + txt
        else:
            merged.append([who, txt])
    return merged


# ---------- helpers ----------
def words(s):
    return s.split()


def norm(s):
    return re.sub(r"\W+", " ", s.lower()).strip()


def ngrams(s, n=OVERLAP_N):
    w = norm(s).split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def tail(s, n=CONTEXT_MAX_WORDS):
    w = words(s)
    return s if len(w) <= n else "... " + " ".join(w[-n:])


def needs_context(q):
    return len(words(q)) < NEEDS_CONTEXT_Q_WORDS or "?" not in q


# ---------- build ----------
def main():
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    v1 = json.loads(V1.read_text(encoding="utf-8"))

    test = [dict(p, context=[]) for p in v1 if p["split"] == "test"]
    test_titles = {p["source_title"] for p in test}
    test_grams = set()
    for p in test:
        test_grams |= ngrams(p["answer"]) | ngrams(p["question"])

    stats = collections.Counter()
    seen_a, seen_q, train = set(), set(), []
    for it in raw:
        if it["title"] in test_titles:
            continue
        turns = parse_turns(it["text"])
        for i in range(1, len(turns)):
            (w1, q_raw), (w2, a_raw) = turns[i - 1], turns[i]
            if w1 != "Other" or w2 != "Elon":
                continue
            stats["candidates"] += 1
            if UNCLEAR.search(q_raw) or UNCLEAR.search(a_raw):
                stats["drop: unclear passage"] += 1; continue
            q, a = clean(q_raw), clean(a_raw)
            nq, na = len(words(q)), len(words(a))
            if na < MIN_A_WORDS:
                stats[f"drop: answer < {MIN_A_WORDS} words"] += 1; continue
            if na > MAX_A_WORDS:
                stats[f"drop: answer > {MAX_A_WORDS} words"] += 1; continue
            if nq > MAX_Q_WORDS:
                stats[f"drop: question > {MAX_Q_WORDS} words"] += 1; continue
            if re.search(r"[-–—]\s*$", a):
                stats["drop: answer cut off"] += 1; continue

            context = []
            if needs_context(q):
                prev = turns[i - 3:i - 1] if i >= 3 else []
                if (len(prev) == 2 and prev[0][0] == "Other" and prev[1][0] == "Elon"
                        and not UNCLEAR.search(prev[0][1] + prev[1][1])):
                    context = [{"role": "user", "content": tail(clean(prev[0][1]))},
                               {"role": "assistant", "content": tail(clean(prev[1][1]))}]
                    stats["kept with context"] += 1
                elif nq < MIN_Q_WORDS_NO_CONTEXT:
                    stats["drop: short question, no context"] += 1; continue

            ka, kq = norm(a), norm(q)
            if ka in seen_a or (kq in seen_q and nq >= MIN_Q_WORDS_NO_CONTEXT):
                stats["drop: duplicate (split-part posts)"] += 1; continue
            if ngrams(a) & test_grams or ngrams(q) & test_grams:
                stats["drop: overlaps a test pair"] += 1; continue
            seen_a.add(ka); seen_q.add(kq)
            train.append({"question": q, "answer": a, "context": context,
                          "source_title": clean(it["title"]), "source_url": it["url"], "split": "train"})

    data = train + test
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    tw = sum(len(words(p["answer"])) for p in train)
    v1_train = [p for p in v1 if p["split"] == "train"]
    v1w = sum(len(words(p["answer"])) for p in v1_train)
    print(json.dumps(dict(stats), indent=1))
    print(f"v1 train: {len(v1_train)} pairs, {v1w} answer words")
    print(f"v2 train: {len(train)} pairs, {tw} answer words, "
          f"{len({p['source_title'] for p in train})} interviews, "
          f"{sum(bool(p['context']) for p in train)} with context")
    print(f"test (unchanged from v1): {len(test)} pairs")
    print(f"saved -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
