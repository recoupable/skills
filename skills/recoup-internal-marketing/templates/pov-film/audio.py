"""python3 audio.py OUT.wav : all sound from numpy, timed by perf.py. No samples.
Film: a royalty penny. Helpers down to hz() are shared; the cues below belong to this film."""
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
# ---- materials: struck metal, steel, dull thuds
def ring(f, d=1.1, dec=.30, k=1.): t = tt(d); return k * sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * r ** .7 / dec) for r, a in ((1, 1), (1.505, .55), (2.31, .45), (2.98, .28), (4.17, .16))) * np.minimum(1, t / .0008) * np.minimum(1, (d - t) / .02) / 1.6
def click(k=1., lo=1800, hi=9000): return k * noise(.03, lo, hi) * env(.03, .0004, .004)
def thump(f, d=.6): t = tt(d); return np.tanh(2.5 * np.sin(2 * np.pi * (f * t + 5 * (1 - np.exp(-t / .025)))) * env(d, .001, .15))
def coinhit(t, k=1., pan=0., f=None):
    f = f or g.uniform(2300, 4600); add('fx', t, ring(f, .5, g.uniform(.05, .13)), .16 * k, pan); add('fx', t, click(), .20 * k, pan); add('wet', t, ring(f, .5, .08), .05 * k, pan)
# ---- music: an original two-bar figure in F major, 120 bpm, played by the machine: coins for bells, steel for drums
def kick(): t = tt(.30); return np.tanh(2 * np.sin(2 * np.pi * (50 * t + 6 * (1 - np.exp(-t / .03)))) * env(.30, .001, .10))
def bass(m, d): t = tt(d); f = hz(m); return np.tanh(1.7 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t / .10))) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03)
def bell(m, d=1.2, dec=.34): t = tt(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * r ** .8 / dec) for r, a in ((1, 1), (2.0, .35), (3.01, .28), (5.4, .10))) * np.minimum(1, t / .0015) * np.minimum(1, (d - t) / .02)
def pad(ms, d):
    t = tt(d); x = 0
    for m in ms:
        for dt in (-.06, .05): x = x + sum(np.sin(2 * np.pi * hz(m + dt) * k * t + m * k) / k ** 1.8 for k in range(1, 6))
    return x / len(ms) * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .25)
