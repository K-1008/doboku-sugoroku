"""2026-12-24: two own tracks for the scenes that had no music of their own (user: "missing music may be made"): BGM_Board_Disaster (rain /
earthquake shows, tense but not frightening) and BGM_Town_Finale (the look back at the town, warm). Everything is computed here with numpy:
no samples, no soundfont, so there is nothing to license. The last notes and the reverb wrap round to the start, so the loop has no seam.
    python Tools/Audio/make_bgm.py   ->  SourceArt/Audio/BGM1224/*.wav  (44.1 kHz, 16 bit, stereo, about -16 LUFS)"""
import os, re, subprocess, wave
import numpy as np
SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'SourceArt', 'Audio', 'BGM1224')
rng = np.random.default_rng(1224)
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(n):
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', n)
    return 12 * (int(m[3]) + 1) + NAMES[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]


def hz(n): return 440.0 * 2 ** (((midi(n) if isinstance(n, str) else n) - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def fade(x, a=0.004, r=0.03):
    n = len(x); k = min(int(a * SR), n // 2); q = min(int(r * SR), n // 2)
    x[:k] *= np.linspace(0, 1, k); x[n - q:] *= np.linspace(1, 0, q); return x


# ---- instruments (mono) ----
def marimba(f, d, v=1.0):
    t = tt(1.1); return fade(v * (np.sin(2 * np.pi * f * t) * np.exp(-t * 5.2) + 0.28 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 16) + 0.08 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 45)), 0.002)
def glock(f, d, v=1.0):
    t = tt(1.8); return fade(v * (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.8) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 7) + 0.10 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 16)), 0.002)
def pluck(f, d, v=1.0, bright=0.5):
    # Karplus-Strong, one period at a time
    n = max(2, int(round(SR / f))); p = rng.uniform(-1, 1, n)
    for _ in range(2 if bright > 0.5 else 5): p = 0.5 * (p + np.roll(p, 1))
    out = [p]
    for _ in range(int(1.4 * f)): p = 0.4985 * (p + np.roll(p, 1)); out.append(p)
    x = np.concatenate(out); x -= x.mean(); return fade(v * 1.4 * x / (np.abs(x).max() + 1e-9), 0.001, 0.2)
def strings(f, d, v=1.0, att=0.25, rel=0.5, dark=9.0):
    t = tt(d + rel); x = np.zeros_like(t)
    for det, ph in ((-0.0035, 0.0), (0.0, 1.7), (0.0040, 3.1)):
        p = 2 * np.pi * f * (1 + det) * t + 0.012 * 5 * np.sin(2 * np.pi * 5.1 * t + ph) * np.minimum(1, t / 0.6)
        for k in range(1, 16):
            if k * f > 9000: break
            x += np.sin(k * p + ph * k) * np.exp(-k * k / (dark * dark)) / k
    env = np.minimum(1, t / att) * np.where(t < d, 1, np.maximum(0, 1 - (t - d) / rel) ** 2); return v * 0.33 * x * env
def flute(f, d, v=1.0):
    t = tt(d + 0.18); vib = 0.10 * np.sin(2 * np.pi * 5.3 * t) * np.clip((t - 0.25) / 0.4, 0, 1); p = 2 * np.pi * f * t + vib * 3
    x = np.sin(p) + 0.32 * np.sin(2 * p) + 0.13 * np.sin(3 * p) + 0.04 * np.sin(4 * p)
    env = np.minimum(1, t / 0.05) * np.where(t < d, 1, np.exp(-(t - d) * 22)); return fade(v * 0.7 * x * env)
def horn(f, d, v=1.0):
    t = tt(d + 0.15); x = np.zeros_like(t); b = 2.2 + 4.0 * np.minimum(1, t / 0.12) * np.exp(-t * 0.8)
    for k in range(1, 12): x += np.sin(2 * np.pi * k * f * t) * np.exp(-k / b) * (1 if k < 8 else 0.5)
    env = np.minimum(1, t / 0.035) * np.where(t < d, 1, np.exp(-(t - d) * 25)); return fade(v * 0.8 * x * env)
def bass(f, d, v=1.0):
    t = tt(d + 0.12); x = np.sin(2 * np.pi * f * t) + 0.30 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    return fade(v * x * np.exp(-t * 1.3) * np.where(t < d, 1, np.exp(-(t - d) * 30)), 0.006)
def taiko(v=1.0, lo=62.0):
    t = tt(0.9); p = 2 * np.pi * (lo * t + 55 * (1 - np.exp(-t * 28)) / 28); n = np.convolve(rng.normal(size=len(t)), np.ones(24) / 24, 'same')
    return fade(v * (np.sin(p) * np.exp(-t * 6.5) + 1.2 * n * np.exp(-t * 40)), 0.001)
