---
name: Talk Like Elon
description: A live long-form podcast set where a fine-tuned 1.2B model answers in recorded, timestamped segments.
colors:
  ground: "#17130f"
  panel: "#1d1813"
  foam: "#221b16"
  cue-stock: "#241d17"
  desk-well: "#1a140f"
  walnut: "#3a2a1e"
  line: "#3b3029"
  line-soft: "#2c241e"
  line-strong: "#4a3a2f"
  desk-line: "#5a4434"
  tungsten-amber: "#e0a24a"
  tungsten-amber-hover: "#ecb562"
  amber-soft: "#b98439"
  amber-ink: "#1b130b"
  on-air-red: "#d23a2c"
  tally-glow: "#ff5a43"
  signal-green: "#7bb661"
  paper: "#efe6d8"
  paper-2: "#cdbfab"
  paper-3: "#a79680"
  paper-4: "#b6a68f"
typography:
  display:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "clamp(56px, 7.2vw, 96px)"
    fontWeight: 800
    lineHeight: 0.86
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "30px"
    fontWeight: 700
    lineHeight: 1.05
  body:
    fontFamily: "Literata, Georgia, serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
  answer:
    fontFamily: "Literata, Georgia, serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.62
  label:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "14px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.14em"
  timecode:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "12px"
    fontWeight: 500
    letterSpacing: "0em"
    fontFeature: "\"tnum\" 1"
rounded:
  xs: "2px"
  sm: "4px"
  md: "6px"
  lg: "8px"
  well: "10px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "32px"
  s7: "48px"
  s8: "72px"
components:
  button-send:
    backgroundColor: "{colors.tungsten-amber}"
    textColor: "{colors.amber-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "0 24px 0 16px"
    height: "48px"
  button-send-hover:
    backgroundColor: "{colors.tungsten-amber-hover}"
  button-chip:
    backgroundColor: "transparent"
    textColor: "{colors.paper-2}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "2px 10px"
  cue-card:
    backgroundColor: "{colors.cue-stock}"
    textColor: "{colors.paper}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "12px 16px"
  mic-line:
    backgroundColor: "{colors.desk-well}"
    textColor: "{colors.paper}"
    rounded: "{rounded.well}"
    padding: "8px"
  tally:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.paper-2}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "8px 16px 8px 12px"
  tally-on-air:
    backgroundColor: "{colors.on-air-red}"
    textColor: "{colors.paper}"
  slate-card:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.paper-2}"
    rounded: "{rounded.lg}"
    padding: "16px"
  input-number:
    backgroundColor: "{colors.desk-well}"
    textColor: "{colors.paper}"
    rounded: "5px"
    padding: "6px 8px"
---

# Design System: Talk Like Elon

## Overview

**Creative North Star: "Podcast Studio, Live"**

The page is a working broadcast set, not an app shell. The visitor sits across a walnut desk from a stylized founder bust, in a warm espresso-black room lined with acoustic foam and lit by one tungsten key. Every answer is a recorded segment: speaker tag, timecode, the words, and the real CPU latency underneath. The set carries the mood; the transcript rail carries the reading.

Density is low on the set and editorial in the rail. Color is almost entirely warm darks and paper cream; tungsten amber is the working accent, and ON AIR red appears only while the model is live. Studio hardware is rendered literally where it earns its place: a tally lamp with a lit label, a segmented VU meter, a walnut desk with grain, a recessed mic well. Motion is a slow tungsten drift at rest with one orchestrated on-air sequence per question.

The figure is an original stylized bust, deliberately faceted and low-poly, and never a likeness of a real person. The required imitation disclaimer is part of the show slate, not a footnote.

**Key Characteristics:**
- Two-zone studio: a full-height 3D set (58%) beside a transcript rail (42%); stacked on mobile.
- Warm darks only; no cool grey surfaces anywhere in the UI chrome.
- Condensed broadcast grotesk for everything spoken by the studio, a reading serif for everything spoken by people, mono for anything measured.
- Live state is signalled by hardware (tally, VU, lamp), never by a toast or spinner.
- Soft, ambient shadows; no hard offsets.

## Colors

A tungsten-lit espresso room: warm near-blacks, walnut, paper cream, one amber light and one red lamp.

### Primary
- **Tungsten Amber** (`tungsten-amber`): the key light of the interface. The send button, focus rings, the text caret, the answer speaker tag, the model link, range accents and live numeric readouts. Hover lifts to `tungsten-amber-hover`; `amber-soft` is the hover border on cue cards and chips. Text on amber is `amber-ink`, never white.

### Secondary
- **ON AIR Red** (`on-air-red`): the tally lamp state colour, the fault frame, and the offline feed lamp. `tally-glow` is its lit edge and the peak zone of the VU meter. It is a state, not a decoration.
- **Signal Green** (`signal-green`): healthy-signal only: the connected feed lamp and the low zone of the VU meter.

