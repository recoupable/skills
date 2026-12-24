"""One performance for picture and sound: times, camera path, eyelids. numpy only. Film: a royalty penny.
Unit: our coin has radius 1. Local frames: x right, y forward, z up."""
import numpy as np
FPS, NF, END = 30, 465, 15.5
TITLE = ('The world through the eyes of', 'a royalty penny')
TITLE_END = 2.35                                       # the title starts to fade here; end it before the first sign has to be read
TOUCH, MUSIC, HIT, TIP, FREE, SWAP, LAND, LIFT = 2.85, 3.2, 8.2, 8.95, 9.42, 10.0, 10.7, 13.6     # FREE: we leave the tipped rail. SWAP: dark, new set
BEAT = .5
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def keys(t, K):                                       # smooth steps between keys
    o = np.full(np.shape(t), float(K[0][1])) if np.ndim(t) else float(K[0][1])
    for (a, u), (b, v) in zip(K, K[1:]): o = o + (v - u) * ss(a, b, t)
    return o
r_ = np.radians
BEATS = np.arange(MUSIC, END + 1, BEAT); BEATS = BEATS[(BEATS < HIT - .01) | (BEATS > LAND - .01)]
_T = np.arange(0, END + 1, 1 / 480)
def _int(K, t0): v = keys(_T, K) * (_T >= t0); return np.concatenate([[0], np.cumsum(v[1:] + v[:-1]) / 960])
# ---------------------------------------------------------------- the rail
_S = _int([(2.85, 6.5), (3.5, 8), (4.0, 9.5), (4.8, 7.8), (5.6, 8), (6.3, 10), (7.0, 8), (7.7, 10), (8.12, 10), (8.22, 0)], TOUCH)
def dist(t): return np.interp(t, _T, _S)
D, UP = 1.28, .68                                      # the eye sits this far behind and above the middle of its coin
STOP = float(dist(9)); GATE = STOP + 2.52
OPEN = [(float(dist(a)) + 1.5, side, n) for a, side, n in ((4.95, -1, 'WRITER'), (6.05, 1, 'PUBLISHER'), (7.15, -1, 'LABEL'))]
_s = np.arange(-20, STOP + 60, .02); d_ = lambda a: float(dist(a))
_H = r_(keys(_s, [(d_(3.0), 0), (d_(4.4), 9), (d_(5.5), -10), (d_(6.8), 9), (d_(7.7), 0)]))
_Q = r_(keys(_s, [(d_(3.0), -10), (d_(3.8), -26), (d_(4.6), -7), (d_(5.4), -8), (d_(6.1), -25), (d_(6.8), -6), (d_(7.3), -14), (d_(7.9), 0)]))
_F = np.stack([-np.sin(_H) * np.cos(_Q), np.cos(_H) * np.cos(_Q), np.sin(_Q)], 1); _P = np.cumsum(_F, 0) * .02; _P -= _P[1000]
def frame(s):
    """Rail at distance s: position, right, forward, up."""
    p = np.stack([np.interp(s, _s, _P[:, i]) for i in range(3)], -1); h, q = np.interp(s, _s, _H), np.interp(s, _s, _Q); z = 0 * h
    f = np.stack([-np.sin(h) * np.cos(q), np.cos(h) * np.cos(q), np.sin(q)], -1); r = np.stack([np.cos(h), np.sin(h), z], -1); return p, r, f, np.cross(r, f)
def shake(t):
    d = t - HIT; return (np.exp(-d / .13) * np.cos(d * 34)) if d >= 0 else 0.
def rail(t):
    """Eye s, coin x, lean; look yaw (left +), pitch, roll."""
    s = float(dist(t)) - .16 * (np.sin(np.pi * np.clip((t - HIT) / .3, 0, 1)))
    x = keys(t, [(3.2, 0), (3.8, -.22), (4.6, .2), (5.6, -.2), (6.7, .22), (7.5, 0)])
    yaw = keys(t, [(4.0, 0), (4.5, 15), (4.85, 15), (5.25, 0), (5.6, -15), (5.95, -15), (6.35, 0), (6.7, 15), (7.05, 15), (7.5, 0)])
    pitch = keys(t, [(2.85, -14), (3.4, -13), (3.9, -21), (4.4, -12), (5.4, -12), (6.0, -19), (6.6, -10), (7.4, -12), (8.0, -3), (8.3, 1), (8.9, 0)]) + 3.5 * shake(t)
    roll = keys(t, [(3.2, 0), (3.7, 8), (4.3, -9), (4.9, -5), (5.5, 10), (6.1, 6), (6.6, -10), (7.2, -5), (7.6, 0)]) + 2.5 * shake(t)
    return s, x, yaw, pitch, roll
