"""Figures for the field-mapping slides (m-fieldmap).

1. figs/gensen.png: the top of a 給与所得の源泉徴収票, drawn from the values of
   記載例１ in NTA's 「令和７年分 給与所得の源泉徴収票等の法定調書の作成と提出の手引」
   (fictional values). The layout is simplified; names are A さん / B 商事 and no
   個人番号 or address is drawn.
2. figs/kyuyo-input-1.png, -2.png: the 年末調整済みの源泉徴収票の入力 screen from the
   e-Tax FAQ PDF (01_1.pdf), cut into the input fields only. The FAQ's own
   A–G circles are painted over and its inset of the form on the right is left
   out (m-fieldmap draws its own numbers).
3. data/fieldmap.json: the box pairs for both slides, as fractions of each image.

Run from the lesson folder:  uv run --with pillow python scripts/make_fieldmap_figs.py
The source PNG is in guide/ (not in git); see guide/r07-extra/README.md.
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent.parent
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_B = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
SRC = HERE / "guide/r07-extra/kyuyo-input/kyuyo-nencho-input.png"

INK, LINE, LABEL = (17, 17, 17), (60, 60, 60), (70, 70, 70)


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def fit_text(d, box, text, size, *, bold=False, align="center", fill=INK):
    """Draw text inside box (x0, y0, x1, y1), shrinking until every line fits."""
    x0, y0, x1, y1 = box
    lines = text.split("\n")
    while True:
        f = font(size, bold)
        widths = [d.textlength(s, font=f) for s in lines]
        if max(widths) <= (x1 - x0) - 16 or size <= 14:
            break
        size -= 1
    lh = size * 1.25
    top = (y0 + y1) / 2 - lh * len(lines) / 2
    for i, (s, w) in enumerate(zip(lines, widths)):
        if align == "right":
            x = x1 - 12 - w
        else:
            x = (x0 + x1) / 2 - w / 2
        d.text((x, top + i * lh + (lh - size) / 2), s, font=f, fill=fill)
    return size


# --- 1. 源泉徴収票 ----------------------------------------------------------

# 記載例１ (令和７年分の手引 第２, p.10). Read again against the image before use.
VALUES = {
    "支払金額": "8,970,000",
    "給与所得控除後の金額": "6,973,000",
    "所得控除の額の合計額": "3,033,127",
    "源泉徴収税額": "224,900",
    "配偶者の有無": "○",
    "配偶者（特別）控除の額": "380,000",
    "扶養_その他": "1",
    "16歳未満": "1",
    "社会保険料等の金額": "1,533,327",
    "生命保険料の控除額": "115,000",
    "地震保険料の控除額": "44,800",
    "住宅借入金等特別控除の額": "140,000",
}

W, H = 1200, 600


def draw_gensen():
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    fit_text(d, (0, 14, W, 66), "令和７年分　給与所得の源泉徴収票", 34, bold=True)
    fit_text(d, (W - 330, 22, W - 20, 62), "（架空の記入例）", 22, fill=LABEL)

    def cell(x0, y0, x1, y1):
        d.rectangle((x0, y0, x1, y1), outline=LINE, width=2)

    # 支払を受ける者
    cell(20, 80, 1180, 132)
    fit_text(d, (20, 80, 230, 132), "支払を受ける者", 22, fill=LABEL)
    d.line((230, 80, 230, 132), fill=LINE, width=2)
    fit_text(d, (230, 80, 700, 132), "A さん", 28, align="center")

    boxes = {}

    def field(key, x0, x1, yh0, yh1, yv1, label, value, lsize=22):
        cell(x0, yh0, x1, yh1)
        cell(x0, yh1, x1, yv1)
        fit_text(d, (x0, yh0, x1, yh1), label, lsize, fill=LABEL)
        if value:
            fit_text(d, (x0, yh1, x1, yv1), value, 34, align="right")
        boxes[key] = (x0, yh0, x1, yv1)

    # row 2
    field("種別", 20, 190, 146, 196, 256, "種別", "")
    fit_text(d, (20, 196, 190, 256), "給与・賞与", 26)
    field("支払金額", 190, 440, 146, 196, 256, "支払金額", VALUES["支払金額"])
    field("控除後", 440, 690, 146, 196, 256, "給与所得控除後の金額", VALUES["給与所得控除後の金額"])
    field("合計", 690, 940, 146, 196, 256, "所得控除の額の合計額", VALUES["所得控除の額の合計額"])
    field("源泉徴収税額", 940, 1180, 146, 196, 256, "源泉徴収税額", VALUES["源泉徴収税額"])

    # row 3: 配偶者・扶養
    field("配偶者の有無", 20, 190, 270, 340, 400, "控除対象配偶者\nの有無", "", lsize=20)
    fit_text(d, (20, 340, 190, 400), "有　○", 30)
    field("配偶者控除", 190, 440, 270, 340, 400, "配偶者（特別）\n控除の額", VALUES["配偶者（特別）控除の額"], lsize=21)
    cell(440, 270, 940, 305)
    fit_text(d, (440, 270, 940, 305), "控除対象扶養親族の数", 21, fill=LABEL)
    for i, (lab, v) in enumerate([("特定", ""), ("老人", ""), ("その他", VALUES["扶養_その他"])]):
        x0 = 440 + i * 500 // 3
        x1 = 440 + (i + 1) * 500 // 3
        cell(x0, 305, x1, 340)
        fit_text(d, (x0, 305, x1, 340), lab, 20, fill=LABEL)
        cell(x0, 340, x1, 400)
        if v:
            fit_text(d, (x0, 340, x1, 400), v + " 人", 32, align="right")
    boxes["扶養"] = (440, 270, 940, 400)
    field("16歳未満", 940, 1180, 270, 340, 400, "16歳未満\n扶養親族の数", VALUES["16歳未満"] + " 人", lsize=20)

    # row 4
    field("社保", 20, 315, 414, 464, 524, "社会保険料等の金額", VALUES["社会保険料等の金額"])
    field("生命", 315, 610, 414, 464, 524, "生命保険料の控除額", VALUES["生命保険料の控除額"])
    field("地震", 610, 905, 414, 464, 524, "地震保険料の控除額", VALUES["地震保険料の控除額"])
    field("住宅", 905, 1180, 414, 464, 524, "住宅借入金等特別控除の額", VALUES["住宅借入金等特別控除の額"], lsize=21)

    # 支払者
    cell(20, 540, 1180, 588)
    fit_text(d, (20, 540, 230, 588), "支払者", 22, fill=LABEL)
    d.line((230, 540, 230, 588), fill=LINE, width=2)
    fit_text(d, (230, 540, 700, 588), "B 商事", 26)

    im.save(HERE / "figs/gensen.png", optimize=True)
    return boxes


# --- 2. 入力の画面 ----------------------------------------------------------

CROP_W = 540
HEADER = (0, 78)  # the green bar and the screen title
CIRCLES = {"A": 203, "B": 303, "C": 520, "D": 681, "E": 851, "F": 1287, "G": 1722}
# source y ranges stacked under the header, per figure
SEGMENTS = {
    "kyuyo-input-1": [(182, 795)],
    "kyuyo-input-2": [(828, 942), (1266, 1372), (1701, 1806)],
}
# input fields in source pixels (x0, y0, x1, y1): label + input
TO = {
    "A": (30, 186, 266, 270),
    "B": (30, 286, 266, 392),
    "C": (30, 503, 532, 650),
    "D": (30, 664, 382, 786),
    "E": (30, 834, 266, 940),
    "F": (30, 1270, 382, 1368),
    "G": (30, 1705, 382, 1802),
}


def crop_screens():
    src = Image.open(SRC).convert("RGB")
    d = ImageDraw.Draw(src)
    for y in CIRCLES.values():
        d.ellipse((50 - 20, y - 20, 50 + 20, y + 20), fill="white")
    out = {}
    for name, segs in SEGMENTS.items():
        h = HEADER[1] + sum(b - a for a, b in segs)
        im = Image.new("RGB", (CROP_W, h), "white")
        im.paste(src.crop((0, 0, CROP_W, HEADER[1])), (0, 0))
        y = HEADER[1]
        offsets = []
        dd = ImageDraw.Draw(im)
        for i, (a, b) in enumerate(segs):
            im.paste(src.crop((0, a, CROP_W, b)), (0, y))
            if i:
                dd.line((20, y, CROP_W - 20, y), fill=(200, 200, 200), width=2)
            offsets.append((a, b, y))
            y += b - a
        im.save(HERE / f"figs/{name}.png", optimize=True)

        def to_frac(r, offsets=offsets, size=im.size):
            x0, y0, x1, y1 = r
            for a, b, oy in offsets:
                if a <= y0 and y1 <= b:
                    return [round(x0 / size[0], 4), round((y0 - a + oy) / size[1], 4),
                            round((x1 - x0) / size[0], 4), round((y1 - y0) / size[1], 4)]
            raise ValueError(r)

        out[name] = (im.size, to_frac)
    return out


def main():
    boxes = draw_gensen()

    def frac(r):
        x0, y0, x1, y1 = r
        p = 4
        return [round((x0 - p) / W, 4), round((y0 - p) / H, 4),
                round((x1 - x0 + 2 * p) / W, 4), round((y1 - y0 + 2 * p) / H, 4)]

    screens = crop_screens()
    s1, s2 = screens["kyuyo-input-1"][1], screens["kyuyo-input-2"][1]
    pairs1 = [
        {"from": frac(boxes["支払金額"]), "to": s1(TO["A"]), "text": "支払金額 → 支払金額"},
        {"from": frac(boxes["源泉徴収税額"]), "to": s1(TO["B"]), "text": "源泉徴収税額 → 源泉徴収税額"},
        {"from": frac((20, 270, 440, 400)), "to": s1(TO["C"]),
         "text": "配偶者の欄 → どちらかが書いてあれば「記載あり」"},
        {"from": frac(boxes["扶養"]), "to": s1(TO["D"]),
         "text": "扶養親族の数 → 書いてあれば「記載あり」"},
    ]
    pairs2 = [
        {"from": frac(boxes["社保"]), "to": s2(TO["E"]), "text": "社会保険料等の金額 → 社会保険料等の金額"},
        {"from": frac(boxes["生命"]), "to": s2(TO["F"]), "text": "生命保険料の控除額 → 書いてあれば「記載あり」"},
        {"from": frac(boxes["地震"]), "to": s2(TO["G"]), "text": "地震保険料の控除額 → 書いてあれば「記載あり」"},
    ]
    sizes = {k: v[0] for k, v in screens.items()}
    data = {
        "gensen": {"src": "figs/gensen.png", "width": W, "height": H},
        "screens": {k: {"src": f"figs/{k}.png", "width": s[0], "height": s[1]} for k, s in sizes.items()},
        "slide1": {"labels": ["源泉徴収票", "入力の画面"], "pairs": pairs1},
        "slide2": {"labels": ["源泉徴収票", "入力の画面"], "pairs": pairs2},
    }
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data/fieldmap.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    # one file per slide, for {{JSON:fieldmap-1.json}} in deck.html
    for i in (1, 2):
        (HERE / f"data/fieldmap-{i}.json").write_text(
            json.dumps(data[f"slide{i}"], ensure_ascii=False) + "\n")
    print(json.dumps(sizes))


if __name__ == "__main__":
    main()
