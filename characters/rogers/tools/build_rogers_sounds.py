"""Rogers sound theme: brass, struck metal and typewriter ticks (original, synthesized). Usage: build_rogers_sounds.py OUT/stereo"""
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
def tick(amp=.8): t = t_(.05); return amp * noise(.05, 1800, 9000) * np.exp(-t * 130) + .3 * amp * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 90)
def ring(f, d=1.3, amp=.8): return metal(f, d, amp, ((1, 1), (1.51, .5), (2.33, .55), (3.9, .3), (5.1, .2)))
def static(d=.35, amp=.25): t = t_(d); return amp * noise(d, 900, 4200) * np.sin(np.pi * t / d)
def drum(n=6, gap=.07, amp=.5): return place(*((i * gap, amp * (.5 + .5 * i / n) * noise(.09, 180, 5200) * np.exp(-t_(.09) * 45)) for i in range(n)))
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

G3, C4, E4, G4, A4, C5, E5, G5 = 196, 261.6, 329.6, 392, 440, 523.3, 659.3, 784
sounds = {
 "bell":                 place((0, ring(G5, 1.0))),
 "message-new-instant":  place((0, tick()), (.09, tick()), (.2, ring(C5 * 2, .7, .7))),
 "message":              place((0, tick()), (.1, ring(G5, .7, .7))),
 "complete":             place((0, horn(G4, .18, .5)), (.16, horn(C5, .18, .5)), (.32, horn(E5, .5, .5))),
 "dialog-information":   place((0, horn(G4, .4, .5, .7))),
 "dialog-warning":       place((0, horn(E4, .22, .5)), (.27, horn(E4, .4, .5))),
 "dialog-error":         place((0, ring(G3, 1.0)), (.05, horn(C4 * .94, .6, .5, .8))),
 "desktop-login":        place((0, drum(12, .06)), (.72, horn(G4, .22, .5)), (.94, horn(C5, .22, .5)), (1.16, horn(E5, .9, .5)), (1.16, horn(G4, .9, .3)), (1.5, ring(G5, 1.4, .4))),
 "desktop-logout":       place((0, horn(E5, .3, .5, .8)), (.3, horn(C5, .3, .5, .7)), (.6, horn(G4, .9, .5, .6))),
 "device-added":         place((0, tick()), (.07, horn(C5, .3, .4))),
 "device-removed":       place((0, horn(C5, .15, .4)), (.13, horn(G4, .3, .4)), (.4, tick(.5))),
 "power-plug":           place((0, tick(1)), (.06, ring(E5, .7))),
 "power-unplug":         place((0, ring(C5, .6)), (.3, tick(.6))),
 "battery-low":          place((0, horn(G4, .3, .5, .7)), (.42, horn(G4, .3, .5, .7)), (.84, horn(E4, .6, .5, .6))),
 "screen-capture":       place((0, tick(1)), (.08, tick(.7)), (.1, ring(G5, .3, .3))),
 "trash-empty":          place((0, drum(8, .055, .8)), (.4, static(.4))),
 "audio-volume-change":  place((0, tick(1))),
 "window-attention":     place((0, tick()), (.1, tick()), (.2, tick()), (.3, ring(C5 * 2, .5, .6))),
 "service-login":        place((0, static()), (.25, horn(G4, .16, .5)), (.4, horn(C5, .45, .5))),
 "service-logout":       place((0, horn(C5, .16, .5)), (.15, horn(G4, .45, .5)), (.5, static())),
 "network-connectivity-established": place((0, static(.3)), (.22, ring(C5, .4, .6)), (.34, ring(G5, .7, .7))),
 "network-connectivity-lost":        place((0, ring(G5, .3, .6)), (.12, ring(C5, .6, .7)), (.3, static(.5))),
 "software-update-available":        place((0, horn(C5, .16, .5)), (.16, horn(G5, .45, .4))),
}
for n, y in sounds.items(): save(n, y)
(OUT.parent / "index.theme").write_text("[Sound Theme]\nName=Rogers\nComment=Brass, struck metal and typewriter ticks (original, synthesized)\n"
                                        "Inherits=Yaru,freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n")
print(len(sounds), "sounds")