FIG = [77, 72, 81, 79, 74, 77, 72, 69, 76, 79, 84, 81, 74, 72, 77, 79]      # eighth notes
CH = [([53, 57, 60, 64], 29), ([50, 57, 60, 65], 26), ([55, 58, 62, 65], 31), ([48, 55, 58, 64], 24)]
n = 0
for b in P.BEATS:
    if b >= P.HIT: break
    c, r = CH[(n // 3) % 4]; add('mus', b, kick(), .50); add('mus', b, bass(r + 12, .24), .26); add('mus', b + .25, bass(r + 12, .16), .16)
    if n % 2: add('mus', b, noise(.18, 700, 7000) * env(.18, .001, .035), .26); add('mus', b, ring(620, .3, .05), .10)
    for q in range(4): add('mus', b + q * .125, click(.8 if q == 2 else .4, 3500, 12000), .26, .35 if q % 2 else -.25)
    for q in (0, 1): add('mus', b + q * .25, bell(FIG[(2 * n + q) % 16]), .20, -.4 if q else .4)
    if n % 2 == 0: add('mus', b, pad(c, 1.05), .08)
    n += 1
music = bus.pop('mus') * gate(P.MUSIC - .01, P.HIT + .008)[:, None]; add('wet', 0, np.zeros(1)); bus['wet'] += music * .16
# the same figure far away, slow and minor, once we are on the heap
for i, m in enumerate((77, 72, 80, 79, 72, 68, 75, 72, 65)): b = P.LAND + .5 + i * .5; add('far', b, bell(m - 12, 2.0, .7), .20, .5 * (-1) ** i); add('wet', b, bell(m - 12, 2., .7), .22, -.4 * (-1) ** i)
for i, (c, r) in enumerate((([53, 56, 60, 67], 29), ([49, 56, 60, 65], 25), ([53, 56, 60, 63], 29))): add('far', P.LAND + .1 + 1.6 * i, pad(c, 2.0), .13); add('far', P.LAND + .1 + 1.6 * i, bass(r + 12, 1.6), .10)
bus['far'] = filt(bus['far'], 0, 2600) * .7
# ---- the machine room and the stream of coins
amb = (np.sin(2 * np.pi * 50 * T) + .5 * np.sin(2 * np.pi * 100 * T) + .25 * np.sin(2 * np.pi * 149 * T)) * .020; add('fx', 0, (amb + noise(P.END, 60, 420) * .06) * (1 - P.ss(9.2, 9.9, T)))
for t in np.cumsum(g.exponential(.055, 80)):
    if t < 2.9: coinhit(t, 2.6 * g.uniform(.25, .8) * (1 - .4 * (t > 1.6)), g.uniform(-.8, .8))
for i in range(23): add('fx', i * .125, click(.5, 1200, 4000), .10, .3)
sl = noise(P.END, 700, 5200); add('fx', 0, sl * np.clip(T / 2.85, 0, 1) ** 2 * gate(0, 2.88) * .34)                          # our slide down the tray
coinhit(P.TOUCH, 2.2, 0, 2093); add('fx', P.TOUCH, thump(62, .3), .5); add('wet', P.TOUCH, click(1), .5)
# ---- on the rail: roll noise follows the speed, joints tick, three coins find an owner
v = np.clip(np.gradient(P.dist(T), 1 / SR) / 10, 0, 1.2); on = gate(P.TOUCH, P.HIT + .02); rl = np.stack([noise(P.END, 900, 6000), noise(P.END, 900, 6000)], 1) * .05 + noise(P.END, 90, 380)[:, None] * .12; bus['fx'] += rl * (v * on * (1 + .25 * np.sin(P.dist(T) * 6.28)))[:, None]
for s in np.arange(2, P.STOP, 2.): t = float(np.interp(s, P._S, P._T)); add('fx', t, click(.7, 900, 5000), .22); add('fx', t, ring(410, .2, .03), .07)
for i, (s, sd, name) in enumerate(P.OPEN):
    te = float(np.interp(s - .3 - (7.0 + .3 * i), P._S, P._T)); pn = .65 * sd; add('fx', te, click(1, 700, 4000), .4, pn * .4); coinhit(te + .42, 1.7, pn, hz(89 + (0, 4, 7)[i])); add('fx', te + .42, ring(hz(89 + (0, 4, 7)[i]), 1.2, .35), .20, pn)
    for q in (.50, .57, .69): coinhit(te + q, .5, pn)
    tp = float(np.interp(s, P._S, P._T)); add('fx', tp - .2, noise(.4, 300, 1500) * np.sin(np.pi * tt(.4) / .4) ** 2, .12, pn)
# ---- the gate
add('fx', 7.93, noise(.27, 500, 5000) * (tt(.27) / .27) ** 2, .35)
for k_, a in ((P.HIT, 1.), (P.HIT + .121, .30), (P.HIT + .24, .13)): add('fx', k_, thump(46, .8), .85 * a); add('fx', k_, noise(.3, 200, 6000) * env(.3, .001, .05), .75 * a); add('fx', k_, ring(172, 1.6, .5), .42 * a); add('wet', k_, noise(.2, 200, 4000) * env(.2, .001, .05), .8 * a)
coinhit(P.HIT + .015, 2.4, 0, 1760)
for k_ in (8.42, 8.68): add('fx', k_, np.tanh(2 * np.sin(2 * np.pi * 185 * tt(.15)) + np.sin(2 * np.pi * 277 * tt(.15))) * np.minimum(1, tt(.15) / .005) * np.minimum(1, (.15 - tt(.15)) / .01), .16)            # refused: two flat buzzes
add('fx', P.TIP, ring(240, .5, .08), .3); add('fx', P.TIP, click(1, 500, 4000), .5); cr = noise(.5, 250, 1800) * np.sin(np.pi * tt(.5) / .5) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 31 * tt(.5)))); add('fx', P.TIP, cr, .22)
add('fx', 9.12, noise(.32, 900, 6000) * (tt(.32) / .32) ** 1.5, .30, .3); coinhit(P.FREE, 1.2, .6, 2637)
fl = P.ss(P.FREE, 10.2, T) * (1 - P.ss(P.LAND - .06, P.LAND, T)); add('fx', 0, noise(P.END, 150, 900) * fl * .20); add('wet', 0, noise(P.END, 150, 700) * fl * .08); add('wet', P.FREE + .1, ring(2637, 1.6, .6), .22)
# ---- the heap
add('fx', P.LAND, thump(50, .6), .75); add('wet', P.LAND, noise(.3, 300, 5000) * env(.3, .001, .06), .5)
for t in P.LAND + g.exponential(.20, 46): coinhit(min(t, 12.), g.uniform(.4, 1.3) * np.exp(-(t - P.LAND) / .5), g.uniform(-.9, .9), g.uniform(1500, 3600))
ys = np.clip(np.gradient(np.interp(T, P._T, P._Y), 1 / SR) / 9, 0, 1.2); add('fx', 0, noise(P.END, 700, 4200) * ys * gate(P.LAND, 13.8) * .10); t = P.LAND + .25
while t < 13.6: coinhit(t, g.uniform(.25, .7), g.uniform(-.8, .8), g.uniform(1400, 3300)); t += g.uniform(.05, .16)
add('fx', 0, noise(P.END, 50, 260) * P.ss(10.6, 11.2, T) * .09); add('fx', 13.55, noise(1., 180, 1100) * np.sin(np.pi * tt(1.) / 1.) ** 2, .15)
for t, f in ((13.85, 1568), (14.55, 1319)): add('wet', t, ring(f, 1.2, .5), .16, .6)           # one more falls, far away
# room: exponential noise tail, convolved
def verb(x, d=1.9):
    L = 2 ** int(np.ceil(np.log2(N + d * SR))); o = np.zeros_like(x)
    for c in (0, 1): ir = filt(g.normal(size=int(d * SR)), 200, 5200) * np.exp(-tt(d) / .45); ir /= np.sqrt((ir ** 2).sum()); o[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir, L), L)[:N]
    return o
wet = verb(bus.pop('wet')); mix = music + sum(bus.values()) + wet * .8; mix *= (1 - P.ss(15.05, 15.48, T))[:, None]
mix = np.tanh(mix * 1.15); mix *= .84 / np.abs(mix).max()
for a, b in ((0, 1.4), (1.4, 2.85), (2.85, 5.5), (5.5, 8.2), (8.2, 9.4), (9.4, 10.7), (10.7, 13.7), (13.7, 15.5)): s = mix[int(a * SR):int(b * SR)]; print(f'{a:5}-{b:5}  rms {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f}  peak {np.abs(s).max():.2f}')
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype('<i2').tobytes())
