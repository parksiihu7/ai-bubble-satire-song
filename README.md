# SERIES Z — an original AI-bubble satire song

A complete original song (English lyrics, alternative-rock/grunge energy) about the current AI
bubble: the demo that lasts forty seconds, the valuation that doesn't, the GPUs and power bills
behind it, and the promises that get invoiced forever.

Everything here was written and generated for this piece. No lyric, melody, chord progression,
arrangement, title or hook is taken from any existing song — including the reference that
inspired the general genre ("Smells Like Teen Spirit"), which is not quoted or imitated.

## Files

| File | What it is |
|------|------------|
| `lyrics.txt` | Final lyric sheet with every section labeled: `[Intro]` `[Verse 1]` `[Chorus]` `[Verse 2]` `[Chorus]` `[Bridge]` `[Chorus]` `[Outro]` and a complete ending |
| `chord_chart.md` | Chord chart / lead sheet outline: key (D minor), 148 BPM, bar-by-bar progression per section, melody motifs, arrangement notes |
| `demo.mp3` | Playable 2:58 alternative-rock demo that sings the submitted lyrics in full |
| `demo.mid` | Multi-track MIDI (drums, bass, guitar chords, lead vocal melody) with section markers, 80 bars ≈ 2:10 at 148 BPM |
| `regression_check.py` | Automated regression tests for the lyric sheet, the demo audio, the MIDI and the chord chart — 36 checks |
| `demo_lyrics_generated.txt` | The lyric text the audio renderer returned (evidence the demo follows the sheet) |
| `gen_midi.py` | The Python script that writes `demo.mid` from the chart |

## The song

**Title:** Series Z · **Key:** D minor · **Tempo:** 148 BPM · **Form:** 80 bars

```
[Intro] 8 · [Verse 1] 16 · [Chorus] 8 · [Verse 2] 16 · [Chorus] 8 · [Bridge] 8 · [Chorus] 8 · [Outro] 8
```

Verse progression `Dm – Bb – F – C`, chorus `Bb – C – Dm`, bridge `Gm – A – Dm – Bb`,
outro resolving onto a held Dm. The hook is the title ("Series Z") landing on the first two
beats of the chorus.

**Hook:**
> Series Z, Series Z / A trillion in the air for me / Burn the grid and lease the sky /
> Sell the demo, watch it fly

## Regression tests

```
$ python3 regression_check.py
REGRESSION TESTS — Series Z (TSK-RB1R2Q5S)
36 checks, 36 passed, 0 failed
```

The tests verify: ≥2 verses, a recurring chorus, a contrasting bridge, all eight sections
labeled and in performance order, a complete ending, concrete AI-bubble themes (demo vs
product, valuation hype, automation anxiety, GPU/data-center/power costs, hollow promises),
demo length 2–4 minutes with every section sung, MIDI section markers and all four instrument
tracks playing through the outro, and chord-chart coverage of every section.

## License / originality

Written for the TSK-RB1R2Q5S brief. Original work; no copyrighted lyrics, samples, stems or
imitation of a specific recording are included. Satirical and opinionated by design — it makes
no factual claims about any company or market.
