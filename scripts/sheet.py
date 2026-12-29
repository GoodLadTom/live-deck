"""python _build/kit/scripts/sheet.py <folder of shots> [per sheet=2] [columns=1] [width=1760]: puts shots together for looking at. Two at 1760 wide is full enough to judge; six is not."""
import sys; from PIL import Image; from pathlib import Path
d = Path(sys.argv[1]); f = sorted(x for x in d.glob('[0-9]*.jpg')); n, cols, w = (int(sys.argv[i]) if len(sys.argv) > i else v for i, v in ((2, 2), (3, 1), (4, 1760)))
for k in range(0, len(f), n):
    im = [Image.open(x) for x in f[k:k + n]]; h = round(w * im[0].height / im[0].width); S = Image.new('RGB', (cols * w + (cols - 1) * 8, -(-len(im) // cols) * (h + 8) - 8), '#808080')
    for i, x in enumerate(im): S.paste(x.resize((w, h), Image.LANCZOS), ((i % cols) * (w + 8), i // cols * (h + 8)))
    S.save(d / f'sheet{k // n:02d}.jpg', quality=88); print(d / f'sheet{k // n:02d}.jpg', [x.stem for x in f[k:k + n]])
