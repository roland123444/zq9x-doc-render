#!/usr/bin/env python3
"""Build burned-in caption ASS for the Will Smith short (vertical 9:16).
Template adapted from the Ripper short's make_captions.py: Noto Sans Bold
100, white, 5px black outline, MarginV 460 (slot 1), chunks <=3 words,
split whenever the rendered width at 100px would exceed 940px, never wraps
to two lines. Film time == voice time (no offset).

Caption vertical slots (assigned by audit_shorts_lincoln.py, which projects
every tag/photo/paper to its screen box at each caption time and picks a
collision-free slot per event). Slots 1-6 are the standard margins (S1 460,
S2 700, S3 950, S4 1200, S5 1450, S6 1700; band top y = 1920 - MarginV - 110);
slots 7+ are dense grid slots from the audit (band-top y0 = 100..1400 step 50,
sorted by |y0-1350|). The audit writes caption_slots.json (MarginV list in
slot order) alongside slots.json (per-event assignment); this script builds
one Cap style per entry so the two files always agree. First pass (no
caption_slots.json): the 6 standard slots only, every event Cap1.

Reads voice/words.json — copy voice.wav + voice/words.json from
~/workspace/long-form-videos/doc-shorts/will-smith-s1/voice/ into voice/ here
when the brief lands. Writes will-smith-short-captions.ass + chunks.json
(event list for the audit). If slots.json exists, applies the assigned style
per event; otherwise every event uses Cap1 (first pass).
"""
import json, os

from PIL import ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{BASE}/will-smith-short-captions.ass"
CHUNKS_OUT = f"{BASE}/chunks.json"
SLOTS_IN = f"{BASE}/slots.json"
CAPTION_SLOTS_IN = f"{BASE}/caption_slots.json"
FONT = ImageFont.truetype(
    "/home/hatch/workspace/long-form-videos/alexandria/gh-repo/fonts/NotoSans-Bold.ttf", 100)
MAX_W = 940
# Standard slots 1-6; replaced by caption_slots.json when the audit has
# written it (dense grid slots 7+ included, same slot order as the audit).
SLOT_MARGINV = [460, 700, 950, 1200, 1450, 1700]
try:
    SLOT_MARGINV = [int(mv) for mv in json.load(open(CAPTION_SLOTS_IN))]
    print(f"caption_slots.json: {len(SLOT_MARGINV)} slot definitions")
except FileNotFoundError:
    print("no caption_slots.json — 6 standard slots only (first pass)")

words = []
for w in json.load(open(f"{BASE}/voice/words.json")):
    words.append({"word": w["word"], "start": w["start"], "end": w["end"]})
words.sort(key=lambda w: w["start"])
print(f"{len(words)} words total")


def fmt(t):
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def text_of(chunk):
    return " ".join(w["word"] for w in chunk)


chunks = []
cur = []
for w in words:
    if cur:
        prev = cur[-1]
        gap = w["start"] - prev["end"]
        ends_sentence = prev["word"][-1] in ".!?"
        too_wide = FONT.getlength(text_of(cur) + " " + w["word"]) > MAX_W
        # Lone-short-word escape: a single word under 0.15s ("The" 0.06s)
        # would otherwise flash as its own caption because the next word
        # is too wide to join at the 940px cap. Let it join once (up to
        # 1050px — libass renders ~0.72x, so it still cannot wrap).
        if len(cur) == 1 and cur[-1]["end"] - cur[-1]["start"] < 0.15 and FONT.getlength(text_of(cur) + " " + w["word"]) <= 1050:
            too_wide = False
        if ends_sentence or gap > 0.4 or len(cur) >= 3 or too_wide:
            chunks.append(cur)
            cur = []
    cur.append(w)
if cur:
    chunks.append(cur)

slots = None
try:
    slots = json.load(open(SLOTS_IN))
    print(f"slots.json: {len(slots)} assignments")
    assert len(slots) == len(chunks), f"slots {len(slots)} != chunks {len(chunks)}"
except FileNotFoundError:
    print("no slots.json — all events Cap1 (first pass)")
    slots = [1] * len(chunks)

styles = []
for i, mv in enumerate(SLOT_MARGINV, 1):
    styles.append(
        f"Style: Cap{i},Noto Sans,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,2,100,100,{mv},1"
    )

header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
""" + "\n".join(styles) + """

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

lines = [header]
chunk_records = []
for i, c in enumerate(chunks):
    text = text_of(c)
    slot = slots[i]
    lines.append(
        f"Dialogue: 0,{fmt(c[0]['start'])},{fmt(c[-1]['end'])},Cap{slot},,0,0,0,,{text}"
    )
    chunk_records.append({
        "i": i, "start": round(c[0]["start"], 3), "end": round(c[-1]["end"], 3),
        "text": text, "width": round(FONT.getlength(text), 1), "slot": slot,
    })

open(OUT, "w").write("\n".join(lines) + "\n")
json.dump(chunk_records, open(CHUNKS_OUT, "w"), indent=1)
print(f"{len(words)} words -> {len(chunks)} caption events")
print("first:", chunks[0][0]["start"], "->", text_of(chunks[0]))
print("last:", chunks[-1][-1]["end"], "->", text_of(chunks[-1]))
widths = [FONT.getlength(text_of(c)) for c in chunks]
print("max rendered width:", round(max(widths)), "px (limit 940)")
print("events out of 0.1-2.5s range:",
      sum(1 for c in chunks if not 0.1 <= c[-1]["end"] - c[0]["start"] <= 2.5))
print("events with a gap > 0.4s inside (should be 0):",
      sum(1 for c in chunks if any(c[i+1]["start"] - c[i]["end"] > 0.4 for i in range(len(c)-1))))
from collections import Counter
print("slot histogram:", dict(Counter(slots)))