### Neutral
- **Espresso Ground** (`ground`): page and set background, scene fog colour, theme colour.
- **Rail Panel** (`panel`): the transcript rail surface.
- **Foam Shadow** (`foam`): reserved dark for foam-adjacent surfaces; the 3D wall material itself is a slightly lighter `#2b2119` under the wash light.
- **Cue Stock** (`cue-stock`): the empty-state cue cards.
- **Desk Well** (`desk-well`): the recessed mic line and number input set into the walnut desk.
- **Walnut** (`walnut`): the base of the desk gradient behind the question input.
- **Rule Lines** (`line`, `line-soft`, `line-strong`, `desk-line`): `line` divides rail regions, `line-soft` divides transcript segments, `line-strong` frames overlays on the set (tally, slate card) and the scrollbar thumb, `desk-line` frames inputs on the desk.
- **Paper** (`paper`, `paper-2`, `paper-3`, `paper-4`): cream text in four steps. `paper` for answers and titles, `paper-2` for questions and secondary copy, `paper-3` for timecodes and the question speaker tag, `paper-4` for field hints and the character count.

### Named Rules
**The Tally Rule.** ON AIR red appears only while a request is live (thinking or talking), or to mark a fault or an offline feed. At rest the tally lamp is an unlit dark red (`#4d1a14`), not red.

**The Tungsten Rule.** Amber is the only accent with an action role. A second interactive accent colour is not part of this world.

## Typography

**Display Font:** Barlow Condensed (with Arial Narrow, sans-serif), self-hosted at 500, 700, 800
**Body Font:** Literata (with Georgia, serif), variable 400 to 600, roman and italic
**Label/Mono Font:** JetBrains Mono 500 (with ui-monospace)

**Character:** A condensed broadcast grotesk for the studio's own voice (show title, tally, speaker tags, buttons) against a quiet bookish serif for what people actually say; mono numerals mark anything measured.

### Hierarchy
- **Display** (800, clamp(56px, 7.2vw, 96px), 0.86, uppercase): the show title on the slate only. On mobile clamp(40px, 11vw, 60px), collapsing to 30px on one line once a transcript exists.
- **Headline** (700, 30px, 1.05, uppercase): the empty-state cue title. 24px on mobile.
- **Body** (Literata 400, 17px, 1.6): base reading text, inputs, questions (italic, `paper-2`). 14 to 16px for slate lines, cue text and the disclaimer. Max 40 to 62ch.
- **Answer** (Literata 400, 18px, 1.62, 62ch): the model's answer text, the largest reading size on the page.
- **Label** (Barlow Condensed 500 to 800, 13 to 19px, 0.06em to 0.16em, uppercase): tally, speaker tags (14px/700/0.14em), rail header (15px/500/0.06em), settings summary and field names, chip and send buttons (send is 19px/800/0.1em).
- **Timecode** (JetBrains Mono 500, 12 to 13px, tabular numerals): segment timecodes, latency and word count, the character count, live setting values.

### Named Rules
**The Two Voices Rule.** Condensed uppercase belongs to the studio; serif belongs to people. Questions and answers are never set in the display face, and labels are never set in the serif.

**The Measured Mono Rule.** Every number that was measured or counted (time, latency, words, characters, setting values) is mono with tabular numerals.

## Layout

A two-column studio grid at full viewport height (100dvh): the set takes `58fr`, the rail `minmax(380px, 42fr)`. The rail is itself a three-row grid: header, scrolling transcript, and the desk pinned at the bottom. Overlays on the set anchor to its corners: the tally top-left at 24px, the slate bottom-left at 32px with a 460px max width.

Spacing runs on an 8-step scale (`s1` to `s8`, 4px to 72px); rail gutters are 24px desktop and 16px mobile, segments are separated by 24px with a hairline rule.

At 900px and below the grid stacks: the set is a 36svh band on top, shrinking to 27svh once a transcript exists, with a 500ms row transition. The slate card dissolves into the band (VU and the show line hide), the disclaimer keeps its own small framed plate, and the settings grid becomes one column. The desk pads for the safe-area inset. At 420px and below the send button tightens.

## Elevation & Depth

Depth comes from the lit 3D set and from soft, ambient shadows on overlays; the rail itself is flat and tonal. The set is a Three.js scene with ACES filmic tone mapping (exposure 1.05), PCF soft shadows and fog in the ground colour (6 to 11 units). Lighting is a tungsten rig: a warm hemisphere (`#ffdcb4` over `#120c08`), a warm key spot (`#ffc68a`) from upper left casting shadows, a warm rim (`#ffa36e`), a narrow, neutral-warm back light (`#e6dccd`) aimed at head height so it separates the figure from the foam without touching the desk, a faint cool fill (`#9fb2d0`), a warm wash on the foam (`#ffb070`), and a red tally point light (`#ff3a28`) that is dark at rest and pulses while live.

