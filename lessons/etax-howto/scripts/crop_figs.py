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
    "card-qr":  ("p15_1", 0, 0, 1340, 380),     # the heading and steps only: the app and its character below are left out
    "card-reader": ("p16_0", 0, 0, 843, 535),
    "payment":  ("p25_0", 0, 0, 920, 960),
    "mynumber": ("p26_1", 0, 0, 914, 423),
}
# The guide's sample telephone number is blanked out (the boxes are filled with white)
BLANK = {"p26_0": [(441, 359, 577, 392), (591, 359, 727, 392), (740, 359, 877, 392)]}
CROPS["basic"] = ("p26_0", 0, 0, 904, 653)
(HERE / "figs").mkdir(exist_ok=True)
for name, (src, l, t, r, b) in CROPS.items():
    im = Image.open(HERE / "guide" / "clean" / f"{src}.png").convert("RGB")
    for box in BLANK.get(src, []):
        im.paste((255, 255, 255), box)
    im = im.crop((l, t, r, b))
    im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(HERE / "figs" / f"{name}.png", optimize=True)
    print(f"figs/{name}.png", im.size)

# The confirmation of the registered address: the top of the screen and its buttons, stacked (the guide cuts the middle)
top = Image.open(HERE / "guide" / "clean" / "p17_0.png").convert("RGB").crop((0, 0, 1027, 610))
bottom = Image.open(HERE / "guide" / "clean" / "p17_1.png").convert("RGB")
im = Image.new("RGB", (1027, 610 + bottom.height), "white")
im.paste(top, (0, 0))
im.paste(bottom, (0, 610))
im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(HERE / "figs" / "address.png", optimize=True)
print("figs/address.png", im.size)
