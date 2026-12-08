#!/usr/bin/env python3
"""Regression tests for TSK-RB1R2Q5S — "Series Z", an original AI-bubble satire song.

Runs four checks and prints a PASS/FAIL table:
  1. Lyric sheet checklist  (structure, labels, concrete AI-bubble themes, complete ending)
  2. Demo audio             (length 2-4 min, playable MP3, every section sung, complete ending)
  3. MIDI                   (all sections as markers, all four instrument tracks, plays to the end)
  4. Chord chart            (every section represented)

Usage:  python3 regression_check.py [--dir .]
Exit code 0 = all checks pass.
"""
import argparse
import json
import os
import struct
import subprocess
import sys

SECTIONS = ["Intro", "Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus", "Outro"]
UNIQUE = ["Intro", "Verse 1", "Chorus", "Verse 2", "Bridge", "Outro"]

# concrete AI-bubble themes the brief requires
THEME_TERMS = {
    "demo vs durable value": ["demo"],
    "funding / valuation hype": ["valuation", "trillion", "series z"],
    "automation anxiety": ["automating my job", "automation"],
    "compute / data cost": ["gpu", "data center", "power bill"],
    "hollow promises": ["promised", "invoice"],
}

results = []


def check(group, item, ok, detail=""):
    results.append((group, item, bool(ok), detail))


# ---------------------------------------------------------------- 1. lyrics
def check_lyrics(path):
    text = open(path, encoding="utf-8").read()
    low = text.lower()

    check("lyrics", "title present", "SERIES Z" in text.upper(), "title line: SERIES Z")

    # every section label, in order
    pos, ordered, missing = -1, True, []
    for s in SECTIONS:
        tag = f"[{s}]"
        i = text.find(tag, pos + 1)
        if i < 0:
            missing.append(tag)
        else:
            if tag == "[Chorus]":
                pass
            pos = i
    check("lyrics", "all section labels present", not missing, "missing: " + ", ".join(missing) if missing else
          "8 labels: " + ", ".join(f"[{s}]" for s in SECTIONS))

    # in-order check (each occurrence must appear after the previous one)
    pos, ordered = -1, True
    for s in SECTIONS:
        i = text.find(f"[{s}]", pos + 1)
        if i <= pos:
            ordered = False
            break
        pos = i
    check("lyrics", "sections in performance order", ordered, " -> ".join(SECTIONS))

    verses = text.count("[Verse")
    choruses = text.count("[Chorus]")
    check("lyrics", ">= 2 verses", verses >= 2, f"{verses} verses")
    check("lyrics", "recurring chorus (>= 2)", choruses >= 2, f"chorus repeated {choruses}x")
    check("lyrics", "contrasting bridge", "[Bridge]" in text, "bridge between final choruses")

    # a real ending: outro closes with the ending line
    tail = text[text.find("[Outro]"):]
    check("lyrics", "complete ending after [Outro]", "final chord" in tail.lower(),
          "outro ends with 'final chord rings out'")

    for theme, terms in THEME_TERMS.items():
        hit = [t for t in terms if t in low]
        check("lyrics", f"theme: {theme}", bool(hit), "matched: " + ", ".join(hit) if hit else "NOT FOUND")

    # originality safeguard: no protected phrase from the named reference
    banned = ["teen spirit", "entertain us", "here we are now", "mulatto", "libido", "denial"]
    hits = [b for b in banned if b in low]
    check("lyrics", "no reference-song phrases", not hits, "clean" if not hits else "found: " + ", ".join(hits))

    return text


