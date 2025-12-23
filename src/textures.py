from __future__ import annotations

import math
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Standard approximate pool-ball colors
BALL_COLORS: Dict[int, Tuple[int, int, int]] = {
    1: (245, 205, 0),    # yellow
    2: (45, 75, 210),    # blue
    3: (210, 45, 40),    # red
    4: (120, 55, 180),   # purple
    5: (235, 120, 0),    # orange
    6: (45, 145, 60),    # green
    7: (145, 25, 35),    # maroon
    8: (20, 20, 20),     # black
    9: (245, 205, 0),
    10: (45, 75, 210),
    11: (210, 45, 40),
    12: (120, 55, 180),
    13: (235, 120, 0),
    14: (45, 145, 60),
    15: (145, 25, 35),
}


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    # DejaVuSans is usually available with Pillow
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except Exception:
        return ImageFont.load_default()


def generate_ball_textures(w: int = 512, h: int = 256) -> Dict[int, np.ndarray]:
    """Generate simple but convincing 2:1 equirectangular textures.

    Texture mapping convention (expected by ui.BallSphereRenderer):
      - front direction is at texture center (u=W/2, v=H/2)
      - "up" corresponds to decreasing screen y

    Notes
    -----
    These are *body-frame* textures. With rolling, the number patches rotate
    out of view naturally.
    """
    textures: Dict[int, np.ndarray] = {}

    # Helpers for stripe width in latitude
    stripe_lat_half = 18.0 * (math.pi / 180.0)  # about ±18°

    # Precompute lon/lat grids for painting
    uu = (np.arange(w, dtype=np.float32) + 0.5) / w
    vv = (np.arange(h, dtype=np.float32) + 0.5) / h
    U, V = np.meshgrid(uu, vv)

    # lon in [-pi, pi], lat in [-pi/2, pi/2]
    lon = (U - 0.5) * (2.0 * math.pi)
    lat = (V - 0.5) * math.pi

    # Convert to body direction for convenience in painting circles
    # Mapping used by renderer:
    #   lon = atan2(x, z)
    #   lat = asin(-y)
    # Inverse:
    #   y = -sin(lat)
    #   x = cos(lat) * sin(lon)
    #   z = cos(lat) * cos(lon)
    dy = -np.sin(lat)
    dx = np.cos(lat) * np.sin(lon)
    dz = np.cos(lat) * np.cos(lon)

    # Number patch centers (front and back)
    c1 = np.array([0.0, 0.0, 1.0], dtype=np.float32)   # front
    c2 = np.array([0.0, 0.0, -1.0], dtype=np.float32)  # back
    # Angular radius of the patch
    patch_ang = 22.0 * (math.pi / 180.0)

    # Compute angular distances
    dot1 = dx * c1[0] + dy * c1[1] + dz * c1[2]
    dot2 = dx * c2[0] + dy * c2[1] + dz * c2[2]
    ang1 = np.arccos(np.clip(dot1, -1.0, 1.0))
    ang2 = np.arccos(np.clip(dot2, -1.0, 1.0))
    patch_mask = (ang1 <= patch_ang) | (ang2 <= patch_ang)

    for n in range(0, 16):
        img = Image.new("RGB", (w, h), (255, 255, 255))
        draw = ImageDraw.Draw(img)

        if n == 0:
            # Cue ball: off-white with a small red dot so rotation is visible
            base = (245, 245, 245)
            img.paste(base, (0, 0, w, h))
            # Put a dot on the front patch position in texture space
            cx, cy = w // 2, h // 2
            r = int(min(w, h) * 0.022)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(205, 35, 35))
            textures[n] = np.array(img, dtype=np.uint8)
            continue

        col = BALL_COLORS[n]

        if 1 <= n <= 7:
            # Solid
            img.paste(col, (0, 0, w, h))
        elif n == 8:
            img.paste(col, (0, 0, w, h))
        else:
            # Stripe: white base + colored band around equator (lat ~ 0)
            arr = np.array(img, dtype=np.uint8)
            stripe = np.abs(lat) <= stripe_lat_half
            arr[stripe] = col
            img = Image.fromarray(arr, mode="RGB")
            draw = ImageDraw.Draw(img)

        # White number patches (front/back)
        arr = np.array(img, dtype=np.uint8)
        arr[patch_mask] = (245, 245, 245)
        img = Image.fromarray(arr, mode="RGB")
        draw = ImageDraw.Draw(img)

        # Draw numbers at the *front* and *back* patch centers
        font = _load_font(int(h * 0.22))
        text = str(n)

        def draw_number(center_u: int) -> None:
            # Center at v=H/2, and u wraps; draw twice if near edges.
            tw, th = draw.textbbox((0, 0), text, font=font)[2:4]
            x0 = center_u - tw // 2
            y0 = (h // 2) - th // 2 - 1
            # Outer black ring
            ring_r = int(h * 0.105)
            cx = center_u
            cy = h // 2
            draw.ellipse((cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r), outline=(20, 20, 20), width=3)
            draw.text((x0, y0), text, font=font, fill=(20, 20, 20))

        # Front center (u=W/2)
        draw_number(w // 2)
        # Back center near the seam (u=0) -> also draw near u=W for continuity
        draw_number(0)
        draw_number(w)

        textures[n] = np.array(img, dtype=np.uint8)

    return textures
