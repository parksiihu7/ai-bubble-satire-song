#!/usr/bin/env python3
"""Generate work/tsk-rb1r2q5s/demo.mid — an original 4-track grunge arrangement
(drums, bass, guitar chords, lead vocal melody) with section markers.

No external MIDI library: the Standard MIDI File bytes are written directly.
"""
import os

TPQ = 480
BEAT = TPQ
BAR = 4 * BEAT
BPM = 148

# ---------------------------------------------------------------- structure
# (section name, bars, style)
SECTIONS = [
    ("Intro",    8, "intro"),
    ("Verse 1", 16, "verse"),
    ("Chorus",   8, "chorus"),
    ("Verse 2", 16, "verse"),
    ("Chorus",   8, "chorus"),
    ("Bridge",   8, "bridge"),
    ("Chorus",   8, "chorus"),
    ("Outro",    8, "outro"),
]

# ---------------------------------------------------------------- harmony
# (bass midi note, [guitar chord tones])
CHORDS = {
    "Dm": (38, [50, 53, 57]),
    "Bb": (34, [46, 50, 53]),
    "F":  (41, [53, 57, 60]),
    "C":  (36, [48, 52, 55]),
    "Gm": (43, [55, 58, 62]),
    "A":  (45, [57, 61, 64]),
}
PROG = {
    "intro":  ["Dm", "Dm", "Bb", "C"],
    "verse":  ["Dm", "Bb", "F", "C"],
    "chorus": ["Bb", "C", "Dm", "Dm"],
    "bridge": ["Gm", "A", "Dm", "Bb"],
    "outro":  ["Dm", "Dm", "Bb", "C"],
}

# ---------------------------------------------------------------- melody
# (beat offset in bar, duration in beats, midi pitch)
VERSE_PHRASE = [
    [(0, .5, 69), (.5, .5, 72), (1, 1, 74), (2, .5, 72), (2.5, .5, 69), (3, 1, 67)],
    [(0, .5, 72), (.5, .5, 74), (1, 1.5, 77), (2.5, .5, 74), (3, 1, 72)],
    [(0, 1, 72), (1, .5, 74), (1.5, .5, 72), (2, 1, 69), (3, .5, 67), (3.5, .5, 65)],
    [(0, 1, 69), (1, .5, 67), (1.5, .5, 65), (2, 2, 62)],
]
CHORUS_PHRASE = [
    [(0, .5, 77), (.5, .5, 77), (1, 1, 79), (2, .5, 77), (2.5, .5, 74), (3, 1, 72)],
    [(0, .5, 77), (.5, .5, 77), (1, 1, 81), (2, 1, 79), (3, 1, 77)],
    [(0, .5, 74), (.5, .5, 74), (1, 1, 77), (2, .5, 74), (2.5, .5, 72), (3, 1, 69)],
    [(0, 1, 74), (1, 1, 72), (2, 2, 69)],
]
BRIDGE_PHRASE = [
    [(0, 1, 74), (1, 1, 72), (2, 2, 69)],
    [(0, 1, 74), (1, 1, 77), (2, 2, 74)],
    [(0, 1, 72), (1, 1, 74), (2, 2, 77)],
    [(0, 2, 74), (2, 2, 72)],
]
INTRO_PHRASE = [
    [(0, 2, 69), (2, 2, 74)],
    [(0, 2, 72), (2, 2, 69)],
    [(0, 2, 74), (2, 2, 77)],
    [(0, 4, 74)],
]
OUTRO_PHRASE = [
    [(0, 2, 69), (2, 2, 67)],
    [(0, 2, 69), (2, 2, 74)],
    [(0, 2, 72), (2, 2, 74)],
    [(0, 4, 74)],
]
PHRASES = {"verse": VERSE_PHRASE, "chorus": CHORUS_PHRASE,
           "bridge": BRIDGE_PHRASE, "intro": INTRO_PHRASE, "outro": OUTRO_PHRASE}

# ---------------------------------------------------------------- helpers
def vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(out)


def track(events, name=None):
    """events: list of (abs_tick, sort_order, bytes). Returns an MTrk chunk."""
    if name:
        nb = name.encode()
        events = list(events) + [(0, 0, b"\xff\x03" + vlq(len(nb)) + nb)]
    events = sorted(events, key=lambda e: (e[0], e[1]))
    body = bytearray()
    last = 0
    for tick, _, data in events:
        body += vlq(tick - last) + data
        last = tick
    body += b"\x00\xff\x2f\x00"
    return b"MTrk" + len(body).to_bytes(4, "big") + bytes(body)


def on(ch, note, vel):
    return bytes([0x90 | ch, note, vel])


def off(ch, note):
    return bytes([0x80 | ch, note, 0])


def note_ev(ev, ch, tick, dur, note, vel):
    ev.append((tick, 2, on(ch, note, vel)))
    ev.append((tick + dur, 1, off(ch, note)))


# ---------------------------------------------------------------- build
marker_ev, drum_ev, bass_ev, gtr_ev, lead_ev = [], [], [], [], []

