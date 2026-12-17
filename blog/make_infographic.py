#!/usr/bin/env python3
"""Reusable Korean blog infographic generator (1600x900 PNG) for mysubnote.kr/blog."""
import argparse
import json
import os
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"


def load_font(candidates, size):
    for name in candidates:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    lines = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        words = para.split(" ")
        cur = ""
        for word in words:
            test = f"{cur} {word}".strip() if cur else word
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] <= max_width:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                # Break single long token if needed
                if draw.textbbox((0, 0), word, font=font)[2] > max_width:
                    chunk = ""
                    for ch in word:
                        if draw.textbbox((0, 0), chunk + ch, font=font)[2] <= max_width:
                            chunk += ch
                        else:
                            if chunk:
                                lines.append(chunk)
                            chunk = ch
                    cur = chunk
                else:
                    cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_rounded_card(img, box, radius, fill, outline=None, outline_width=2, shadow=True):
    x0, y0, x1, y1 = box
    if shadow:
        shadow_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_layer)
        sd.rounded_rectangle(
            [x0, y0 + 10, x1, y1 + 10],
            radius=radius,
            fill=(13, 39, 75, 22),
        )
        img.alpha_composite(shadow_layer)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=radius,
        fill=fill,
        outline=outline,
        width=outline_width if outline else 0,
    )


