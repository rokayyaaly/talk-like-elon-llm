---
version: 1
slug: "ui-index-html"
primary_target: "ui/index.html"
related_targets: []
---

# Surface: chat UI (ui/index.html)

Scope: the single-page chat served by FastAPI at `/`. Visitor mode: Experience (the visitor is inside the work: talking to the figure).
Audience: instructors, teammates and demo visitors. Job: ask a question, get an in-style answer, and understand what they are talking to. Constraints: CPU latency of 4–15 s, one question per request, a mandatory imitation disclaimer, and an original stylized bust (no likeness).

## Direction contract

THESIS: The page is a live long-form podcast set: the visitor sits across the desk from the figure, and every answer is a recorded segment. It refuses the category default of a dark avatar canvas beside a column of chat bubbles.

OWN-WORLD: Warm espresso-black studio (#17130f ground, #2a211b foam), tungsten key light amber (#e0a24a), ON AIR tally red (#d23a2c) used only for live state, paper cream (#efe6d8) for transcript text. Acoustic-foam wedge texture in CSS, walnut desk edge, VU-meter glass, and a red tally lamp. Type: condensed broadcast grotesk display (Barlow Condensed) with a quiet reading face (Literata) for the transcript, and tabular mono numerals for timecodes.

STORY: The visitor sees the figure live on set and understands it is an unofficial imitation, a fine-tuned 1.2B model on CPU. They type a question at the desk mic and watch the ON AIR tally light, the figure think and then talk. The answer lands as a timestamped transcript segment showing its real latency.

FIRST VIEWPORT: The left 58% is the set, a full-height Three.js stage with the bust behind a boom mic, a foam wall behind it, and the tally lamp top-left. A show slate overlays the bottom-left: "Talk Like Elon" in condensed display at about 88px, with an episode line and the disclaimer. The right 42% is the transcript rail: a header with model, Q4_K_M and a status lamp, a list of segments, and the question desk pinned at the bottom with a mic button. On mobile, the stage is 42vh on top and the rail below.

FORM: Podcast Studio, Live (my top grounded candidate, chosen as IMPECCABLE'S PICK over assigned index 6). seed:eaf9f61bdb0e50f6. Signature interaction: on send, the tally goes red ON AIR, the VU meter and the figure's breathing and head tilt animate during inference, and the jaw and glow pulse as the answer types in. Motion grammar: slow tungsten drift, with one orchestrated on-air sequence per question.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
