"""Utility to export the procedurally generated ball textures as PNG files.

This exports the *equirectangular* textures used by the sphere renderer.
It does NOT require pygame.

Usage:
    python export_textures.py

Outputs:
    assets/ball_textures/ball_00.png ... ball_15.png
"""

from __future__ import annotations

import os
from PIL import Image

from textures import generate_ball_textures


def main() -> None:
    out_dir = os.path.join("assets", "ball_textures")
    os.makedirs(out_dir, exist_ok=True)

    textures = generate_ball_textures(w=1024, h=512)
    for num, arr in textures.items():
        img = Image.fromarray(arr, mode="RGB")
        img.save(os.path.join(out_dir, f"ball_{num:02d}.png"))

    print(f"Wrote {len(textures)} textures to {out_dir}/")


if __name__ == "__main__":
    main()
