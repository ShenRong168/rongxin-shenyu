#!/usr/bin/env python3
"""Render the twenty-first Facebook quote-card trio with verified Traditional Chinese text."""

import random
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
FONT = "/System/Library/Fonts/STHeiti Medium.ttc"
INK = "#173E35"
MATCHA = "#A9BA9D"
GOLD = "#C9A86A"
IVORY = "#F6F0E5"

CARDS = {
    "hard-to-get-up": ("冬天的早上，起床要用很大的力氣", 43, 29),
    "read-no-reply": ("訊息已讀，卻一直等不到回覆", 43, 30),
    "harsh-inner-voice": ("你對自己說話，比對任何人都兇", 43, 31),
}


def centered(draw, text, font, center_x, top, fill):
    box = draw.textbbox((0, 0), text, font=font)
    draw.text((center_x - (box[2] - box[0]) / 2, top), text, font=font, fill=fill)


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CARDS:
        raise SystemExit(
            "Usage: render_twenty_first_round_quote_cards.py "
            "<hard-to-get-up|read-no-reply|harsh-inner-voice> <output.png>"
        )

    variant, output_path = sys.argv[1:]
    quote, quote_size, seed = CARDS[variant]
    image = Image.new("RGB", (W, H), MATCHA)
    draw = ImageDraw.Draw(image)

    random.seed(seed)
    for _ in range(360):
        x, y = random.randrange(W), random.randrange(H)
        radius = random.choice((1, 1, 2, 3))
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill="#A1B294")

    panel = (85, 292, 995, 1004)
    draw.rounded_rectangle(panel, radius=20, fill=IVORY, outline=GOLD, width=3)
    draw.line((470, 755, 610, 755), fill=GOLD, width=2)
    centered(draw, quote, ImageFont.truetype(FONT, quote_size), W / 2, 615, INK)

    draw.rounded_rectangle((31, 1209, 257, 1301), radius=39, fill=INK, outline=GOLD, width=2)
    centered(draw, "榮心紳語", ImageFont.truetype(FONT, 24), 144, 1223, IVORY)
    centered(
        draw,
        "InnerDialogueStudio",
        ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 12),
        144,
        1260,
        IVORY,
    )
    image.save(output_path, "PNG")


if __name__ == "__main__":
    main()
