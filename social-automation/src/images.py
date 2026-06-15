"""
Platform-spec branded image renderer (Pillow only — no paid API, fully
deterministic). Produces on-brand promo cards sized exactly to each network's
recommended feed asset, with the tool name, value prop, category chip and a
calcatools.com footer.

Sizes come from config.yaml `image_specs`; this module just renders into them.
"""
import os

from PIL import Image, ImageDraw, ImageFont

from . import config
from .categories import BRAND, meta_for

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "out", "images")

# Locate a scalable TTF (DejaVu ships on virtually every Linux box).
_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def _font_path(bold=True):
    for p in _FONT_CANDIDATES:
        if bold and "Bold" in p and os.path.exists(p):
            return p
    for p in _FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    return None


_BOLD = _font_path(bold=True)
_REG = next((p for p in _FONT_CANDIDATES if "Bold" not in p and os.path.exists(p)), _BOLD)


def _font(size, bold=True):
    path = _BOLD if bold else _REG
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def _gradient(w, h, top, bottom):
    base = Image.new("RGB", (w, h), top)
    draw = ImageDraw.Draw(base)
    for y in range(h):
        draw.line([(0, y), (w, y)], fill=_lerp(top, bottom, y / max(1, h - 1)))
    return base


def _avg_char_w(draw, font):
    """Representative average glyph width (lowercase + space) — far more
    accurate than measuring a single wide 'M'."""
    sample = "abcdefghijklmnopqrstuvwxyz etaoinshrd"
    return (draw.textlength(sample, font=font) or font.size) / len(sample)


def _wrap(draw, text, font, max_w):
    """Greedy word wrap by measured width; never splits words."""
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def _fit_lines(draw, text, font_path, max_w, max_size, min_size, max_lines):
    """Return (font, [lines]) choosing the largest size that fits without
    splitting words and within max_lines."""
    size = max_size
    longest_word = max(text.split(), key=len) if text.split() else text
    while size >= min_size:
        font = ImageFont.truetype(font_path, size) if font_path else ImageFont.load_default()
        if draw.textlength(longest_word, font=font) > max_w:
            size -= 4
            continue
        lines = _wrap(draw, text, font, max_w)
        if len(lines) <= max_lines:
            return font, lines
        size -= 4
    font = ImageFont.truetype(font_path, min_size) if font_path else ImageFont.load_default()
    return font, _wrap(draw, text, font, max_w)[:max_lines]


def render(tool: dict, platform: str, variant: str = None) -> str:
    cfg = config.load()
    variant = variant or cfg["default_variant"][platform]
    spec = cfg["image_specs"][platform][variant]
    w, h = spec["w"], spec["h"]
    meta = meta_for(tool["category"])
    theme = tuple(meta["theme"])

    img = _gradient(w, h, theme, _lerp(theme, BRAND["ink"], 0.55))
    draw = ImageDraw.Draw(img)
    pad = int(w * 0.07)

    # subtle bottom scrim for footer legibility
    scrim_h = int(h * 0.16)
    scrim = Image.new("RGBA", (w, scrim_h), (0, 0, 0, 90))
    img.paste(Image.alpha_composite(img.crop((0, h - scrim_h, w, h)).convert("RGBA"), scrim).convert("RGB"),
              (0, h - scrim_h))
    draw = ImageDraw.Draw(img)

    # category chip (top-left) — dark translucent pill so white text reads
    chip = meta["label"].upper()
    chip_font = _font(int(h * 0.028), bold=True)
    cw = draw.textlength(chip, font=chip_font)
    ch = int(h * 0.028)
    chip_bg = _lerp(theme, BRAND["ink"], 0.45)
    draw.rounded_rectangle([pad, pad, pad + cw + 36, pad + ch + 28], radius=18,
                           fill=chip_bg)
    draw.text((pad + 18, pad + 12), chip, font=chip_font, fill=(255, 255, 255))

    # "FREE TOOL" badge (top-right)
    badge = "FREE TOOL"
    bfont = _font(int(h * 0.026), bold=True)
    bw = draw.textlength(badge, font=bfont)
    draw.rounded_rectangle([w - pad - bw - 36, pad, w - pad, pad + ch + 28],
                           radius=18, fill=BRAND["accent"])
    draw.text((w - pad - bw - 18, pad + 12), badge, font=bfont, fill=(255, 255, 255))

    # Title (the hero element)
    title_font, lines = _fit_lines(
        draw, tool["title"], _BOLD, w - 2 * pad,
        max_size=int(h * 0.11), min_size=int(h * 0.05),
        max_lines=4 if h >= w else 3,
    )
    line_h = title_font.size + int(title_font.size * 0.18)
    block_h = line_h * len(lines)
    y = int(h * 0.40) - block_h // 2
    for ln in lines:
        lw = draw.textlength(ln, font=title_font)
        draw.text(((w - lw) / 2, y), ln, font=title_font, fill=(255, 255, 255))
        y += line_h

    # value prop line
    vp_font = _font(int(h * 0.032), bold=False)
    vp_lines = _wrap(draw, meta["value"], vp_font, w - 2 * pad)
    vy = y + int(h * 0.03)
    for ln in vp_lines[:3]:
        lw = draw.textlength(ln, font=vp_font)
        draw.text(((w - lw) / 2, vy), ln, font=vp_font, fill=(235, 240, 255))
        vy += vp_font.size + 10

    # footer brand bar
    foot_font = _font(int(h * 0.034), bold=True)
    foot = f"{BRAND['domain']}"
    draw.text((pad, h - int(h * 0.085)), foot, font=foot_font, fill=(255, 255, 255))
    handle_font = _font(int(h * 0.028), bold=False)
    handle = BRAND["handle"]
    hw = draw.textlength(handle, font=handle_font)
    draw.text((w - pad - hw, h - int(h * 0.082)), handle, font=handle_font, fill=(225, 232, 245))

    os.makedirs(OUT_DIR, exist_ok=True)
    fname = f"{platform}_{variant}_{tool['slug']}.png"
    path = os.path.join(OUT_DIR, fname)
    img.save(path, "PNG", optimize=True)
    return path