### Shadow Vocabulary
- **Overlay card** (`box-shadow: 0 10px 30px rgba(0,0,0,0.35)`): the slate card over the set.
- **Live tally** (`box-shadow: 0 6px 18px rgba(0,0,0,0.45)`): the tally plate while ON AIR.
- **Desk lip** (`box-shadow: 0 -10px 30px rgba(0,0,0,0.25)`): the desk casting upward onto the transcript.
- **Send key** (`box-shadow: 0 4px 12px rgba(0,0,0,0.35)`): the one raised button.
- **Lamp halo** (`box-shadow: 0 0 0 3px <lamp colour at 0.2 to 0.25>`): lit lamps (feed, tally) and the mic-well focus ring.
- **Title lift** (`text-shadow: 0 2px 24px rgba(0,0,0,0.55)`): the show title over the scene.

### Named Rules
**The Soft Studio Rule.** Shadows are blurred and ambient, as light in a room falls. No hard offset shadows.

## Shapes

Small, practical radii, like studio hardware: 2px on the VU bar, 4px on chips and fault buttons, 6px on the tally, cue cards and fault frame, 7px on the send button, 8px on the slate card, 10px on the recessed mic well. Lamps are perfect circles. Rules are 1px hairlines. The 3D figure is faceted and flat-shaded (icosahedral forms), and the foam wall is instanced four-sided wedges in an alternating checker, so the set reads as built, not sculpted.

Textures are drawn, not imaged: the desk is a repeating-linear-gradient grain over a walnut gradient; the VU meter is a segmented gradient clipped by a `--level` property; the fault frame is a 135deg red hazard stripe.

## Components

### Buttons
- **Shape:** gently squared hardware keys (7px send, 4px chips).
- **Send (primary):** amber fill, amber-ink text, condensed 800 uppercase label with an inline SVG arrow, 48px tall, soft send-key shadow. Hover lightens to `tungsten-amber-hover`; active presses down 1px; disabled (while live) goes to a dim bronze `#6b5236` with `#e9d9c1` text and a progress cursor.
- **Chip (copy, retry):** transparent with a `line` border and `paper-2` condensed label; hover shifts the border to `amber-soft` and text to `paper`. The fault retry chip uses an ON AIR red border and fills red on hover.

### Cue Cards
- **Style:** full-width example questions on `cue-stock`, `line` border, 6px radius, Literata italic 16px in `paper`.
- **State:** hover warms the stock (`#2c231c`), borders in `amber-soft`, and nudges 3px right. Clicking sends the question.

### Inputs / Fields
- **Mic line:** a recessed `desk-well` holding the textarea and send button, `desk-line` border, 10px radius. Focus-within turns the border amber with a 3px amber halo at 0.18. The textarea caret is amber; the placeholder is italic `#9a8a75`.
- **Settings:** a `details` disclosure with a CSS-drawn chevron; range inputs use amber accent colour; the seed number input is a small `desk-well` field in mono.

### Navigation
- **Rail header:** a single strip with a feed lamp and status text on the left (condensed 500 uppercase, `paper-2`) and the model link on the right in amber with an underline at 0.4 opacity that solidifies on hover.

### Tally Lamp (signature)
A framed plate top-left of the set with a 12px lamp and a condensed uppercase label. Standby: translucent ground plate, unlit dark-red lamp, `paper-2` label. Thinking and talking: the whole plate turns ON AIR red with a `tally-glow` border, the lamp lights near-white with a halo, and during thinking the lamp blinks in two steps. The matching 3D tally point light pulses in the scene.

### Transcript Segment (signature)
A question block and an answer block, each opened by a meta line: a condensed uppercase speaker tag (`paper-3` for the visitor, amber for the answer) and a mono timecode. Questions are italic `paper-2`; answers are 18px `paper`. Segments enter with a 520ms rise. While waiting, three amber working dots and a live seconds timer show; while typing, an amber blinking caret trails the text. The foot records real latency ("s on CPU"), word count and a copy chip.

### Show Slate and VU Meter
The bottom-left slate pairs the display title with a translucent card holding the show line, a 200px segmented VU meter (green, amber at 62%, red at 84%) driven by the scene, and the bolded imitation disclaimer above a hairline.

## Do's and Don'ts

### Do:
- **Do** reserve ON AIR red for live, fault and offline states; leave the tally lamp unlit (`#4d1a14`) at rest.
- **Do** set every measured number in JetBrains Mono with tabular numerals, and show real latency on each answer.
- **Do** keep the imitation disclaimer visible on the set at every breakpoint, with "Unofficial imitation." in bold `paper`.
- **Do** express live state through studio hardware: tally, VU level, figure motion, caret.
- **Do** keep shadows soft and ambient, and keep the 3D set faceted and flat-shaded.
- **Do** collapse all animation to near-instant under `prefers-reduced-motion`.

### Don't:
- **Don't** model the figure on a real person's likeness; it stays an original stylized bust.
- **Don't** set questions or answers in the condensed display face, or labels in the serif.
- **Don't** introduce cool grey surfaces or a second accent colour into the UI chrome; the cool blues live only in the 3D back and fill lights.
- **Don't** use hard offset shadows.
- **Don't** fall back to chat bubbles; exchanges are transcript segments with speaker tags and timecodes.
