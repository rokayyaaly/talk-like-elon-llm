// Talk Like Elon: chat client for the FastAPI service (GET /health, POST /chat).

// The API is the same origin by default (FastAPI serves this page).
// ?api=https://host overrides it and is remembered, for a UI hosted elsewhere.
const params = new URLSearchParams(location.search);
if (params.has("api")) localStorage.setItem("tle-api", params.get("api"));
const API = (params.get("api") || localStorage.getItem("tle-api") || "").replace(/\/+$/, "");
const REQUEST_TIMEOUT_MS = 180_000;
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

const $ = (id) => document.getElementById(id);
const els = {
  form: $("desk"), question: $("question"), send: $("send"), sendLabel: $("send-label"),
  transcript: $("transcript"), cue: $("cue"), tallyText: $("tally-text"),
  feedLamp: $("feed-lamp"), feedText: $("feed-text"), modelLink: $("model-link"),
  temp: $("temperature"), tempOut: $("temp-out"), tokens: $("max-tokens"), tokensOut: $("tokens-out"),
  seed: $("seed"), countN: $("count-n"), count: $("count"), vu: $("vu"),
};

// ---------- Stage ----------
let stage = { setState() {}, speak() {} };
import("./stage.js")
  .then(({ createStage }) => { stage = createStage($("stage"), { vuEl: els.vu, reducedMotion }); })
  .catch((err) => { console.warn("3D stage unavailable:", err); document.body.classList.add("no-webgl"); });

function setState(state) {
  document.body.dataset.state = state;
  stage.setState(state);
  els.tallyText.textContent = { idle: "Standby", thinking: "On air · thinking", talking: "On air", fault: "Off air" }[state];
}

// ---------- Session timecode ----------
const sessionStart = performance.now();
function timecode() {
  const s = Math.floor((performance.now() - sessionStart) / 1000);
  const pad = (n) => String(n).padStart(2, "0");
  return `${pad(Math.floor(s / 3600))}:${pad(Math.floor(s / 60) % 60)}:${pad(s % 60)}`;
}

// ---------- Health ----------
async function checkHealth() {
  try {
    const res = await fetch(`${API}/health`, { cache: "no-store" });
    if (!res.ok) throw new Error(res.status);
    const h = await res.json();
    els.feedLamp.dataset.ok = "true";
    els.feedText.textContent = "Studio connected";
    const name = h.model?.split("/").pop() ?? "model";
    const version = h.model_version ? ` ${h.model_version.toUpperCase()}` : "";
    els.modelLink.textContent = `${name}${version} · ${h.quantization}`;
    els.modelLink.href = h.revision
      ? `https://huggingface.co/${h.model}/tree/${h.revision}`
      : `https://huggingface.co/${h.model}`;
    return true;
  } catch {
    els.feedLamp.dataset.ok = "false";
    els.feedText.textContent = "Studio offline · is the API running?";
    return false;
  }
}
checkHealth();
setInterval(() => { if (document.body.dataset.state === "idle" || document.body.dataset.state === "fault") checkHealth(); }, 30_000);

// ---------- Desk controls ----------
els.temp.addEventListener("input", () => { els.tempOut.textContent = Number(els.temp.value).toFixed(2).replace(/0$/, ""); });
els.tokens.addEventListener("input", () => { els.tokensOut.textContent = els.tokens.value; });

function autosize() {
  els.question.style.height = "auto";
  els.question.style.height = `${Math.min(els.question.scrollHeight, 180)}px`;
  const n = els.question.value.length;
  els.countN.textContent = n;
  els.count.dataset.near = String(n > 1800);
}
els.question.addEventListener("input", autosize);
els.question.addEventListener("keydown", (ev) => {
  if (ev.key === "Enter" && !ev.shiftKey && !ev.isComposing) {
    ev.preventDefault();
    els.form.requestSubmit();
  }
});
document.querySelectorAll(".cue-card").forEach((btn) =>
  btn.addEventListener("click", () => { els.question.value = btn.textContent; autosize(); els.form.requestSubmit(); })
);

// ---------- Transcript ----------
const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
};
function meta(who, whoCls) {
  const row = el("div", "seg-meta");
  row.append(el("span", whoCls, who), el("span", "tc", timecode()));
  return row;
}
function scrollToEnd() { els.transcript.scrollTop = els.transcript.scrollHeight; }

function addQuestion(text) {
  els.cue?.remove();
  document.body.classList.add("has-transcript");
  const li = el("li", "seg seg-q");
  li.append(meta("You asked", "who-q"), el("p", "q-text", text));
  els.transcript.append(li);
  return li;
}

