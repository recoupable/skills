"""python3 audio.py OUT.wav : all sound from numpy, timed by perf.py. No samples.
Worked example: the record needle. Keep the helpers down to hz(); the cues below them belong to this film."""
import sys, wave, numpy as np, perf as P
SR = 48000; N = int(P.END * SR); T = np.arange(N) / SR; g = np.random.default_rng(11); bus = {}
def filt(x, lo=0, hi=1e9, o=4):
    F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); m = 1 / np.sqrt(1 + (f / hi) ** (2 * o))
    if lo: m = m * (1 - 1 / np.sqrt(1 + (f / lo) ** (2 * o)))
    return np.fft.irfft(F * (m if x.ndim == 1 else m[:, None]), len(x), axis=0)
def noise(d, lo, hi): x = filt(g.normal(size=int(d * SR)), lo, hi); return x / (np.abs(x).max() + 1e-9)
def tt(d): return np.arange(int(d * SR)) / SR
def add(b, t, x, k=1., pan=0.):
    B = bus.setdefault(b, np.zeros((N, 2))); i = int(t * SR); x = x[:max(0, N - i)]; a = (pan + 1) * np.pi / 4; B[i:i + len(x), 0] += x * k * np.cos(a) * 1.41; B[i:i + len(x), 1] += x * k * np.sin(a) * 1.41
def env(d, a, dec): t = tt(d); return np.minimum(1, t / a) * np.exp(-t / dec) * np.minimum(1, (d - t) / .01)
def gate(t0, t1, a=.005, r=.01): return np.clip((T - t0) / a, 0, 1) * np.clip((t1 - T) / r, 0, 1)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---- the record's music: A minor, 120 bpm
def kick(): t = tt(.32); return np.tanh(2.2 * np.sin(2 * np.pi * (46 * t + 8.5 * (1 - np.exp(-t / .03)))) * env(.32, .001, .11))
def snare(): return .75 * noise(.24, 900, 7500) * env(.24, .001, .055) + .5 * np.sin(2 * np.pi * 185 * tt(.24)) * env(.24, .001, .04)
def hat(): return noise(.09, 6500, 14000) * env(.09, .001, .02)
def bass(m, d): t = tt(d); f = hz(m); return np.tanh(1.8 * (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * np.exp(-t / .12))) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03)
def pluck(m, d=.5): t = tt(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (5 + 4 * k)) / k ** 1.1 for k in range(1, 8)) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .02)
def pad(ms, d):
    t = tt(d); x = 0
    for m in ms:
        for dt in (-.06, .05): x = x + sum(np.sin(2 * np.pi * hz(m + dt) * k * t + m * k) / k ** 1.7 for k in range(1, 7))
    return x / len(ms) * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .25)
