#!/usr/bin/env python3
"""Cut the figures from the scan: artwork/figure-ID.jpg, each without its printed caption (the edition sets its own),
as baseline RGB JPEG (Kindle readers want baseline). A drawing has its paper whitened and its lines darkened; a
photograph keeps its greys. A figure printed sideways is turned upright; two figures beside one caption (4 and 5,
6 and 7) are set side by side as printed; Fig. 23, drawn over four pages, is four images (23a-d).

    python3 scripts/figures.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crops  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LONGEST = 1800          # pixels on the longer side, at most

# figure -> (kind, [(PDF page, box in the scan's pixels), ...], quarter turns clockwise, boxes to whiten), each box
# checked on the page; a box is trimmed to its ink
FIGURES = {
    "1": ("line", [(115, (50, 140, 2240, 3334))], 0, []),
    "2": ("line", [(146, (680, 530, 1930, 2020))], 0, []),
    "3": ("line", [(146, (600, 2330, 2010, 3310))], 0, []),
    "4-5": ("line", [(150, (280, 1770, 1070, 2770)), (150, (1310, 730, 2370, 2770))], 0, []),
    "6-7": ("line", [(151, (40, 730, 1260, 2690)), (151, (1290, 1630, 2310, 2690))], 0, []),
    "8": ("line", [(152, (440, 890, 1910, 2295))], 0, []),
    "9": ("line", [(153, (180, 1070, 2120, 2245))], 0, []),
    "10": ("photo", [(188, (830, 1550, 1800, 2295))], 0, []),
    "11": ("photo", [(445, (140, 100, 2055, 3585))], 1, []),
    "12": ("photo", [(446, (205, 1005, 2230, 2595))], 0, []),
    "13": ("photo", [(447, (0, 230, 2430, 3630))], 1, []),
    "14-16": ("line", [(450, (390, 710, 2170, 2730))], 0, []),
    "17": ("photo", [(453, (140, 70, 2480, 3120))], 0, []),
    "18": ("photo", [(514, (730, 1105, 1880, 2695))], 0, []),
    "19": ("photo", [(522, (75, 370, 2290, 3460))], 1, []),
    "20": ("line", [(524, (760, 1460, 1750, 1900))], 0, []),
    "21": ("photo", [(527, (355, 740, 1980, 3055))], 0, []),
    "22": ("photo", [(532, (130, 130, 2495, 3395))], 0, []),
    "23a": ("line", [(537, (25, 240, 2460, 3710))], 1, [(537, (2190, 1340, 2370, 2860))]),
    "23b": ("line", [(538, (90, 270, 2440, 3305))], 0, []),
    "23c": ("line", [(539, (160, 290, 2290, 3270))], 0, []),
    "23d": ("line", [(540, (470, 290, 2240, 3335))], 1, []),
    "24": ("photo", [(553, (475, 930, 1890, 2780))], 0, []),
    "25": ("line", [(629, (390, 1050, 1910, 2510))], 0, []),
}


def trim(im, kind):
    """The box cut to its ink, with a margin."""
    ink = im.point(lambda v: 255 if v < (150 if kind == "line" else 200) else 0)
    bb = ink.getbbox()
    if not bb:
        return im
    m = 12
    return im.crop((max(0, bb[0] - m), max(0, bb[1] - m), min(im.width, bb[2] + m), min(im.height, bb[3] + m)))


def cut(kind, pdf, box, erase):
    page = crops.page_image(pdf).convert("L")
    for q, (x0, y0, x1, y1) in erase:
        if q == pdf:
            page.paste(255, (x0, y0, x1, y1))
    return trim(page.crop(box), kind)


def main():
    out_dir = ROOT / "artwork"
    out_dir.mkdir(exist_ok=True)
    for fid, (kind, boxes, turns, erase) in FIGURES.items():
        parts = [cut(kind, pdf, box, erase) for pdf, box in boxes]
        if len(parts) == 1:
            im = parts[0]
        else:       # side by side, their feet on one line, as printed
            gap = 80
            w = sum(p.width for p in parts) + gap * (len(parts) - 1)
            h = max(p.height for p in parts)
            im = Image.new("L", (w, h), 255)
            x = 0
            for p in parts:
                im.paste(p, (x, h - p.height))
                x += p.width + gap
        if turns:
            im = im.rotate(-90 * turns, expand=True)
        if kind == "line":
            im = ImageOps.autocontrast(im, cutoff=(2, 8))
            im = im.point(lambda v: 255 if v > 200 else int(v * 0.85))
        else:       # the halftone's screen softened, so that it neither beats when shrunk nor swells the file
            im = ImageOps.autocontrast(im.filter(ImageFilter.GaussianBlur(1.2)), cutoff=(0.5, 0.5))
        if max(im.size) > LONGEST:
            f = LONGEST / max(im.size)
            im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
        out = out_dir / f"figure-{fid}.jpg"
        im.convert("RGB").save(out, "JPEG", quality=88, progressive=False, optimize=True, subsampling=0)
        print(out.relative_to(ROOT), im.size, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