def render_infographic(cfg, out_path):
    W, H = 1600, 900
    img = Image.new("RGBA", (W, H), (246, 248, 251, 255))
    d = ImageDraw.Draw(img)

    # Subtle top gradient header bar accent & soft radial corner accents
    d.rectangle([0, 0, W, 12], fill=(13, 39, 75, 255))
    d.rectangle([0, 0, 520, 12], fill=(10, 155, 145, 255))

    font_kicker = load_font(["NanumGothic-ExtraBold.ttf", "malgunbd.ttf"], 24)
    font_title = load_font(["NanumGothic-ExtraBold.ttf", "malgunbd.ttf"], 50)
    font_sub = load_font(["NanumGothic-Regular.ttf", "malgun.ttf"], 25)
    font_step_badge = load_font(["NanumGothic-ExtraBold.ttf", "malgunbd.ttf"], 22)
    font_card_title = load_font(["NanumGothic-ExtraBold.ttf", "malgunbd.ttf"], 32)
    font_card_body = load_font(["NanumGothic-Regular.ttf", "malgun.ttf"], 23)
    font_card_tip = load_font(["NanumGothic-Bold.ttf", "malgunbd.ttf"], 20)
    font_footer = load_font(["NanumGothic-Bold.ttf", "malgunbd.ttf"], 22)
    font_brand = load_font(["NanumGothic-ExtraBold.ttf", "malgunbd.ttf"], 24)

    # Top header area
    kicker = cfg.get("kicker", "STUDY ROUTINE")
    kb = d.textbbox((0, 0), kicker, font=font_kicker)
    pill_w = (kb[2] - kb[0]) + 44
    d.rounded_rectangle([84, 54, 84 + pill_w, 98], radius=22, fill=(232, 245, 244, 255))
    d.text((106, 62), kicker, font=font_kicker, fill=(8, 127, 120, 255))

    # Top-right subtle brand tag
    brand_text = "마이서브노트  mysubnote.kr"
    bb = d.textbbox((0, 0), brand_text, font=font_brand)
    d.text((W - 84 - (bb[2] - bb[0]), 62), brand_text, font=font_brand, fill=(100, 116, 139, 255))

    title = cfg.get("title", "서술형 단권화 3단계 암기 루틴")
    d.text((84, 116), title, font=font_title, fill=(13, 39, 75, 255))

    subtitle = cfg.get("subtitle", "")
    if subtitle:
        d.text((84, 186), subtitle, font=font_sub, fill=(82, 101, 123, 255))

    # 3 Step cards
    steps = cfg.get("steps", [])[:3]
    card_y0, card_y1 = 256, 756
    card_w = 440
    gap = 56
    start_x = 84

    accents = [
        ((10, 155, 145, 255), (232, 245, 244, 255), (8, 127, 120, 255)),
        ((44, 103, 216, 255), (239, 246, 255, 255), (29, 78, 216, 255)),
        ((13, 39, 75, 255), (237, 242, 248, 255), (13, 39, 75, 255)),
    ]

    for idx, step in enumerate(steps):
        x0 = start_x + idx * (card_w + gap)
        x1 = x0 + card_w
        bar_col, pill_bg, pill_fg = accents[idx % len(accents)]

        draw_rounded_card(
            img,
            (x0, card_y0, x1, card_y1),
            radius=26,
            fill=(255, 255, 255, 255),
            outline=(226, 232, 240, 255),
            outline_width=2,
            shadow=True,
        )
        d = ImageDraw.Draw(img)

        # Top colored strip inside card
        d.rounded_rectangle([x0 + 28, card_y0 + 28, x0 + 136, card_y0 + 68], radius=20, fill=pill_bg)
        badge_txt = step.get("badge", f"STEP 0{idx + 1}")
        tb = d.textbbox((0, 0), badge_txt, font=font_step_badge)
        d.text(
            (x0 + 28 + (108 - (tb[2] - tb[0])) // 2, card_y0 + 36),
            badge_txt,
            font=font_step_badge,
            fill=pill_fg,
        )

        # Accent bar on top-right of card
        d.rounded_rectangle([x1 - 76, card_y0 + 44, x1 - 28, card_y0 + 52], radius=4, fill=bar_col)

        # Card Title
        ct_lines = wrap_text(d, step.get("title", ""), font_card_title, card_w - 56)
        cy = card_y0 + 92
        for line in ct_lines[:2]:
            d.text((x0 + 28, cy), line, font=font_card_title, fill=(13, 39, 75, 255))
            cy += 44

        # Divider
        d.line([(x0 + 28, cy + 12), (x1 - 28, cy + 12)], fill=(235, 240, 246, 255), width=2)
        cy += 30

        # Card Body
        body_lines = wrap_text(d, step.get("body", ""), font_card_body, card_w - 56)
        for line in body_lines[:5]:
            d.text((x0 + 28, cy), line, font=font_card_body, fill=(71, 85, 105, 255))
            cy += 36

        # Bottom tip pill inside card
        tip = step.get("tip", "")
        if tip:
            tip_box_y0 = card_y1 - 88
            tip_box_y1 = card_y1 - 26
            d.rounded_rectangle([x0 + 24, tip_box_y0, x1 - 24, tip_box_y1], radius=14, fill=pill_bg)
            tip_lines = wrap_text(d, tip, font_card_tip, card_w - 76)
            ty = tip_box_y0 + (62 - len(tip_lines[:2]) * 26) // 2
            for line in tip_lines[:2]:
                d.text((x0 + 38, ty), line, font=font_card_tip, fill=pill_fg)
                ty += 26

        # Arrow between cards
        if idx < len(steps) - 1:
            ax = x1 + gap // 2
            ay = (card_y0 + card_y1) // 2
            d.ellipse([ax - 20, ay - 20, ax + 20, ay + 20], fill=(10, 155, 145, 255))
            d.polygon([(ax - 5, ay - 8), (ax + 9, ay), (ax - 5, ay + 8)], fill=(255, 255, 255, 255))

    # Bottom callout bar
    footer = cfg.get("footer", "읽기 회독에서 인출 학습으로 전환하면 암기 속도와 정확도가 달라집니다.")
    d.rounded_rectangle([84, 794, W - 84, 856], radius=18, fill=(13, 39, 75, 255))
    fb = d.textbbox((0, 0), footer, font=font_footer)
    d.text(((W - (fb[2] - fb[0])) // 2, 813), footer, font=font_footer, fill=(255, 255, 255, 255))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.convert("RGB").save(out_path, format="PNG", optimize=True)
    print(f"Saved infographic: {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="Path to JSON config")
    parser.add_argument("--out", required=True, help="Output PNG path")
    args = parser.parse_args()
    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    render_infographic(cfg, args.out)