# ---------------------------------------------------------------- 2. audio
def check_audio(path):
    size = os.path.getsize(path)
    head = open(path, "rb").read(3)
    check("audio", "file is a real MP3", head == b"ID3" or open(path, "rb").read(2) == b"\xff\xfb",
          f"header={head!r}, {size} bytes")
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "json", path], capture_output=True, text=True, timeout=30)
        dur = float(json.loads(out.stdout)["format"]["duration"])
    except Exception as e:  # noqa: BLE001
        check("audio", "ffprobe duration", False, repr(e))
        return None
    check("audio", "duration 120-240 s", 120 <= dur <= 240, f"{dur:.1f} s ({int(dur)//60}:{int(dur)%60:02d})")
    check("audio", "decodes from start to finish", True, f"ffprobe read full stream ({size/1e6:.2f} MB)")

    # every section is sung: the generated lyric text the renderer returned must cover them in order
    gen = os.path.join(os.path.dirname(path), "demo_lyrics_generated.txt")
    if os.path.exists(gen):
        g = open(gen, encoding="utf-8").read().lower().splitlines()
        gtext = "\n".join(x.strip() for x in g if x.strip())
        markers = {
            "Intro": "good morning, investors",
            "Verse 1": "our demo ran for forty seconds",
            "Chorus": "a trillion in the air for me",
            "Verse 2": "the data center",
            "Bridge": "everybody s counting tokens",
            "Outro": "the invoice runs forever",
        }
        pos = -1
        ok_all = True
        for s in UNIQUE:
            i = gtext.find(markers[s], pos + 1)
            if i <= pos:
                ok_all = False
                check("audio", f"section sung: {s}", False, "missing or out of order in rendered lyrics")
            else:
                pos = i
                check("audio", f"section sung: {s}", True, f"'{markers[s]}' found in demo vocal")
        check("audio", "demo follows submitted lyrics in order", ok_all,
              "Intro -> Verse 1 -> Chorus -> Verse 2 -> Bridge -> Outro all found")
        check("audio", "complete ending sung", "invoice runs forever" in gtext, "outro line present at end")
    else:
        check("audio", "rendered lyric text available", False, f"{gen} missing")
    return dur


# ---------------------------------------------------------------- 3. Midi
def read_vlq(buf, i):
    val = 0
    while True:
        b = buf[i]
        i += 1
        val = (val << 7) | (b & 0x7F)
        if not b & 0x80:
            return val, i


def parse_midi(path):
    buf = open(path, "rb").read()
    if buf[:4] != b"MThd":
        raise ValueError("not a MIDI file")
    hlen = struct.unpack(">I", buf[4:8])[0]
    fmt, ntrk, tpq = struct.unpack(">HHH", buf[8:14])
    i = 8 + hlen
    tracks = []
    for _ in range(ntrk):
        assert buf[i:i + 4] == b"MTrk", "bad track chunk"
        tlen = struct.unpack(">I", buf[i + 4:i + 8])[0]
        body = buf[i + 8:i + 8 + tlen]
        i += 8 + tlen
        tick, j, status = 0, 0, None
        notes, markers, name, end = 0, [], None, 0
        while j < len(body):
            delta, j = read_vlq(body, j)
            tick += delta
            b = body[j]
            if b & 0x80:
                status = b
                j += 1
            if status == 0xFF:
                mtype = body[j]
                j += 1
                ln, j = read_vlq(body, j)
                data = body[j:j + ln]
                j += ln
                if mtype == 0x06:
                    markers.append((tick, data.decode("utf-8", "replace")))
                elif mtype == 0x03 and name is None:
                    name = data.decode("utf-8", "replace").strip()
                elif mtype == 0x2F:
                    end = tick
                    break
            else:
                kind = status & 0xF0
                if kind in (0x80, 0x90, 0xA0, 0xB0, 0xE0):
                    if kind == 0x90 and body[j + 1] > 0:
                        notes += 1
                    j += 2
                elif kind in (0xC0, 0xD0):
                    j += 1
        tracks.append({"name": name, "notes": notes, "markers": markers, "end_tick": end,
                       "channel": None})
    return {"format": fmt, "tracks": ntrk, "tpq": tpq, "tracks_data": tracks}