# tempo + time signature
marker_ev.append((0, 0, b"\xff\x51\x03" + int(60_000_000 / BPM).to_bytes(3, "big")))
marker_ev.append((0, 0, b"\xff\x58\x04\x04\x02\x18\x08"))
marker_ev.append((0, 0, b"\xff\x03\x0a" + b"SERIES Z  "))

bar = 0
section_bars = {}
for name, nbars, style in SECTIONS:
    section_bars[name] = bar
    text = name.encode()
    marker_ev.append((bar * BAR, 0, b"\xff\x06" + vlq(len(text)) + text))
    prog = PROG[style]
    for b in range(nbars):
        t0 = (bar + b) * BAR
        chord = prog[b % 4]
        bass_note, tones = CHORDS[chord]

        # ---- drums
        if style == "intro":
            for i in range(8):
                note_ev(drum_ev, 9, t0 + i * BEAT // 2, BEAT // 2 - 20, 42, 60)
            if b == 0:
                note_ev(drum_ev, 9, t0, BEAT, 49, 100)
            note_ev(drum_ev, 9, t0, BEAT // 2, 36, 100)
        elif style == "bridge":
            note_ev(drum_ev, 9, t0, BEAT, 36, 110)
            note_ev(drum_ev, 9, t0 + 2 * BEAT, BEAT, 38, 105)
            for i in range(4):
                note_ev(drum_ev, 9, t0 + i * BEAT, BEAT - 20, 42, 55)
            note_ev(drum_ev, 9, t0 + 3 * BEAT + BEAT // 2, BEAT // 2, 38, 90)
        elif style == "outro":
            note_ev(drum_ev, 9, t0, BEAT // 2, 36, 110)
            note_ev(drum_ev, 9, t0 + 2 * BEAT, BEAT, 38, 100)
            if b == 0:
                note_ev(drum_ev, 9, t0, BEAT, 49, 105)
            for i in range(4):
                note_ev(drum_ev, 9, t0 + i * BEAT, BEAT - 40, 42, 50)
        else:  # verse / chorus
            hat_vel = 70 if style == "verse" else 85
            for i in range(8):
                note_ev(drum_ev, 9, t0 + i * BEAT // 2, BEAT // 2 - 20, 42, hat_vel)
            note_ev(drum_ev, 9, t0, BEAT - 40, 36, 112)
            note_ev(drum_ev, 9, t0 + 2 * BEAT, BEAT - 40, 36, 110)
            if style == "chorus":
                note_ev(drum_ev, 9, t0 + 3 * BEAT + BEAT // 2, BEAT // 2, 36, 105)
            note_ev(drum_ev, 9, t0 + BEAT, BEAT - 40, 38, 112)
            note_ev(drum_ev, 9, t0 + 3 * BEAT, BEAT - 40, 38, 112)
            if b == 0:
                note_ev(drum_ev, 9, t0, BEAT, 49, 100)

        # ---- bass: eighth-note root pump
        bvel = 70 if style in ("intro", "bridge") else 100
        if style == "outro" and b >= 4:
            note_ev(bass_ev, 0, t0, BAR - 40, bass_note, 85)
        else:
            for i in range(8):
                nn = bass_note if i % 4 != 3 else bass_note + 12
                note_ev(bass_ev, 0, t0 + i * BEAT // 2, BEAT // 2 - 25, nn, bvel)

        # ---- guitar: power-chord style stabs
        gvel = 58 if style in ("intro", "bridge") else 96
        if style == "outro" and b >= 4:
            for tone in tones:
                note_ev(gtr_ev, 2, t0, BAR - 60, tone, gvel)
        else:
            hits = [0, 1.5, 2, 3] if style != "bridge" else [0, 2]
            for h in hits:
                dur = BEAT - 30
                for tone in tones:
                    note_ev(gtr_ev, 2, t0 + int(h * BEAT), dur, tone, gvel)

        # ---- lead vocal melody
        phrase = PHRASES[style]
        for (boff, dur, pitch) in phrase[b % 4]:
            lvel = 78 if style in ("bridge", "intro", "outro") else 100
            if style == "outro" and b >= 4:
                lvel = 70
            note_ev(lead_ev, 3, t0 + int(boff * BEAT), int(dur * BEAT) - 15, pitch, lvel)

    bar += nbars

# final chord ring-out happens inside the Outro bars

header = (b"MThd" + (6).to_bytes(4, "big") +
          (1).to_bytes(2, "big") + (5).to_bytes(2, "big") + TPQ.to_bytes(2, "big"))
tracks = [
    ("STAGE NAME", track(marker_ev, "conductor")),
    ("drums", track(drum_ev, "drums")),
    ("bass", track(bass_ev, "bass")),
    ("guitar", track(gtr_ev, "guitar")),
    ("lead vocal", track(lead_ev, "lead vocal")),
]
data = header + b"".join(t for _, t in tracks)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo.mid")
with open(out, "wb") as f:
    f.write(data)

total_bars = sum(s[1] for s in SECTIONS)
seconds = total_bars * BAR / TPQ * 60 / BPM
print(f"wrote {out} ({len(data)} bytes)")
print(f"bars={total_bars} bpm={BPM} approx_seconds={seconds:.1f}")
print("sections:", ", ".join(f"{n}@{b}" for n, b in section_bars.items()))
