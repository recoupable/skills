# Contact sheet. python3 sheet.py out.jpg <video.mp4 N | png files...>   (runs in the sandbox)
import sys, subprocess, tempfile, glob, os, json
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; args = sys.argv[2:]; H = 560; cols = 8
tiles = []
if args[0].endswith('.mp4'):
    n = int(args[1]); dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', args[0]]).decode())
    d = tempfile.mkdtemp()
    for i in range(n):
        t = dur * (i + 0.5) / n; p = f'{d}/{i:02d}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', args[0], '-frames:v', '1', p], check=True)
        tiles.append((f'{t:.1f}s', Image.open(p).convert('RGB')))
else:
    for f in sorted(args): tiles.append((os.path.basename(f)[5:-4] + 's', Image.open(f).convert('RGB')))
tiles = [(l, im.resize((int(im.width * H / im.height), H))) for l, im in tiles]
w = tiles[0][1].width; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (w + 6), rows * (H + 6)), (40, 40, 40)); d = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('/work/run/comp/assets/Nunito.ttf', 22)
except Exception: font = None
for i, (lab, t) in enumerate(tiles):
    x, y = (i % cols) * (w + 6), (i // cols) * (H + 6); sheet.paste(t, (x, y))
    d.rectangle((x, y, x + 78, y + 28), fill=(0, 0, 0)); d.text((x + 6, y + 3), lab, fill=(255, 220, 0), font=font)
sheet.save(out, quality=86); print('sheet', out, sheet.size)