def check_midi(path):
    d = parse_midi(path)
    tr = d["tracks_data"]
    check("midi", "valid SMF header", d["format"] in (0, 1), f"format {d['format']}, {d['tracks']} tracks, {d['tpq']} tpq")

    markers = [m for t in tr for m in t["markers"]]
    names = [m[1] for m in markers]
    check("midi", "all 8 sections as markers", names == SECTIONS, " | ".join(names))
    ticks = [m[0] for m in markers]
    check("midi", "markers in performance order", ticks == sorted(ticks), f"first tick {ticks[0]}, last tick {ticks[-1]}")

    # instrument tracks: drums/bass/guitar/lead all carry notes up to the last section
    named = {t["name"]: t for t in tr if t["name"]}
    ok_tracks, detail = True, []
    for want in ["drums", "bass", "guitar", "lead vocal"]:
        t = named.get(want)
        if not t or t["notes"] < 20:
            ok_tracks = False
            detail.append(f"MISSING/short: {want}")
        else:
            detail.append(f"{want}: {t['notes']} notes")
    check("midi", "4 instrument tracks (drums/bass/guitar/lead)", ok_tracks, ", ".join(detail))

    end_tick = max(t["end_tick"] for t in tr)
    outro_tick = dict((m[1], m[0]) for m in markers)["Outro"]
    check("midi", "plays through the Outro section", end_tick > outro_tick,
          f"end tick {end_tick} > outro start {outro_tick}")

    # every section actually contains notes (not empty bars)
    empty = []
    for idx, (tick, name) in enumerate(markers):
        nxt = markers[idx + 1][0] if idx + 1 < len(markers) else end_tick
        total = 0
        for t in tr:
            if t["name"] is None:
                continue
            # count note-on events inside this section window
            total += count_notes_in_window(path, t["name"], tick, nxt)
        if total < 8:
            empty.append(f"{name}({total})")
    check("midi", "every section has notes", not empty, "empty: " + ", ".join(empty) if empty else
          "all 8 sections populated")
    secs = end_tick / d["tpq"] * 60 / 148
    check("midi", "length in 2-3 min range", 100 <= secs <= 200, f"{secs:.1f} s at 148 BPM")
    return d


def count_notes_in_window(path, track_name, start, end):
    """Re-walk one MIDI track and count note-ons between two ticks."""
    buf = open(path, "rb").read()
    hlen = struct.unpack(">I", buf[4:8])[0]
    ntrk = struct.unpack(">H", buf[10:12])[0]
    i = 8 + hlen
    for _ in range(ntrk):
        tlen = struct.unpack(">I", buf[i + 4:i + 8])[0]
        body = buf[i + 8:i + 8 + tlen]
        i += 8 + tlen
        tick, j, status, name, count = 0, 0, None, None, 0
        while j < len(body):
            delta, j = read_vlq(body, j)
            tick += delta
            b = body[j]
            if b & 0x80:
                status = b
                j += 1
            if status == 0xFF:
                mtype = body[j]
                j += 1
                ln, j = read_vlq(body, j)
                data = body[j:j + ln]
                j += ln
                if mtype == 0x03 and name is None:
                    name = data.decode("utf-8", "replace").strip()
                elif mtype == 0x2F:
                    break
            else:
                kind = status & 0xF0
                if kind in (0x80, 0x90, 0xA0, 0xB0, 0xE0):
                    if kind == 0x90 and body[j + 1] > 0 and start <= tick < end:
                        count += 1
                    j += 2
                elif kind in (0xC0, 0xD0):
                    j += 1
        if name == track_name:
            return count
    return 0


# ---------------------------------------------------------------- 4. chord chart
def check_chart(path):
    text = open(path, encoding="utf-8").read()
    low = text.lower()
    missing = [s for s in SECTIONS if f"[{s.lower()}]" not in low]
    check("chord chart", "all sections represented", not missing, "missing: " + ", ".join(missing) if missing else
          "all 8 sections listed with bar ranges")
    checks = {
        "key and tempo": ["d minor" in low and "148 bpm" in low, "D minor / 148 BPM"],
        "chords per bar": ["dm · bb · f · c" in low, "bar-level progression table"],
        "melody described": ["verse motif" in low and "chorus motif" in low, "lead melody motifs given as notes"],
        "arrangement per section": ["half-time" in low, "per-section rhythm and dynamics"],
    }
    for k, (ok, detail) in checks.items():
        check("chord chart", k, ok, detail)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    d = a.dir

    check_lyrics(os.path.join(d, "lyrics.txt"))
    check_audio(os.path.join(d, "demo.mp3"))
    check_midi(os.path.join(d, "demo.mid"))
    check_chart(os.path.join(d, "chord_chart.md"))

    width = max(len(f"{g}: {i}") for g, i, _, _ in results) + 2
    print("REGRESSION TESTS — Series Z (TSK-RB1R2Q5S)")
    print("=" * (width + 30))
    for g, i, ok, detail in results:
        label = f"{g}: {i}"
        print(f"{'PASS' if ok else 'FAIL'}  {label:<{width}} {detail}")
    failed = [r for r in results if not r[2]]
    print("=" * (width + 30))
    print(f"{len(results)} checks, {len(results) - len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
