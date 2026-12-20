"""
See a music: the demo track.
Builds a 20-second song instrument by instrument (bass, kick, snare, hi-hat,
melody, voice), so we know exactly what plays when. Saves:

    track.wav              the mixed song
    timeline.json/.js      30 times a second: how loud each instrument is,
                           the melody's pitch, kick hits (for vibration)
                           and sound descriptions (for the words on screen)

Made by Hanna Stiekolnikova.
"""
import json
import os
import wave

import numpy as np

SR, DUR, BPM = 44100, 20.0, 96
BEAT = 60 / BPM
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(5)
stems = {k: np.zeros(N) for k in ["bass", "kick", "snare", "hat", "melody", "voice"]}


def put(stem, start, sig):
    i = int(start * SR); e = min(N, i + len(sig))
    if i < N:
        stems[stem][i:e] += sig[:e - i]


def env(n, a, d):
    """Attack then exponential decay, n samples long."""
    tt = np.arange(n) / SR
    return np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / d)


beats = np.arange(0, DUR, BEAT)
drums_on = lambda s: 5 <= s < 15 or 17 <= s < 19.5           # breakdown 15-17 s
# bass: one note every 2 beats (A, F, C, G)
for k, s in enumerate(np.arange(0, DUR - 0.5, 2 * BEAT)):
    f = [55.0, 43.65, 65.41, 49.0][k % 4]
    n = int(2 * BEAT * SR); tt = np.arange(n) / SR
    tone = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) + 0.15 * np.sin(2 * np.pi * 3 * f * tt)
    put("bass", s, 0.5 * tone * env(n, 0.02, 0.9))
# drums
kicks = []
for k, s in enumerate(beats):
    if not drums_on(s):
        continue
    if k % 2 == 0 or 10 <= s < 15:                            # four on the floor in the busy part
        n = int(0.35 * SR); tt = np.arange(n) / SR
        put("kick", s, np.sin(2 * np.pi * (48 + 90 * np.exp(-tt / 0.03)) * tt) * env(n, 0.002, 0.12))
        kicks.append(round(float(s), 3))
    if k % 2 == 1:
        n = int(0.25 * SR)
        put("snare", s, rng.normal(0, 1, n) * env(n, 0.001, 0.07) * 0.5)
    for half in (0, BEAT / 2):
        n = int(0.05 * SR)
        hp = np.diff(rng.normal(0, 1, n + 1))                  # crude high-pass: only the hiss
        put("hat", s + half, hp * env(n, 0.001, 0.015) * 0.25)
# melody from 10 s: a simple A minor pentatonic phrase
scale = [440.0, 523.25, 587.33, 659.25, 783.99, 880.0]
phrase = [0, 2, 3, 2, 4, 3, 2, 0, 1, 2, 3, 5, 4, 3, 2, 1]
mel_notes = []
for k, s in enumerate(np.arange(10, DUR - 1, BEAT / 2)):
    if 15 <= s < 16:                                           # a breath in the breakdown
        continue
    f = scale[phrase[k % len(phrase)]]
    n = int(BEAT / 2 * SR); tt = np.arange(n) / SR
    tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * tt))   # triangle wave: a soft, flute-like synth
    put("melody", s, 0.22 * tri * env(n, 0.01, 0.25))
    mel_notes.append((float(s), f))
# voice: a soft "aah" with vibrato, two long phrases
for s, d, f in [(1.0, 3.5, 220.0), (6.0, 3.5, 246.94), (16.0, 3.0, 220.0)]:
    n = int(d * SR); tt = np.arange(n) / SR
    vib = 2 * np.pi * f * tt + 0.03 * np.sin(2 * np.pi * 5.5 * tt) * 2 * np.pi * 5
    sig = sum(a * np.sin(h * vib) for h, a in [(1, 1), (2, .5), (3, .35), (4, .12)])
    put("voice", s, 0.12 * sig * np.sin(np.pi * tt / d) ** 1.5)

mix = sum(stems.values())
mix = mix / np.abs(mix).max() * 0.85
mix *= np.clip(t / 0.3, 0, 1) * np.clip((DUR - t) / 1.0, 0, 1)

with wave.open("track.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())

# timeline: loudness of every instrument 30 times a second (0..1)
FPS = 30
hop = SR // FPS
frames = int(DUR * FPS)
levels = {}
for k, x in stems.items():
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(frames)])
    levels[k] = [round(float(v), 3) for v in rms / (rms.max() or 1)]
pitch = []
for i in range(frames):
    ti = i / FPS
    cur = [f for s, f in mel_notes if s <= ti < s + BEAT / 2]
    pitch.append(round((np.log2(cur[0] / 440) / np.log2(2)) if cur else -1, 3))   # 0 = A4, 1 = A5
captions = [
    [0.0, "[deep bass starts, slow and warm]"], [1.0, "[a soft voice hums a long note]"],
    [5.0, "[drums come in: steady kick, light claps]"], [10.0, "[a bright melody joins, dancing up and down]"],
    [15.0, "[drums stop for a quiet moment]"], [17.0, "[the beat returns for the ending]"],
    [19.5, "[the song fades out]"],
]
with open("timeline.json", "w") as f:
    json.dump({"fps": FPS, "duration": DUR, "bpm": BPM, "levels": levels, "pitch": pitch,
               "kicks": kicks, "captions": captions}, f)
print("track.wav + timeline.json:", frames, "frames,", len(kicks), "kicks")
with open("timeline.js", "w") as f:            # the page loads this, so it also works opened from disk
    f.write("window.TL=" + open("timeline.json").read() + ";")