def shaker(v=1.0):
    t = tt(0.09); n = np.diff(rng.normal(size=len(t) + 1)); return fade(v * 0.35 * n * np.minimum(1, t / 0.012) * np.exp(-t * 55), 0.001)
def wood(v=1.0, f=820.0):
    t = tt(0.16); return fade(v * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 1.52 * f * t)) * np.exp(-t * 48), 0.001)


class Mix:
    def __init__(s, bpm, bars): s.beat = 60 / bpm; s.n = int(round(bars * 4 * s.beat * SR)); s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2))
    def add(s, x, beat, pan=0.0, send=0.25):
        i = int(round(beat * s.beat * SR)); a = np.pi / 4 * (1 + pan); st = np.stack([x * np.cos(a), x * np.sin(a)], 1); idx = (i + np.arange(len(x))) % s.n
        np.add.at(s.dry, idx, st); np.add.at(s.wet, idx, st * send)
    def render(s, name, room, lufs=-16.0):
        L = int(room * 2.2 * SR); t = np.arange(L) / SR; out = s.dry.copy()
        for c in (0, 1):
            ir = rng.normal(size=L) * np.exp(-t * 6.9 / (room * 2)); ir = np.convolve(ir, np.ones(5) / 5, 'same'); ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
            buf = np.zeros(s.n); np.add.at(buf, np.arange(L) % s.n, ir)           # circular: the tail goes round into the start
            out[:, c] += np.fft.irfft(np.fft.rfft(s.wet[:, c]) * np.fft.rfft(buf), s.n)
        f = np.fft.rfftfreq(s.n, 1 / SR); hp = f ** 2 / (f ** 2 + 32.0 ** 2)
        out = np.stack([np.fft.irfft(np.fft.rfft(out[:, c]) * hp, s.n) for c in (0, 1)], 1); out /= np.abs(out).max()
        os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, name + '.wav')
        def write(g):
            y = out * g; y = np.where(np.abs(y) > 0.8, np.sign(y) * (0.8 + 0.18 * np.tanh((np.abs(y) - 0.8) / 0.18)), y)   # soft knee
            with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())
            r = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
            return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), np.abs(y).max()
        g = 0.7
        for _ in range(4): l, pk = write(g); g *= 10 ** ((lufs - l) / 20)
        l, pk = write(g); print('%s %.1f s  %.1f LUFS  peak %.2f' % (name, s.n / SR, l, pk))


def finale():
    m = Mix(96, 32)
    ch = [('C3', 'E4 G4 C5'), ('B2', 'D4 G4 B4'), ('A2', 'E4 A4 C5'), ('E3', 'E4 G4 B4'), ('F2', 'F4 A4 C5'), ('C3', 'E4 G4 C5'), ('D3', 'F4 A4 D5'), ('G2', 'D4 G4 B4'),
          ('F2', 'F4 A4 C5'), ('G2', 'D4 G4 B4'), ('E3', 'E4 G4 B4'), ('A2', 'E4 A4 C5'), ('D3', 'F4 A4 D5'), ('G2', 'F4 G4 B4'), ('C3', 'E4 G4 C5'), ('C3', 'E4 G4 C5')]
    mel = ('E5 1 G5 1 C6 1.5 B5 .5|B5 1 A5 .5 G5 .5 D5 2|C5 1 E5 1 A5 1.5 G5 .5|G5 1 E5 1 B4 2|A4 1 C5 1 F5 1.5 E5 .5|E5 1 D5 .5 C5 .5 G4 2|A4 1 D5 1 F5 1 A5 1|G5 3 - 1|'
           'A5 1.5 G5 .5 F5 1 C6 1|B5 1.5 A5 .5 G5 2|G5 1.5 F5 .5 E5 1 B5 1|A5 3 G5 1|F5 1 E5 .5 F5 .5 A5 1 D6 1|C6 1 B5 1 A5 .5 B5 .5 D6 1|C6 4|- 2 G5 1 - 1').split('|')
    for rep in (0, 1):
        for b in range(16):
            at = 64 * rep + 4 * b; root, tri = ch[b]; tri = tri.split()
            for n in tri: m.add(strings(hz(n), 4 * m.beat, 0.085 + 0.02 * rep, 0.5, 0.7, 6.0), at, {0: -0.45, 1: 0.0, 2: 0.45}[tri.index(n)], 0.5)
            m.add(bass(hz(root), 1.8 * m.beat, 0.34), at, 0, 0.05); m.add(bass(hz(root) * (1.5 if root[0] not in 'BE' else 1.0), 1.5 * m.beat, 0.22), at + 2.5, 0, 0.05)
            arp = [0, 1, 2, 1, 2, 1, 0, 1]
            for i, k in enumerate(arp): m.add(pluck(hz(tri[k]), 1, 0.13 + (0.03 if i % 4 == 0 else 0)), at + i * 0.5 + rng.uniform(0, 0.012), -0.35 + 0.1 * k, 0.35)
            if rep or b >= 8:
                for i in range(8): m.add(shaker(0.10 if i % 2 else 0.05), at + i * 0.5, 0.4, 0.1)
            if rep:
                m.add(taiko(0.20), at, 0, 0.2); m.add(wood(0.07, 740), at + 2, -0.2, 0.3)
                for i, k in ((0, 2), (1.5, 1), (3, 2)): m.add(marimba(hz(tri[k]) * 2, 1, 0.09), at + i, 0.35, 0.3)
            p = 0.0; toks = mel[b].split()
            for n, d in zip(toks[::2], toks[1::2]):
                d = float(d)
                if n != '-':
                    if rep == 0: m.add(marimba(hz(n), d, 0.34), at + p, 0.05, 0.35); m.add(glock(hz(n) * 2, d, 0.045), at + p, 0.15, 0.5)
                    else: m.add(flute(hz(n), d * m.beat * 0.95, 0.20), at + p, 0.0, 0.45); m.add(glock(hz(n) * 2, d, 0.05), at + p, 0.2, 0.5)
                p += d
    m.render('BGM_Town_Finale', 1.1)


