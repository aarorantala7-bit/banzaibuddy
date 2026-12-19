"""Procedural 1999-era cursed purple gorilla mascot renderer for BanzaiBuddy."""

from __future__ import annotations

import math
from typing import Tuple

from PIL import Image, ImageDraw

EXPRESSIONS: Tuple[str, ...] = (
    "stare",
    "smug",
    "vibrating_chaos",
    "banana",
    "sunglasses",
)

MOUTH_FRAMES: Tuple[str, ...] = ("closed", "half", "wide", "o")

CHROMAKEY_RGB: Tuple[int, int, int] = (1, 254, 1)
CHROMAKEY_HEX: str = "#01FE01"

PET_WIDTH = 220
PET_HEIGHT = 230

# 1999-era purple gorilla palette
OUTLINE = (28, 8, 52, 255)
FUR_BASE = (114, 50, 196, 255)
FUR_DARK = (74, 26, 138, 255)
FUR_LIGHT = (154, 96, 232, 255)
FUR_DITHER = (182, 136, 245, 255)
SKIN_BASE = (218, 190, 232, 255)
SKIN_SHADOW = (182, 148, 204, 255)
BELLY_BASE = (166, 124, 218, 255)
WHITE = (255, 255, 255, 255)
BLACK = (16, 12, 22, 255)
RED_VEIN = (225, 36, 52, 255)
TONGUE = (238, 108, 144, 255)
MOUTH_DARK = (72, 14, 34, 255)
BANANA_YELLOW = (255, 226, 52, 255)
BANANA_SHADE = (228, 184, 24, 255)
BANANA_TIP = (96, 58, 24, 255)
GOLD_STAR = (255, 215, 40, 255)
BLUSH = (240, 122, 178, 150)


