"""Thor sound theme: thunder, struck metal and a low horn (original, synthesized). Usage: build_thor_sounds.py OUT/stereo"""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve

SR = 44100
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)
def t_(d): return np.arange(int(SR * d)) / SR
def noise(d, lo, hi):
    n = rng.normal(size=int(SR * d)); spec = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR); spec[(fr < lo) | (fr > hi)] = 0; y = np.fft.irfft(spec, len(n)); return y / np.abs(y).max()
def metal(f, d=1.0, amp=1.0, parts=((1, 1), (2.76, .55), (5.4, .3), (8.93, .16))):   # struck bar: partials that are not in tune with each other
    t = t_(d); return amp * sum(a * np.sin(2 * np.pi * f * m * t + m) * np.exp(-t * (3 + 2.2 * m) / d) for m, a in parts if f * m < 15000) * (1 - np.exp(-t * 2500))
def horn(f, d=.6, amp=.6, bright=1.0):              # brass-like: harmonics open up with the attack
    t = t_(d); env = np.minimum(1, t / .05) * np.minimum(1, (d - t) / (.25 * d)); vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .4); ph = 2 * np.pi * np.cumsum(f * vib) / SR
    return amp * env * sum(np.sin(k * ph) * (env * bright) ** (k * .45) / k ** 1.15 for k in range(1, 11) if f * k < 14000) / 2
def place(*parts):
    n = max(int(o * SR) + len(s) for o, s in parts); y = np.zeros(n)
    for o, s in parts: y[int(o * SR): int(o * SR) + len(s)] += s
    return y
def thunder(d=2.0, amp=.9, crack=True):
    t = t_(d); roll = noise(d, 25, 160) * np.exp(-t * 3.0 / d) * (.6 + .4 * np.sin(2 * np.pi * 3.1 * t + 2 * np.sin(5 * t))) * np.minimum(1, t / .06)
    return amp * (roll + (.55 * noise(d, 700, 7000) * np.exp(-t * 22) if crack else 0))
def spark(d=.18, amp=.35): t = t_(d); return amp * noise(d, 2500, 11000) * np.exp(-t * 26) * (np.sin(2 * np.pi * 90 * t) > 0)
def room(y, wet=.20, d=1.1):
    ir = rng.normal(size=int(SR * d)) * np.exp(-np.arange(int(SR * d)) / (SR * d / 5)); ir /= np.abs(ir).sum() / 6
    w = fftconvolve(y, ir)[: len(y) + int(SR * .3)]; y = np.pad(y, (0, len(w) - len(y)))
    return (1 - wet) * y + wet * w
def save(name, y, peak=.5):
    y = room(y); y = y / max(np.abs(y).max(), 1e-6) * peak
    fade = min(int(.05 * SR), len(y)); y[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.stack([y, np.roll(y, int(.0006 * SR)) * .97], 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "libvorbis", "-q:a", "5", str(OUT / f"{name}.oga")], input=pcm, check=True)

D4, F4, A4, C5, D5, F5, A5, D3, A3 = 293.7, 349.2, 440, 523.3, 587.3, 698.5, 880, 146.8, 220
sounds = {
 "bell":                 place((0, metal(D5, 1.0))),
 "message-new-instant":  place((0, metal(A4, .6)), (.12, metal(D5, .8))),
 "message":              place((0, metal(D5, .8))),
 "complete":             place((0, metal(D4, .6)), (.13, metal(A4, .6)), (.26, metal(D5, 1.0))),
 "dialog-information":   place((0, metal(A4, .8))),
 "dialog-warning":       place((0, metal(F4, .6)), (.2, metal(F4, .7))),
 "dialog-error":         place((0, metal(A3 * .94, .8)), (.02, thunder(1.0, .8))),
 "desktop-login":        place((0, thunder(2.6)), (.55, horn(D3, 1.3, .5, .8)), (1.05, horn(A3, 1.2, .5, .8)), (1.6, metal(D5, 1.4, .7))),
 "desktop-logout":       place((0, horn(A3, .7, .5, .7)), (.45, horn(D3, 1.0, .5, .6)), (.7, thunder(1.8, .6, False))),
 "device-added":         place((0, spark()), (.03, metal(A4, .4)), (.13, metal(D5, .6))),
 "device-removed":       place((0, metal(D5, .4)), (.11, metal(A4, .6))),
 "power-plug":           place((0, spark(.3, .6)), (.10, metal(D5, .7))),
 "power-unplug":         place((0, metal(D4, .7)), (.05, thunder(.7, .4, False))),
 "battery-low":          place((0, horn(F4, .35, .5)), (.45, horn(F4, .35, .5)), (.9, horn(D4, .6, .5))),
 "screen-capture":       place((0, spark(.12, .8)), (.04, metal(A5, .4, .6))),
 "trash-empty":          place((0, thunder(1.1, .9, False))),
 "audio-volume-change":  place((0, metal(A5, .25, .7))),
 "window-attention":     place((0, metal(C5, .5)), (.15, metal(C5, .6, .7))),
 "service-login":        place((0, horn(D4, .35, .5)), (.28, horn(A4, .6, .5))),
 "service-logout":       place((0, horn(A4, .35, .5)), (.28, horn(D4, .6, .5))),
 "network-connectivity-established": place((0, metal(D4, .4)), (.1, metal(A4, .4)), (.2, metal(D5, .7))),
 "network-connectivity-lost":        place((0, metal(D5, .4)), (.13, metal(F4, .7))),
 "software-update-available":        place((0, metal(A4, .5)), (.16, metal(F5, .8, .7))),
}
for n, y in sounds.items(): save(n, y)
(OUT.parent / "index.theme").write_text("[Sound Theme]\nName=Thor\nComment=Thunder, struck metal and a low horn (original, synthesized)\n"
                                        "Inherits=Yaru,freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n")
print(len(sounds), "sounds")
