"""Crop the guide's unmarked screens (guide/clean, made by extract_guide.py) for the slides: figs/<name>.png.

    uv run --with pillow python scripts/crop_figs.py

Each crop is (source image, left, top, right, bottom) in the source's pixels. Cropping and reducing to 256 colours
are the only changes (「加工」 in the source line).
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
CROPS = {
    "top":      ("p11_0", 0, 330, 700, 660),
    "method":   ("p12_0", 0, 150, 1021, 700),
    "income-select": ("p20_0", 0, 300, 710, 710),
    "income":   ("p21_0", 0, 0, 1074, 520),
    "deduction": ("p22_1", 0, 0, 982, 414),
    "result":   ("p23_0", 0, 0, 916, 300),
    "refund":   ("p24_0", 0, 20, 1034, 660),
    "review":   ("p28_0", 0, 480, 1028, 921),
    "send":     ("p29_1", 0, 0, 901, 239),
}
(HERE / "figs").mkdir(exist_ok=True)
for name, (src, l, t, r, b) in CROPS.items():
    im = Image.open(HERE / "guide" / "clean" / f"{src}.png").convert("RGB").crop((l, t, r, b))
    im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(HERE / "figs" / f"{name}.png", optimize=True)
    print(f"figs/{name}.png", im.size)
