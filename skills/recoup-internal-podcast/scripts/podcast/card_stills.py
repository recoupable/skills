"""Card stills: one frame of every card in rendered chapters, tiled into review sheets (owner-approved format, 2026-12-15).

Reads each card's window from comp/chapters/<id>/index.html (data-start / data-duration), grabs a frame from
exports/<id>.mp4 once the card has settled (60% in, at least 3 s, 0.5 s before it leaves), and tiles them 2 across
at 960 px. Use it for every card review: before/after a template change, and as the QC pass for empty space.

Usage: python3 scripts/podcast/card_stills.py <project> <out-dir> [chNN ...]   (default: every rendered chapter)
Writes <out-dir>/<chNN>-<card>.jpg plus <out-dir>/sheet-NN.jpg (six cards per sheet). Needs ffmpeg.
"""
import glob, os, re, subprocess, sys

proj, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
ids = sys.argv[3:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(f'{proj}/exports/ch[0-9][0-9].mp4'))
shots = []
for cid in ids:
    page = open(f'{proj}/comp/chapters/{cid}/index.html').read()
    for k, s, d in re.findall(r'<section id="(k\d+)" class="card [^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page):
        s, d = float(s), float(d); at = s + min(d - 0.5, max(3.0, d * 0.6)); f = f'{out}/{cid}-{k}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{at:.2f}', '-i', f'{proj}/exports/{cid}.mp4',
                        '-frames:v', '1', '-vf', 'scale=960:-1', f], check=True)
        shots.append(f)
for n in range(0, len(shots), 6):
    group = shots[n:n + 6]
    if len(group) % 2:
        group = group + [group[-1]]                       # pad to pairs; the repeat is obvious on the sheet
    rows = len(group) // 2
    fc = ''.join(f'[{2 * r}][{2 * r + 1}]hstack[r{r}];' for r in range(rows)) + ''.join(f'[r{r}]' for r in range(rows)) + f'vstack={rows}' if rows > 1 \
        else '[0][1]hstack'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', g] for g in group), []), '-filter_complex', fc,
                    f'{out}/sheet-{n // 6 + 1:02d}.jpg'], check=True)
print(f'{len(shots)} cards -> {out}')
