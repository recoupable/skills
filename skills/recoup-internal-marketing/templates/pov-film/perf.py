"""One performance for picture and sound: times, camera path, eyelids. numpy only. Worked example: the record needle.
Every film must define FPS, NF, END, TITLE, lids(t) and air(t); scene.py, post.py, audio.py and gen/ read them.
The rest belongs to this film. Groove units: half width = 1."""
import numpy as np
FPS, NF, END = 30, 465, 15.5
TITLE = ('The world through the eyes of', 'a record needle')
TOUCH, MUSIC, HIT, LEAP, LAND, LIFT = 2.85, 4.2, 8.2, 8.62, 10.7, 13.7          # LEAP: we hang in front of the dust before going over
BEAT, PITCH, R, LEAD = .5, 3.0, 260., 1.45          # groove spacing, arc radius of the world, tip ahead of the eye
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def keys(t, K):                                       # smooth steps between keys
    o = np.full(np.shape(t), float(K[0][1])) if np.ndim(t) else float(K[0][1])
    for (a, u), (b, v) in zip(K, K[1:]): o = o + (v - u) * ss(a, b, t)
    return o
_T = np.arange(0, END + 3, 1 / 480)
_V = keys(_T, [(2.85, 2.5), (4.2, 10.5), (8.13, 10.5), (8.27, .9), (8.55, .9), (8.98, 4.4), (10.3, 4.4), (10.75, 11.), (13.7, 11.), (15.1, 7.)]) * (_T >= TOUCH)
_S = np.concatenate([[0], np.cumsum(_V[1:] + _V[:-1]) / 960])
def dist(t): return np.interp(t, _T, _S)
BEATS = np.arange(MUSIC, END + 5, BEAT); BEATS = BEATS[(BEATS < HIT - .01) | (BEATS > LAND - .01)]; BP = np.where(BEATS < _T[-1], dist(BEATS), _S[-1] + (BEATS - _T[-1]) * 8.)
def _burst(s, pos, amp, lam, dec):
    o = np.zeros_like(s)
    for p in pos: d = s - p; o += np.where(d > 0, amp * np.exp(-np.maximum(d, 0) / dec) * np.sin(2 * np.pi * d / lam) * np.minimum(1, np.maximum(d, 0) / .15), 0)
    return o
def center(s, n=0):
    """Sideways path of groove n at distance s: kick and bass."""
    s = np.asarray(s, float) - (0 if n in (0, 1) else 1.7 * n); g = ss(BP[0] - 1, BP[0] + 1, s)
    return _burst(s, BP, .36, 3.6, 1.7) + g * .10 * np.sin(2 * np.pi * s / 8.3 + .8 * np.sin(s / 19.)) + .02 * np.sin(s / 2.1 + n)
def ripple(s, n, side):
    """Fine cut of one wall: hats, snare, pluck (panned)."""
    s = np.asarray(s, float) - (0 if n in (0, 1) else 1.7 * n); half = (BP[:-1] + BP[1:]) / 2
    o = _burst(s, half + .05, .050, .34, .55) + _burst(s, BP[1::2], .085, .52, .9) + _burst(s, BP[1::2], .05, .37, .8)
    q = np.concatenate([BP[:-1] + (BP[1:] - BP[:-1]) * f for f in ((.25,) if side < 0 else (.75,))])
    return o + _burst(s, q, .055, .8, .9) + .006 * np.sin(s * 9.1 + side) * np.sin(s * 2.3)
def world(s, x, z):                                   # groove space to world space: the record curves to the left
    a = np.asarray(s, float) / R; r = R + np.asarray(x, float); return np.stack(np.broadcast_arrays(-R + r * np.cos(a), r * np.sin(a), z), -1)
def ride(t):
    """Camera moves inside the two rides: extra x, z, yaw, pitch, roll."""
    x = keys(t, [(5.7, 0), (6.6, .95), (6.95, .95), (7.8, 0), (10.85, 0), (11.3, -.5), (11.95, .5), (12.5, 0)])
    z = keys(t, [(4.2, 0), (5.0, -.40), (5.65, -.40), (6.6, 1.0), (6.95, 1.0), (7.85, 0), (10.85, 0), (11.3, .22), (11.62, -.05), (11.95, .22), (12.4, -.40), (12.9, -.36), (13.6, 0)])
    yaw = keys(t, [(5.7, 0), (6.6, 11), (6.95, 11), (7.8, 0), (10.85, 0), (11.3, -9), (11.95, 9), (12.5, 0)])
    pitch = keys(t, [(4.2, 0), (5.0, 9), (5.65, 9), (6.6, -11), (6.95, -10), (7.8, 0), (12.0, 0), (12.4, 9), (12.9, 9), (13.6, 0)])
    roll = keys(t, [(5.6, 0), (6.25, -13), (6.95, -5), (7.4, 9), (7.9, 0), (10.85, 0), (11.3, 15), (11.95, -15), (12.5, 0)])
    return x, z, yaw, pitch, roll