CH = [([57, 60, 64, 71], 33), ([53, 57, 60, 67], 29), ([48, 55, 64, 71], 36), ([55, 59, 62, 69], 31)]
for i, b in enumerate(P.BEATS):
    if b >= P.END: break
    if P.HIT - .01 <= b < P.LAND - .01: continue
    full = b >= P.LAND - .01; c, r = CH[(i // 2) % 4]; add('mus', b, kick(), .62); add('mus', b + .25, hat(), .16, .3)
    if full: add('mus', b + .125, hat(), .07, -.4); add('mus', b + .375, hat(), .07, .5)
    if i % 2: add('mus', b, snare(), .36)
    add('mus', b + (0 if i % 2 else .02), bass(r, .22), .30); add('mus', b + .25, bass(r + (12 if i % 2 else 0), .2), .24)
    for f, side in ((.25, -.6), (.75, .6)): add('mus', b + f * .5, pluck(c[(i + (side > 0) * 2) % 4] + 12), .22, side)      # same quarter points as the wall cuts
    if full: add('mus', b, pluck(c[i % 4] + 24, .8), .13, .1)
    if i % 2 == 0: add('mus', b, pad(c, 1.0), .11 if full else .06)
music = bus.pop('mus'); music *= (gate(P.MUSIC - .01, P.HIT + .012) + gate(P.LAND - .002, P.END))[:, None]
k = P.ss(P.LIFT, P.LIFT + .35, T)[:, None]; thin = filt(music, 700, 4200) * .5; music = music * (1 - k) + thin * k * (1 - P.ss(P.LIFT + .1, 15.1, T))[:, None]
add('wet', 0, np.zeros(1)); bus['wet'] += music * .16
# far room before the drop: the last song through a wall
for b in (0., 1.): add('room', b, pad(CH[int(b) % 4][0], 1.9), .05)
bus['room'] = filt(bus['room'], 0, 420) * (P.ss(.1, .9, T) * (1 - P.ss(1.6, 2.6, T)))[:, None]
# motor, air, arm
hum = (np.sin(2 * np.pi * 50 * T) + .5 * np.sin(2 * np.pi * 100 * T)) * .022; add('fx', 0, hum * P.ss(.05, .8, T) * (1 - P.ss(14.7, 15.4, T)) * (1 - .6 * P.ss(P.TOUCH, P.TOUCH + .1, T)))
add('fx', 0, noise(P.END, 60, 500) * .03 * P.ss(.05, .9, T) * (1 - P.ss(14.8, 15.45, T)))
v = np.abs(np.gradient(np.array([P.macro(t)[2] for t in np.arange(0, 2.86, .01)]), .01)); v = np.interp(T, np.arange(0, 2.86, .01), v / v.max(), right=0); w = noise(P.END, 250, 1400); add('fx', 0, w * v ** 1.4 * .26); add('wet', 0, w * v ** 1.4 * .10)
add('fx', 1.36, noise(.05, 1500, 5000) * env(.05, .001, .008), .22, -.2); add('fx', 1.40, np.sin(2 * np.pi * 210 * tt(.1)) * env(.1, .002, .02), .16)
# contact, groove hiss that follows speed, crackle
def thump(f, d=.6): t = tt(d); return np.tanh(2.5 * np.sin(2 * np.pi * (f * t + 5 * (1 - np.exp(-t / .025)))) * env(d, .001, .15))
def slam(t, k): add('fx', t, thump(43), .62 * k); add('fx', t, noise(.14, 500, 6000) * env(.14, .001, .025), .42 * k); add('wet', t, noise(.14, 500, 4000) * env(.14, .001, .03), .4 * k)
slam(P.TOUCH, .9); slam(P.LAND, 1.); on = gate(P.TOUCH, P.HIT + .01, .01, .02) + gate(P.LAND, P.LIFT + .12, .004, .08)
sp = np.gradient(P.dist(T), 1 / SR) / 11; hs = np.stack([noise(P.END, 1500, 9000), noise(P.END, 1500, 9000)], 1) * .045 + noise(P.END, 90, 260)[:, None] * .10; bus['fx'] += hs * (on * sp)[:, None]
for t in np.cumsum(g.exponential(.045, 400)):
    if t < P.END - .05 and on[int(t * SR)] > .5: a = .04 + .26 * g.random() ** 5; n = noise(.012, 1200, 9000) * env(.012, .0003, .0018); add('fx', t, n, a * (1.7 if t < P.MUSIC else .8), g.uniform(-.8, .8))
for f in (4.75, 5.5, 11.5): add('fx', f - .16, noise(.34, 300, 1500) * np.sin(np.pi * tt(.34) / .34) ** 3, .16)                       # fibres pass overhead
a_ = noise(1.9, 220, 1300) * np.sin(np.pi * tt(1.9) / 1.9) ** 2; add('fx', 5.75, a_, .17); add('wet', 5.75, a_, .08)                                       # up out of the groove and back
for k_, pn in ((11.05, -.7), (11.7, .7)): add('fx', k_, noise(.5, 260, 1500) * np.sin(np.pi * tt(.5) / .5) ** 2, .17, pn)                      # bank left, bank right
for k_ in g.uniform(12.42, 12.78, 26): add('fx', k_, noise(.05, 1800, 8000) * env(.05, .004, .012), g.uniform(.05, .15), g.uniform(-.9, .9))   # through the tangle
# the hit, slow motion, the landing
x = noise(.4, 150, 1600) * env(.4, .001, .07); add('fx', P.HIT, x, .75); add('fx', P.HIT, thump(58, .5), .7); add('wet', P.HIT, x, .9)
for k_ in P.HIT + g.exponential(.28, 90): add('fx', min(k_, 9.6), noise(.02, 700, 5000) * env(.02, .0005, .004), .22 * np.exp(-(k_ - P.HIT) / .5) * g.random(), g.uniform(-.9, .9))      # crumbs
add('wet', P.HIT, pluck(76, 1.6) * .5 + pluck(83, 1.6) * .35, .30)
q = np.clip((T - P.HIT) / (P.LAND - P.HIT), 0, 1); fl = np.sin(np.pi * q); w = noise(P.END, 180, 900); add('fx', 0, w * fl ** 1.5 * .13); add('wet', 0, pad([64, 71, 76, 83], P.END) * fl ** 2 * .06)
for h in (9.12, 9.34, 9.92, 10.14): add('fx', h, thump(38, .4), .30 if h in (9.12, 9.92) else .2)                                             # one slow heartbeat, twice
r = noise(.75, 300, 6000) * (tt(.75) / .75) ** 3; add('fx', P.LAND - .75, r, .20)
add('fx', P.LIFT, noise(.3, 900, 7000) * env(.3, .004, .06), .35); add('fx', P.LIFT + .02, noise(1.3, 200, 1100) * np.sin(np.pi * tt(1.3) / 1.3) ** 2, .16)
# room: exponential noise tail, convolved
def verb(x, d=1.7):
    L = 2 ** int(np.ceil(np.log2(N + d * SR))); o = np.zeros_like(x)
    for c in (0, 1): ir = filt(g.normal(size=int(d * SR)), 200, 5200) * np.exp(-tt(d) / .38); ir /= np.sqrt((ir ** 2).sum()); o[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir, L), L)[:N]
    return o
wet = verb(bus.pop('wet')); mix = music + sum(bus.values()) + wet * .8; mix *= (1 - P.ss(15.0, 15.48, T))[:, None]
mix = np.tanh(mix * 1.15); mix *= .84 / np.abs(mix).max()
for a, b in ((0, 1.4), (1.4, 2.85), (2.85, 4.2), (4.2, 8.2), (8.3, 10.6), (10.7, 13.7), (13.7, 15.5)): s = mix[int(a * SR):int(b * SR)]; print(f'{a:5}-{b:5}  rms {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f}  peak {np.abs(s).max():.2f}')
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype('<i2').tobytes())