function addPendingAnswer() {
  const li = el("li", "seg seg-a");
  const status = el("div", "working");
  const dots = el("span", "working-dots");
  dots.append(el("i"), el("i"), el("i"));
  const timer = el("span", "tc", "0.0 s");
  status.append(dots, el("span", null, "Thinking on CPU"), timer);
  li.append(meta("Elon-style answer", "who-a"), status);
  els.transcript.append(li);
  scrollToEnd();
  const t0 = performance.now();
  const iv = setInterval(() => { timer.textContent = `${((performance.now() - t0) / 1000).toFixed(1)} s`; }, 100);
  return { li, status, stop: () => clearInterval(iv) };
}

async function revealAnswer(li, status, answer, latencyMs) {
  status.remove();
  const p = el("p", "a-text");
  li.append(p);
  const text = answer || "(The model returned an empty answer. Try again or raise the temperature.)";
  const words = text.split(/(\s+)/);
  setState("talking");
  if (reducedMotion) {
    p.textContent = text;
  } else {
    const caret = el("span", "caret");
    const span = document.createElement("span");
    p.append(span, caret);
    // Speaking pace: about 4 words per second, faster for long answers.
    const perWord = Math.max(70, Math.min(240, 9000 / Math.max(words.length / 2, 1)));
    for (const w of words) {
      span.textContent += w;
      if (w.trim()) {
        stage.speak(Math.min(1, w.length / 6));
        await new Promise((r) => setTimeout(r, perWord + (/[.,!?;:]$/.test(w) ? perWord * 1.5 : 0)));
        if (els.transcript.scrollHeight - els.transcript.scrollTop - els.transcript.clientHeight < 140) scrollToEnd();
      }
    }
    caret.remove();
  }
  const wordCount = text.trim().split(/\s+/).length;
  const foot = el("div", "a-foot");
  foot.append(el("span", null, `${(latencyMs / 1000).toFixed(1)} s on CPU`), el("span", null, `${wordCount} words`));
  const copy = el("button", null, "Copy");
  copy.type = "button";
  copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(text); copy.textContent = "Copied"; }
    catch { copy.textContent = "Copy failed"; }
    setTimeout(() => (copy.textContent = "Copy"), 1600);
  });
  foot.append(copy);
  li.append(foot);
  scrollToEnd();
}

function showFault(li, status, message, retry) {
  status?.remove();
  const box = el("div", "fault");
  box.append(el("p", null, message));
  if (retry) {
    const btn = el("button", null, "Ask again");
    btn.type = "button";
    btn.addEventListener("click", () => { li.previousElementSibling?.remove(); li.remove(); retry(); });
    box.append(btn);
  }
  li.append(box);
  scrollToEnd();
}

function errorMessage(status, body) {
  if (status === 422) {
    const detail = Array.isArray(body?.detail) ? body.detail[0] : null;
    const field = detail?.loc?.at(-1);
    if (field === "question") return "The question must be between 1 and 2000 characters.";
    if (field) return `The ${String(field).replace(/_/g, " ")} setting is out of range: ${detail.msg}.`;
    return "The request was rejected as invalid.";
  }
  if (status >= 500) return "The studio hit an error while generating. Try again in a moment.";
  return `Unexpected response from the API (${status}).`;
}

// ---------- Ask ----------
let busy = false;
async function ask(question) {
  if (busy) return;
  busy = true;
  els.send.disabled = true;
  els.send.setAttribute("aria-busy", "true");
  setState("thinking");

  const body = { question, max_new_tokens: Number(els.tokens.value), temperature: Number(els.temp.value) };
  const seed = els.seed.value.trim();
  if (seed !== "" && Number.isInteger(Number(seed))) body.seed = Number(seed);

  addQuestion(question);
  const pending = addPendingAnswer();
  const ctrl = new AbortController();
  const timeout = setTimeout(() => ctrl.abort(), REQUEST_TIMEOUT_MS);
  const retry = () => ask(question);

  try {
    const res = await fetch(`${API}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: ctrl.signal,
    });
    const data = await res.json().catch(() => null);
    pending.stop();
    if (!res.ok) {
      setState("fault");
      showFault(pending.li, pending.status, errorMessage(res.status, data), res.status >= 500 ? retry : null);
    } else {
      await revealAnswer(pending.li, pending.status, data.answer, data.latency_ms);
      setState("idle");
    }
  } catch (err) {
    pending.stop();
    setState("fault");
    const msg = err.name === "AbortError"
      ? "No answer after 3 minutes. The CPU may be overloaded. Try a shorter max length."
      : "Can't reach the studio. Check that the API is running and the port is public.";
    showFault(pending.li, pending.status, msg, retry);
    checkHealth();
  } finally {
    clearTimeout(timeout);
    busy = false;
    els.send.disabled = false;
    els.send.removeAttribute("aria-busy");
    if (document.body.dataset.state === "fault") setTimeout(() => { if (!busy) setState("idle"); }, 2500);
  }
}

els.form.addEventListener("submit", (ev) => {
  ev.preventDefault();
  const q = els.question.value.trim();
  if (!q) { els.question.focus(); return; }
  if (busy) return;
  els.question.value = "";
  autosize();
  ask(q.slice(0, 2000));
});
