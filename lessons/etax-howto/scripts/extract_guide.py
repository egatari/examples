"""Take the screen images out of the National Tax Agency's guide to the 確定申告書等作成コーナー.

    uv run --with pymupdf python scripts/extract_guide.py [out_dir]

Source (public, 公共データ利用規約 第1.0版): 国税庁「令和７年分 パソコンご利用ガイド 確定申告書等作成コーナー」
    https://www.nta.go.jp/taxes/shiraberu/shinkoku/kakutei/pdf/r07/sakukonatebiki/pc.pdf

For each screenshot on the pages in PAGES it writes:
  clean/pNN_k.png   the screenshot as embedded in the PDF (no marks: the guide draws its marks as vectors on top)
  marked/pNN_k.png  the same area rendered from the page, with the guide's pink dashed marks, at the screenshot's size
  marks.json        per image: page, placement rect (pt), pixel size, and the marks as [x, y, w, h] fractions of the image
The PDF's URL, fetch date and SHA-256 go into marks.json too. Only the agency's own screens of the 作成コーナー are
taken (no OS or other companies' dialogs, no symbol mark or character).
"""
import datetime
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

import pymupdf

URL = "https://www.nta.go.jp/taxes/shiraberu/shinkoku/kakutei/pdf/r07/sakukonatebiki/pc.pdf"
PAGES = [11, 12, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24, 25, 26, 28, 29, 30]   # 1-based pages of the guide
MARK = (0.98, 0.22, 0.87)   # the guide's pink dashed frame
MIN_W = 500                 # smaller images are icons, masks or shadows

out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "guide")
(out / "clean").mkdir(parents=True, exist_ok=True)
(out / "marked").mkdir(parents=True, exist_ok=True)
pdf = out / "pc.pdf"
if not pdf.exists():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    pdf.write_bytes(urllib.request.urlopen(req).read())
data = pdf.read_bytes()
doc = pymupdf.open(stream=data, filetype="pdf")


def overlap(a, b):
    i = a & b
    return 0 if i.is_empty else i.get_area() / min(a.get_area(), b.get_area())


def is_mark(d):
    """A pink dashed rectangle (the guide's leader lines are pink too, but drawn as lines)."""
    c = d.get("color")
    return bool(c) and all(abs(x - y) < 0.06 for x, y in zip(c, MARK)) and any(it[0] in ("re", "qu") for it in d["items"])


items = []
for pno in PAGES:
    page = doc[pno - 1]
    shots = []   # (rect, xref, w, h)
    for im in page.get_images(full=True):
        xref = im[0]
        info = doc.extract_image(xref)
        if info["width"] < MIN_W:
            continue
        for r in page.get_image_rects(xref):
            shots.append((r, xref, info["width"], info["height"]))
    # a screenshot and its frame or shadow share a place: keep the one with the most pixels
    kept = []
    for s in sorted(shots, key=lambda s: -s[2] * s[3]):
        if all(overlap(s[0], k[0]) < 0.8 for k in kept):
            kept.append(s)
    kept.sort(key=lambda s: (round(s[0].y0), s[0].x0))
    marks = [d["rect"] for d in page.get_drawings() if is_mark(d)]
    for k, (r, xref, w, h) in enumerate(kept):
        name = f"p{pno:02d}_{k}.png"
        pix = pymupdf.Pixmap(doc, xref)
        if pix.alpha or pix.n > 3:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        pix.save(out / "clean" / name)
        page.get_pixmap(clip=r, matrix=pymupdf.Matrix(w / r.width, h / r.height)).save(out / "marked" / name)
        inside = [m for m in marks if overlap(m, r) > 0.5]
        items.append({
            "file": name, "page": pno, "rect_pt": [round(v, 1) for v in r], "size_px": [w, h],
            "marks": [[round((m.x0 - r.x0) / r.width, 4), round((m.y0 - r.y0) / r.height, 4),
                       round(m.width / r.width, 4), round(m.height / r.height, 4)] for m in inside],
        })

meta = {"source": URL, "fetched": datetime.date.today().isoformat(),
        "sha256": hashlib.sha256(data).hexdigest(), "title": "令和７年分 パソコンご利用ガイド 確定申告書等作成コーナー（国税庁）",
        "images": items}
(out / "marks.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(items), "images ->", out)