def tip(t): return keys(t, [(TIP, 0), (9.42, 42)])     # the rail section turns right about its right edge, degrees
def drop(t):
    """After the gate: coin x, z in the gate frame, coin tilt, look yaw, pitch, roll."""
    a = r_(float(tip(min(t, FREE)))); xc = 1.55 * np.clip((min(t, FREE) - 9.08) / (FREE - 9.08), 0, 1) ** 2; dx = xc - 1.3
    x = 1.3 + dx * np.cos(a) + .1 * np.sin(a); z = -dx * np.sin(a) + .1 * np.cos(a); e = max(0., t - FREE); x += 4.2 * e * np.exp(-e * .7); z -= 4 * e + 14 * e * e
    return x, z, np.degrees(a) + 62 * ss(FREE, SWAP + .1, t), keys(t, [(9.05, 0), (9.62, -62)]), keys(t, [(9.05, 0), (9.65, -56)]), keys(t, [(TIP, 0), (9.35, 24), (9.8, 6)])
# ---------------------------------------------------------------- the hopper above, 0 to 2.85 s
SLOT = 22.
def ramp(y): return 5.2 * np.clip(1 - np.asarray(y, float) / 19, 0, 2) ** 2
def top(t):
    y = 2.6 + 2.3 * ss(0, 2.4, t) + 16.9 * np.clip(t / 2.85, 0, 1) ** 4.5; return y, .5 * np.sin(t * 1.5) * (1 - ss(1.2, 2.4, t)), keys(t, [(0, 3), (1.0, -4), (2.2, 0)]), keys(t, [(0, -15), (.9, -12), (1.4, -9), (2.1, -6), (2.75, -12)]), keys(t, [(0, -5), (1.2, 4), (2.4, 0)])
# ---------------------------------------------------------------- the heap below, 10 s to the end
def heap(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); return .85 * np.sin(y / 3.6 + .5) + .45 * np.sin(x / 4.3 + y / 7.) + np.minimum(.030 * x * x, 5.5 + .06 * np.abs(x)) + np.minimum(.17 * np.clip(-9 - y, 0, None), 9) + np.minimum(.2 * np.clip(y - 40, 0, None), 9)
_Y = _int([(10.0, 3), (10.7, 9.5), (12.0, 8), (13.0, 7), (13.75, 0)], SWAP)
def slide(t):
    """Coin x, y, height above the heap, turn of the eye round the coin, look pitch, roll, distance behind, height above."""
    u = np.clip((t - SWAP) / (LAND - SWAP), 0, 1); up = 19 * (1 - u) * (1 + .55 * u); d = t - LAND
    if d > 0: up += .5 * abs(np.sin(d * 9)) * np.exp(-d / .16)
    x = keys(t, [(10.7, 0), (11.35, -1.7), (12.1, 1.7), (12.9, -.7), (13.6, 0)]); y = float(np.interp(t, _T, _Y))
    pitch = keys(t, [(10.0, -66), (10.72, -15), (11.2, -19), (11.8, -10), (12.4, -20), (13.1, -11), (13.7, -17), (14.5, -7)]) + (5 * np.exp(-d / .11) * np.cos(d * 32) if d > 0 else 0)
    roll = keys(t, [(10.0, 18), (10.7, 0), (11.05, -13), (11.75, 14), (12.55, -12), (13.3, 0), (13.9, 7), (14.6, 0)])
    k = ss(LIFT, 14.6, t); return x, y, up, 180 * ss(LIFT - .1, 14.4, t) - 8 * k, pitch, roll, D + 3.6 * k, UP + 2.5 * k
# ---------------------------------------------------------------- eyelids, dust
def lids(t):
    """0 shut .. 1 open"""
    o = keys(t, [(0, .46), (.20, .66), (.36, .50), (.70, 1.)]) if t < 1.5 else 1.
    o = o * (1 - ss(2.74, 2.84, t) * (1 - ss(2.86, 3.0, t)))                     # blink in the slot hides the first change of set
    o = o * (1 - ss(SWAP - .10, SWAP - .01, t) * (1 - ss(SWAP + .01, SWAP + .14, t)))
    o = o * (1 - .4 * ss(HIT - .03, HIT + .02, t) * (1 - ss(HIT + .05, HIT + .2, t))); return float(o * (1 - ss(14.98, 15.4, t)))
def air(t): return float(.35 + .5 * ss(LAND - .3, LAND, t))