def disaster():
    m = Mix(138, 24)
    ch = [('D2', 'D4 F4 A4')] * 2 + [('Bb1', 'D4 F4 Bb4'), ('A1', 'C#4 E4 A4')] + [('D2', 'D4 F4 A4')] * 2 + [('G1', 'D4 G4 Bb4'), ('A1', 'C#4 E4 A4')] + \
         [('Bb1', 'D4 F4 Bb4'), ('C2', 'E4 G4 C5'), ('D2', 'F4 A4 D5'), ('D2', 'F4 A4 D5'), ('G1', 'D4 G4 Bb4'), ('A1', 'E4 G4 A4'), ('Bb1', 'D4 F4 Bb4'), ('A1', 'C#4 E4 A4')]
    ch = ch + ch[:8]
    mel = {8: 'D5 1.5 F5 .5 A5 2', 9: 'G5 1.5 E5 .5 C5 2', 10: 'F5 1.5 E5 .5 D5 1 A4 1', 11: 'D5 3 - 1', 12: 'Bb4 1.5 D5 .5 G5 2', 13: 'A5 1 G5 1 E5 2', 14: 'F5 1 E5 1 D5 2', 15: 'C#5 2 E5 2'}
    for b, (root, tri) in enumerate(ch):
        at = 4 * b; tri = tri.split(); r = midi(root); big = b >= 8
        for i in range(8):
            up = 12 if i in (3, 6) else 0
            m.add(pluck(hz(r + 12 + up), 1, 0.30 if i in (0, 3, 6) else 0.19, 0.6), at + i * 0.5, -0.15, 0.15)
            m.add(strings(hz(r + 24), 0.17, 0.16 if i in (0, 3, 6) else 0.10, 0.012, 0.08, 7.0), at + i * 0.5, 0.25, 0.25)
        m.add(bass(hz(r + 12), 1.4 * m.beat, 0.36), at, 0, 0.05); m.add(bass(hz(r + 12), 0.9 * m.beat, 0.28), at + 1.5, 0, 0.05); m.add(bass(hz(r + 12), 0.9 * m.beat, 0.28), at + 3, 0, 0.05)
        for i, n in enumerate(tri): m.add(strings(hz(n), 4 * m.beat, 0.085 if big else 0.060, 0.35, 0.35, 6.0), at, (-0.5, 0.0, 0.5)[i], 0.45)
        for p, v in ((0, 0.62), (1.5, 0.40), (3, 0.46)) + (((3.5, 0.34),) if b % 2 else ()): m.add(taiko(v), at + p, 0, 0.25)
        if b % 8 == 7:
            for i in range(4): m.add(taiko(0.24 + 0.07 * i, 88 - 6 * i), at + 2 + i * 0.5, -0.4 + 0.25 * i, 0.3)
        for i in range(8): m.add(shaker(0.13 if i % 2 else 0.06), at + i * 0.5, 0.35, 0.1)
        m.add(wood(0.10, 980), at + 1, -0.4, 0.3); m.add(wood(0.10, 760), at + 2.5, -0.3, 0.3)
        if b in mel:
            p = 0.0; toks = mel[b].split()
            for n, d in zip(toks[::2], toks[1::2]):
                d = float(d)
                if n != '-': m.add(horn(hz(n) / 2, d * m.beat * 0.92, 0.17), at + p, -0.1, 0.4); m.add(flute(hz(n), d * m.beat * 0.9, 0.06), at + p, 0.2, 0.4)
                p += d
    m.render('BGM_Board_Disaster', 0.8)


finale(); disaster()
