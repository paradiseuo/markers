"""Preview map icons on grass, sand, stone, and water, enlarged and at actual size.

Usage: python3 tools/icon_preview.py out.png icon1.png [icon2.png ...]
Each icon gets a row: enlarged on every background, then actual size on every background.
Icons must use only fully solid or fully clear pixels; any soft pixel is reported.
"""
import sys
from PIL import Image, ImageDraw

BACKGROUNDS = [("grass", (62, 92, 38)), ("sand", (205, 176, 118)), ("stone", (118, 116, 110)), ("water", (22, 52, 92))]
SCALE = 6
PAD = 10
LABEL_H = 14


def main():
    out, paths = sys.argv[1], sys.argv[2:]
    icons = []
    for path in paths:
        im = Image.open(path).convert("RGBA")
        soft = sum(im.getchannel("A").histogram()[1:255])
        if soft:
            print(f"{path}: {soft} soft pixels")
        icons.append((path.rsplit("/", 1)[-1], im))

    max_w = max(im.width for _, im in icons)
    max_h = max(im.height for _, im in icons)
    big_cell = max_w * SCALE + PAD * 2
    small_cell = max_w + PAD * 4
    row_h = max_h * SCALE + PAD * 2 + LABEL_H
    width = len(BACKGROUNDS) * (big_cell + small_cell)
    sheet = Image.new("RGBA", (width, row_h * len(icons)), (255, 255, 255, 255))
    draw = ImageDraw.Draw(sheet)

    for row, (name, im) in enumerate(icons):
        top = row * row_h
        draw.text((4, top + 1), name, fill=(0, 0, 0, 255))
        x = 0
        for _, color in BACKGROUNDS:
            sheet.paste(color + (255,), (x, top + LABEL_H, x + big_cell, top + row_h))
            big = im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)
            sheet.alpha_composite(big, (x + PAD, top + LABEL_H + PAD))
            x += big_cell
        for _, color in BACKGROUNDS:
            sheet.paste(color + (255,), (x, top + LABEL_H, x + small_cell, top + row_h))
            sheet.alpha_composite(im, (x + PAD * 2, top + LABEL_H + PAD))
            x += small_cell

    sheet.convert("RGB").save(out)


if __name__ == "__main__":
    main()