def _draw_dither_patch(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    color: Tuple[int, int, int, int],
    step: int = 4,
) -> None:
    """Draw a retro 1999 256-color checker dither highlight."""
    for y in range(cy - ry, cy + ry + 1, step):
        for x in range(cx - rx, cx + rx + 1, step):
            nx = (x - cx) / max(1, rx)
            ny = (y - cy) / max(1, ry)
            if nx * nx + ny * ny <= 1.0 and ((x // step + y // step) % 2 == 0):
                draw.rectangle([x, y, x + 1, y + 1], fill=color)


def _draw_star(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    fill: Tuple[int, int, int, int],
    outline: Tuple[int, int, int, int] | None = None,
) -> None:
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * (math.pi / 5)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill, outline=outline)


def _draw_banana(draw: ImageDraw.ImageDraw, ox: int, oy: int) -> None:
    """Draw a chunky retro yellow banana held in BanzaiBuddy's hand."""
    # Curved banana body via polygon
    body = [
        (ox + 150, oy + 148),
        (ox + 166, oy + 132),
        (ox + 178, oy + 108),
        (ox + 184, oy + 84),
        (ox + 194, oy + 86),
        (ox + 196, oy + 114),
        (ox + 184, oy + 144),
        (ox + 164, oy + 160),
    ]
    draw.polygon(body, fill=BANANA_YELLOW, outline=OUTLINE)
    # Inner ridge shading
    ridge = [
        (ox + 164, oy + 152),
        (ox + 179, oy + 136),
        (ox + 189, oy + 112),
        (ox + 190, oy + 92),
    ]
    draw.line(ridge, fill=BANANA_SHADE, width=3)
    # Brown stem & bottom tip
    draw.rectangle([ox + 183, oy + 78, ox + 195, oy + 87], fill=BANANA_TIP, outline=OUTLINE)
    draw.ellipse([ox + 148, oy + 147, ox + 160, oy + 159], fill=BANANA_TIP, outline=OUTLINE)
    # Sparkles around banana
    _draw_star(draw, ox + 199, oy + 72, 7, 3, GOLD_STAR, OUTLINE)
    _draw_star(draw, ox + 206, oy + 124, 5, 2, GOLD_STAR, OUTLINE)


def _draw_sunglasses(draw: ImageDraw.ImageDraw, ox: int, oy: int) -> None:
    """Draw pixelated 1999 'Deal With It' sunglasses."""
    # Bridge & temples
    draw.rectangle([ox + 58, oy + 62, ox + 162, oy + 71], fill=BLACK)
    # Left lens (pixelated stepped bottom)
    draw.rectangle([ox + 64, oy + 62, ox + 106, oy + 82], fill=BLACK)
    draw.rectangle([ox + 69, oy + 82, ox + 101, oy + 88], fill=BLACK)
    # Right lens
    draw.rectangle([ox + 114, oy + 62, ox + 156, oy + 82], fill=BLACK)
    draw.rectangle([ox + 119, oy + 82, ox + 151, oy + 88], fill=BLACK)
    # Pixel white glints
    for lx in (ox + 71, ox + 121):
        draw.rectangle([lx, oy + 66, lx + 5, oy + 71], fill=WHITE)
        draw.rectangle([lx + 5, oy + 71, lx + 10, oy + 76], fill=WHITE)
        draw.rectangle([lx + 10, oy + 76, lx + 15, oy + 81], fill=WHITE)
        draw.rectangle([lx + 12, oy + 66, lx + 17, oy + 71], fill=WHITE)
        draw.rectangle([lx + 17, oy + 71, lx + 22, oy + 76], fill=WHITE)


def render_mascot(
    expression: str = "stare",
    mouth: str = "closed",
    pupil_left: Tuple[float, float] = (0.0, 0.0),
    pupil_right: Tuple[float, float] = (0.0, 0.0),
    jitter: Tuple[int, int] = (0, 0),
    size: Tuple[int, int] = (PET_WIDTH, PET_HEIGHT),
) -> Image.Image:
    """Render BanzaiBuddy as an RGBA Pillow image."""
    if expression not in EXPRESSIONS:
        expression = "stare"
    if mouth not in MOUTH_FRAMES:
        mouth = "closed"

    img = Image.new("RGBA", (PET_WIDTH, PET_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ox, oy = int(jitter[0]), int(jitter[1])

    # Vibrating chaos red energy lines behind head
    if expression == "vibrating_chaos":
        for dy in (-10, 14, 38):
            draw.line(
                [(ox + 18, oy + 52 + dy), (ox + 34, oy + 46 + dy)],
                fill=RED_VEIN,
                width=3,
            )
            draw.line(
                [(ox + 186, oy + 46 + dy), (ox + 202, oy + 52 + dy)],
                fill=RED_VEIN,
                width=3,
            )

    # Feet
    draw.ellipse([ox + 58, oy + 194, ox + 104, oy + 220], fill=SKIN_SHADOW, outline=OUTLINE, width=3)
    draw.ellipse([ox + 116, oy + 194, ox + 162, oy + 220], fill=SKIN_SHADOW, outline=OUTLINE, width=3)
    draw.ellipse([ox + 63, oy + 198, ox + 99, oy + 216], fill=SKIN_BASE)
    draw.ellipse([ox + 121, oy + 198, ox + 157, oy + 216], fill=SKIN_BASE)

    # Torso / chubby gorilla body
    draw.ellipse([ox + 48, oy + 114, ox + 172, oy + 208], fill=FUR_DARK, outline=OUTLINE, width=4)
    draw.ellipse([ox + 54, oy + 118, ox + 166, oy + 202], fill=FUR_BASE)
    # Belly patch + retro dither highlight
    draw.ellipse([ox + 72, oy + 134, ox + 148, oy + 198], fill=BELLY_BASE, outline=FUR_DARK, width=2)
    _draw_dither_patch(draw, ox + 96, oy + 152, 20, 14, FUR_DITHER, step=4)

    # Arms (pose depends on expression)
    if expression == "vibrating_chaos":
        # Flailing raised arms
        draw.line([(ox + 58, oy + 136), (ox + 28, oy + 96)], fill=OUTLINE, width=26)
        draw.line([(ox + 58, oy + 136), (ox + 28, oy + 96)], fill=FUR_BASE, width=18)
        draw.ellipse([ox + 14, oy + 78, ox + 42, oy + 106], fill=SKIN_BASE, outline=OUTLINE, width=3)

        draw.line([(ox + 162, oy + 136), (ox + 192, oy + 96)], fill=OUTLINE, width=26)
        draw.line([(ox + 162, oy + 136), (ox + 192, oy + 96)], fill=FUR_BASE, width=18)
        draw.ellipse([ox + 178, oy + 78, ox + 206, oy + 106], fill=SKIN_BASE, outline=OUTLINE, width=3)
    elif expression == "banana":
        # Left arm resting, right arm holding up the banana
        draw.ellipse([ox + 30, oy + 126, ox + 66, oy + 184], fill=FUR_BASE, outline=OUTLINE, width=4)
        draw.ellipse([ox + 34, oy + 168, ox + 62, oy + 194], fill=SKIN_BASE, outline=OUTLINE, width=3)

        draw.line([(ox + 160, oy + 144), (ox + 176, oy + 142)], fill=OUTLINE, width=24)
        draw.line([(ox + 160, oy + 144), (ox + 176, oy + 142)], fill=FUR_BASE, width=16)
        _draw_banana(draw, ox, oy)
        draw.ellipse([ox + 158, oy + 130, ox + 186, oy + 158], fill=SKIN_BASE, outline=OUTLINE, width=3)
    else:
        # Classic chunky gorilla arms at sides
        draw.ellipse([ox + 28, oy + 124, ox + 66, oy + 186], fill=FUR_BASE, outline=OUTLINE, width=4)
        draw.ellipse([ox + 154, oy + 124, ox + 192, oy + 186], fill=FUR_BASE, outline=OUTLINE, width=4)
        draw.ellipse([ox + 33, oy + 168, ox + 61, oy + 194], fill=SKIN_BASE, outline=OUTLINE, width=3)
        draw.ellipse([ox + 159, oy + 168, ox + 187, oy + 194], fill=SKIN_BASE, outline=OUTLINE, width=3)

    # Goofy big round ears
    draw.ellipse([ox + 32, oy + 56, ox + 68, oy + 96], fill=FUR_BASE, outline=OUTLINE, width=4)
    draw.ellipse([ox + 40, oy + 65, ox + 60, oy + 88], fill=SKIN_BASE, outline=FUR_DARK, width=2)
    draw.ellipse([ox + 152, oy + 56, ox + 188, oy + 96], fill=FUR_BASE, outline=OUTLINE, width=4)
    draw.ellipse([ox + 160, oy + 65, ox + 180, oy + 88], fill=SKIN_BASE, outline=FUR_DARK, width=2)

    # Head base (slightly pear-shaped 1999 gorilla noggin)
    draw.ellipse([ox + 50, oy + 24, ox + 170, oy + 134], fill=FUR_DARK, outline=OUTLINE, width=4)
    draw.ellipse([ox + 55, oy + 28, ox + 165, oy + 128], fill=FUR_BASE)
    # Forehead dome highlight + 1999 dither
    draw.ellipse([ox + 70, oy + 32, ox + 148, oy + 66], fill=FUR_LIGHT)
    _draw_dither_patch(draw, ox + 104, oy + 44, 28, 12, FUR_DITHER, step=4)

    # Spiky hair tuft on top
    tuft = [
        (ox + 92, oy + 30),
        (ox + 98, oy + 8),
        (ox + 108, oy + 24),
        (ox + 116, oy + 6),
        (ox + 124, oy + 26),
        (ox + 134, oy + 14),
        (ox + 132, oy + 32),
    ]
    draw.polygon(tuft, fill=FUR_BASE, outline=OUTLINE)

    # Face mask / snout / muzzle
    draw.ellipse([ox + 60, oy + 76, ox + 160, oy + 134], fill=SKIN_SHADOW, outline=OUTLINE, width=3)
    draw.ellipse([ox + 64, oy + 78, ox + 156, oy + 130], fill=SKIN_BASE)

    # Blush cheeks for banana expression
    if expression == "banana":
        draw.ellipse([ox + 62, oy + 88, ox + 80, oy + 100], fill=BLUSH)
        draw.ellipse([ox + 140, oy + 88, ox + 158, oy + 100], fill=BLUSH)

    # Eye sockets & big googly sclera
    left_eye_box = [ox + 66, oy + 50, ox + 108, oy + 92]
    right_eye_box = [ox + 112, oy + 50, ox + 154, oy + 92]

    if expression == "stare":
        # Subtle cursed tired eye bags
        draw.arc([ox + 64, oy + 60, ox + 110, oy + 98], start=15, end=165, fill=FUR_DARK, width=3)
        draw.arc([ox + 110, oy + 60, ox + 156, oy + 98], start=15, end=165, fill=FUR_DARK, width=3)

    draw.ellipse(left_eye_box, fill=WHITE, outline=OUTLINE, width=3)
    draw.ellipse(right_eye_box, fill=WHITE, outline=OUTLINE, width=3)

    # Pupils (googly independent offsets)
    plx = max(-9.0, min(9.0, float(pupil_left[0])))
    ply = max(-9.0, min(9.0, float(pupil_left[1])))
    prx = max(-9.0, min(9.0, float(pupil_right[0])))
    pry = max(-9.0, min(9.0, float(pupil_right[1])))

    l_cx, l_cy = ox + 87 + plx, oy + 71 + ply
    r_cx, r_cy = ox + 133 + prx, oy + 71 + pry

    if expression == "stare":
        # Unblinking tiny pinpoint pupils
        for cx, cy in ((l_cx, l_cy), (r_cx, r_cy)):
            draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=BLACK)
            draw.ellipse([cx - 2, cy - 2, cx, cy], fill=WHITE)
    elif expression == "vibrating_chaos":
        # Bloodshot veins + asymmetric manic pupils
        draw.line([(ox + 68, oy + 66), (ox + 78, oy + 70)], fill=RED_VEIN, width=2)
        draw.line([(ox + 72, oy + 82), (ox + 82, oy + 78)], fill=RED_VEIN, width=2)
        draw.line([(ox + 152, oy + 66), (ox + 142, oy + 71)], fill=RED_VEIN, width=2)
        draw.line([(ox + 148, oy + 82), (ox + 138, oy + 76)], fill=RED_VEIN, width=2)
        # Left pupil huge, right pupil tiny
        draw.ellipse([l_cx - 10, l_cy - 10, l_cx + 10, l_cy + 10], fill=BLACK, outline=RED_VEIN, width=2)
        draw.ellipse([l_cx - 4, l_cy - 4, l_cx + 1, l_cy + 1], fill=WHITE)
        draw.ellipse([r_cx - 3.5, r_cy - 3.5, r_cx + 3.5, r_cy + 3.5], fill=BLACK)
        draw.ellipse([r_cx - 8, r_cy - 8, r_cx + 8, r_cy + 8], outline=RED_VEIN, width=1)
    elif expression == "banana":
        # Starry golden pupils
        _draw_star(draw, l_cx, l_cy, 10, 4.5, GOLD_STAR, OUTLINE)
        _draw_star(draw, r_cx, r_cy, 10, 4.5, GOLD_STAR, OUTLINE)
    else:
        # Normal / smug / behind sunglasses pupils
        for cx, cy in ((l_cx, l_cy), (r_cx, r_cy)):
            draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=BLACK)
            draw.ellipse([cx - 3, cy - 4, cx + 1, cy], fill=WHITE)

    # Eyelids & eyebrows per expression
    if expression == "smug":
        # Half-lidded smug eyelids
        draw.chord(left_eye_box, start=180, end=360, fill=FUR_BASE, outline=OUTLINE, width=3)
        draw.chord(right_eye_box, start=185, end=355, fill=FUR_BASE, outline=OUTLINE, width=3)
        # Left brow low, right brow dramatically arched
        draw.line([(ox + 64, oy + 52), (ox + 106, oy + 58)], fill=OUTLINE, width=5)
        draw.arc([ox + 112, oy + 36, ox + 158, oy + 62], start=190, end=350, fill=OUTLINE, width=5)
    elif expression == "vibrating_chaos":
        draw.line([(ox + 64, oy + 44), (ox + 106, oy + 54)], fill=OUTLINE, width=5)
        draw.line([(ox + 114, oy + 54), (ox + 156, oy + 44)], fill=OUTLINE, width=5)
    elif expression == "sunglasses":
        _draw_sunglasses(draw, ox, oy)
    elif expression == "stare":
        draw.line([(ox + 68, oy + 45), (ox + 104, oy + 45)], fill=OUTLINE, width=4)
        draw.line([(ox + 116, oy + 45), (ox + 152, oy + 45)], fill=OUTLINE, width=4)
    else:
        draw.arc([ox + 66, oy + 40, ox + 106, oy + 56], start=190, end=350, fill=OUTLINE, width=4)
        draw.arc([ox + 114, oy + 40, ox + 154, oy + 56], start=190, end=350, fill=OUTLINE, width=4)

    # Nostrils on snout
    draw.ellipse([ox + 96, oy + 92, ox + 105, oy + 99], fill=OUTLINE)
    draw.ellipse([ox + 115, oy + 92, ox + 124, oy + 99], fill=OUTLINE)

    # Mouth (speaking overrides closed, vibrating_chaos defaults to wide scream)
    effective_mouth = mouth
    if expression == "vibrating_chaos" and mouth == "closed":
        effective_mouth = "wide"

    if effective_mouth == "closed":
        if expression == "stare":
            draw.line([(ox + 86, oy + 113), (ox + 134, oy + 113)], fill=OUTLINE, width=4)
        elif expression == "smug":
            draw.arc([ox + 84, oy + 98, ox + 144, oy + 122], start=15, end=145, fill=OUTLINE, width=4)
            draw.line([(ox + 138, oy + 105), (ox + 145, oy + 109)], fill=OUTLINE, width=3)
        elif expression == "banana":
            draw.chord([ox + 80, oy + 98, ox + 140, oy + 124], start=0, end=180, fill=MOUTH_DARK, outline=OUTLINE, width=3)
            draw.rectangle([ox + 88, oy + 109, ox + 132, oy + 115], fill=WHITE)
        else:  # sunglasses cool grin
            draw.arc([ox + 84, oy + 98, ox + 138, oy + 122], start=10, end=165, fill=OUTLINE, width=4)
    elif effective_mouth == "half":
        draw.ellipse([ox + 86, oy + 104, ox + 134, oy + 121], fill=MOUTH_DARK, outline=OUTLINE, width=3)
        draw.rectangle([ox + 94, oy + 106, ox + 126, oy + 111], fill=WHITE)
        draw.ellipse([ox + 98, oy + 114, ox + 122, oy + 121], fill=TONGUE)
    elif effective_mouth == "wide":
        draw.ellipse([ox + 78, oy + 101, ox + 142, oy + 128], fill=MOUTH_DARK, outline=OUTLINE, width=3)
        # Upper & lower retro teeth
        draw.rectangle([ox + 88, oy + 103, ox + 132, oy + 110], fill=WHITE)
        draw.ellipse([ox + 94, oy + 116, ox + 126, oy + 127], fill=TONGUE)
    elif effective_mouth == "o":
        draw.ellipse([ox + 96, oy + 103, ox + 124, oy + 126], fill=MOUTH_DARK, outline=OUTLINE, width=3)
        draw.ellipse([ox + 102, oy + 116, ox + 118, oy + 125], fill=TONGUE)

    if size != (PET_WIDTH, PET_HEIGHT):
        return img.resize(size, Image.Resampling.LANCZOS)
    return img


def composite_for_chromakey(
    img: Image.Image,
    key_rgb: Tuple[int, int, int] = CHROMAKEY_RGB,
    alpha_threshold: int = 128,
) -> Image.Image:
    """Convert RGBA mascot into crisp RGB on chromakey background for Tk transparency."""
    rgba = img.convert("RGBA")
    bg = Image.new("RGB", rgba.size, key_rgb)
    alpha = rgba.getchannel("A")
    mask = alpha.point(lambda a: 255 if a >= alpha_threshold else 0)
    bg.paste(rgba.convert("RGB"), (0, 0), mask)
    return bg


def create_tray_icon(size: int = 64) -> Image.Image:
    """Programmatically generate a crisp BanzaiBuddy head icon for tray & .exe."""
    full = render_mascot(expression="smug", mouth="closed")
    # Crop tightly around the head & ears
    head = full.crop((28, 6, 192, 146))
    canvas = Image.new("RGBA", (164, 164), (0, 0, 0, 0))
    canvas.paste(head, (0, 12), head)
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def save_ico(path: str) -> None:
    """Save multi-resolution Windows .ico file for PyInstaller & tray."""
    icon = create_tray_icon(256)
    icon.save(path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
