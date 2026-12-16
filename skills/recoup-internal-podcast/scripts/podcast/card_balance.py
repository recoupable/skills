"""Card balance: measure, from the card stills, whether each quote card is vertically centred (owner rule, 2026-12-15:
the quote text sits midway between the quote mark and the waveform, and the space under the waveform and name equals
the space above the speaker label).

Reads the chNN-kN.jpg stills card_stills.py writes, finds the ink on each quote card (the sky quote mark, the dark
quote text, the pale waveform, the white card edge) and prints, in 1080p pixels:
  above  quote mark bottom -> first text line      below  last text line -> waveform top
  top    card top -> speaker label                 bottom waveform/name bottom -> card bottom
A card fails when above and below differ by more than 24 px, or top and bottom by more than 24 px.

Usage: python3 scripts/podcast/card_balance.py <stills-dir>     exit 1 when any card fails. Needs Pillow.
"""
import glob, os, sys
from PIL import Image

TOL = 24


def rows(img, x0, x1, y0, y1, test):
    px = img.load()
    return [y for y in range(y0, y1) if sum(test(px[x, y]) for x in range(x0, x1, 2)) >= 2]


def measure(path):
    img = Image.open(path).convert('RGB'); img = img.resize((1920, img.height * 1920 // img.width)); W, H = img.size; px = img.load()
    dark = lambda p: p[0] < 90 and p[1] < 90 and p[2] < 110 and abs(p[0] - p[1]) < 40       # ink text
    sky = lambda p: p[2] > 150 and p[0] < 60 and 90 < p[1] < 160                          # quote mark, label chip
    pale = lambda p: 170 < p[0] < 225 and p[2] > 225 and p[2] - p[0] > 20                 # waveform bars
    white = lambda p: min(p) >= 251
    x0, x1 = 150, 1300                                                                    # left of the camera tiles
    mark = rows(img, x0, 500, 200, 900, sky)
    if not mark:
        return None
    text = [y for y in rows(img, x0, x1, mark[0], 1000, dark) if y > mark[-1]]
    wave = [y for y in rows(img, x0, x1 - 300, 300, 1000, pale) if text and y > text[-1]]
    if not text or not wave:
        return None
    w = wave[0]
    while w + 1 in wave or w + 2 in wave:                                                  # the waveform block only, not the shadow under the card
        w += 1 if w + 1 in wave else 2
    wave = [y for y in wave if y <= w]
    m_end = max(y for y in mark if y < text[0])
    m_start = m_end
    while m_start - 1 in mark:
        m_start -= 1
    if m_end - m_start < 40:                                                              # no quote mark: not a quote card
        return None
    chip = [y for y in mark if y < m_start - 10]
    top = next(y for y in range(120, H) if white(px[600, y]))
    left = next(x for x in range(0, 600) if white(px[x, top + 20])); col = left + 12
    bot = next(y for y in range(wave[-1] + 5, H) if not white(px[col, y]))
    label = chip[0] if chip else m_start
    return dict(above=text[0] - m_end, below=wave[0] - text[-1], top=label - top, bottom=bot - wave[-1])


bad = 0
for f in sorted(glob.glob(os.path.join(sys.argv[1], 'ch*-k*.jpg'))):
    m = measure(f)
    if not m:
        continue
    fail = abs(m['above'] - m['below']) > TOL or abs(m['top'] - m['bottom']) > TOL; bad += fail
    print(f"{'FAIL' if fail else 'ok  '} {os.path.basename(f):14s} above {m['above']:4d}  below {m['below']:4d}   top {m['top']:4d}  bottom {m['bottom']:4d}")
print(f'{bad} quote cards off balance')
sys.exit(1 if bad else 0)
