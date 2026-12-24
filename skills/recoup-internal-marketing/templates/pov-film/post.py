"""python3 post.py RAWDIR OUTDIR : glare, eyelids, floating dust, vignette, grain, opening title. numpy + pillow."""
import sys, os, glob, perf as P
from multiprocessing import Pool
try: import numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError: sys.exit('needs numpy and pillow: pip3 install numpy pillow')
W, H = 1080, 1920; y, x = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
g = np.random.default_rng(5); MOTE = g.uniform(-1, 1, (70, 3)); MS = g.uniform(.3, 1, 70)
def title(t):
    a = float(P.ss(.25, .55, t) * (1 - P.ss(P.TITLE_END, P.TITLE_END + .3, t)))
    if a <= 0: return None
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); f1, f2 = (ImageFont.truetype('assets/Nunito.ttf', s) for s in (50, 92))
    for f in (f1, f2): f.set_variation_by_axes([800])
    k = 930 / d.textlength(P.TITLE[1], font=f2)            # a long title shrinks to keep its side margins
    if k < 1: f2 = ImageFont.truetype('assets/Nunito.ttf', int(92 * k)); f2.set_variation_by_axes([800])
    d.text((W / 2, 300), P.TITLE[0], font=f1, fill=255, anchor='mm'); d.text((W / 2, 385), P.TITLE[1], font=f2, fill=255, anchor='mm'); return im, a
def one(a):
    src, dst = a; f = int(os.path.basename(src)[2:6]); t = f / P.FPS; im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS); c = np.asarray(im, np.float32) / 255; lin = c ** 2.2
    hi = np.clip(lin - .55, 0, None) * 1.6; sm = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR); gl = sum(k * np.asarray(sm.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32) / 255 for r, k in ((4, .30), (16, .28), (45, .30))); lin = lin + gl
    amt = P.air(t)
    for (mx, my, mz), s in zip(MOTE, MS):                 # specks drift, faster ones are nearer
        z = .3 + .7 * abs(mz); u = ((mx + .10 * t * (1 + mz) + 1) % 2 - 1) / z * .8; v = ((my + .05 * np.sin(t + mx * 9) - .06 * t + 1) % 2 - 1) / z * .8; px, py = int(W / 2 * (1 + u)), int(H / 2 * (1 + v)); r = 1.3 + 2.0 * s / z ** 1.2; R = int(r * 3) + 1
        if R < px < W - R and R < py < H - R: k = np.exp(-((x[py - R:py + R, px - R:px + R] - px) ** 2 + (y[py - R:py + R, px - R:px + R] - py) ** 2) / (r * r)); lin[py - R:py + R, px - R:px + R] += (k * amt * .13 * (.6 + .4 * np.sin(3 * t + mx * 20)))[..., None] * np.array([1, .75, .5], np.float32)
    lin *= (1 - .42 * np.clip(X * X * .55 + Y * Y * .75, 0, 1.3) ** 1.3)[..., None]; o = P.lids(t)
    if o < 1:                                            # lids: two soft arcs, a warm edge where light leaks through skin
        e = o * 1.25; arc = e * (1 - .30 * X * X); d = arc - np.abs(Y + .05 * (1 - o)); m = np.clip(d / (.05 + .10 * o) + .0, 0, 1); m = m * m * (3 - 2 * m) * min(1., o * 9); lin = lin * m[..., None] * (1 + .5 * (1 - o))
    c = np.clip(lin, 0, 1) ** (1 / 2.2); n = np.random.default_rng(f).normal(size=(H, W)).astype(np.float32); c = c + (n * .016 * (1 - .5 * c.mean(-1)))[..., None]; q = title(t)
    if q: m, al = q; sh = np.asarray(m.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255 * al; m = np.asarray(m, np.float32) / 255 * al; c = c * (1 - .65 * np.clip(sh * 1.5, 0, 1))[..., None]; c = c * (1 - m[..., None]) + m[..., None] * np.array([1, .98, .94], np.float32)
    Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)).save(dst, compress_level=1)
if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True); L = [(p, f'{sys.argv[2]}/{os.path.basename(p)}') for p in sorted(glob.glob(sys.argv[1] + '/f_*.png'))]
    with Pool(8) as p: list(p.imap(one, L, 4))
    print('post', len(L))