def micro(t):
    """s, x, z, yaw(left +), pitch, roll (degrees) of the eye."""
    s = float(dist(t)); g = 1 - ss(HIT - .02, HIT + .2, t) * (1 - ss(LAND - .15, LAND, t)) - ss(LIFT, LIFT + .5, t)
    side = float(ss(LEAP + .1, LAND - .1, t)); n = 0 if t < (HIT + LAND) / 2 else 1
    c0, c1 = float(center(s + .5, 0)), float(center(s + .5, 1)); x = PITCH * side + .75 * g * (c0 if n == 0 else c1)
    u = np.clip((t - LEAP) / (LAND - LEAP), 0, 1); z = .36 + 2.4 * (4 * u * (1 - u)) ** .85
    z += 9.5 * ss(LIFT, 15.6, t) ** 1.2
    for k in (TOUCH, LAND): d = t - k; z -= (.16 * np.exp(-d / .11) * np.cos(d * 26) if d >= 0 else 0)
    ahead = float(np.mean(center(s + np.linspace(2, 5, 9), n))) * g
    yaw = -np.degrees(np.arctan2(ahead - .75 * g * float(center(s + .5, n)), 5.)) * .8 - 9 * np.sin(np.pi * u) * (t > HIT)
    pitch = keys(t, [(2.85, -20), (3.7, -21), (7.6, -21), (8.05, -13), (8.6, -9), (9.0, -12), (9.7, -27), (10.25, -28), (10.7, -21), (13.7, -21), (15.1, -34)])
    kick = sum(np.exp(-(t - b) / .09) for b in BEATS if 0 <= t - b < .6 and (b < HIT - .01 or LAND - .01 <= b < LIFT - .01))
    pitch += -1.1 * kick + (7 * np.exp(-(t - HIT) / .12) * np.cos((t - HIT) * 30) if t >= HIT else 0)
    roll = -5 * float(center(s + .8, n)) / .3 * g * .6 + 9 * np.sin(np.pi * u) * (t > HIT) + 4 * ss(LIFT, 15.3, t)
    rx, rz, ry, rp, rr = ride(t); x += rx; z += rz; yaw += ry; pitch += rp; roll += rr
    return s, x, z, yaw, pitch, roll
def macro(t):
    """Above the record, mm. Eye position (radius, along, height), yaw to the spindle (left +), pitch, roll."""
    d = ss(1.35, 2.95, t) ** 1.35; return 118. - 3 * ss(0, 2, t), -34 + 30 * ss(0, 2.85, t), 47 - 38.6 * d + .5 * np.sin(t * 3.1) * (1 - d), keys(t, [(0, 74), (.9, 70), (2.3, 6)]), keys(t, [(0, -24), (1.2, -27), (2.2, -30), (2.85, -14)]), keys(t, [(0, 5), (2.4, 0)])
def lids(t):
    """0 shut .. 1 open"""
    o = keys(t, [(-.12, 0), (.22, .55), (.36, .42), (.65, 1.)]) if t < 1.5 else 1.
    o = o * (1 - ss(2.74, 2.84, t) * (1 - ss(2.86, 3.0, t)))                     # blink on contact hides the change of scale
    o = o * (1 - .45 * ss(HIT - .03, HIT + .02, t) * (1 - ss(HIT + .05, HIT + .2, t))); return float(o * (1 - ss(14.75, 15.3, t)))
def air(t):
    """How much floating dust catches the light: 0 none .. 1 full, stronger when the eye leaves the surface."""
    a = float(np.clip(ss(HIT, HIT + .3, t) - ss(LAND - .3, LAND, t) + ss(LIFT + .1, LIFT + .6, t), 0, 1)); return .30 + .7 * a if t > TOUCH else .5
