# normalize_balls.py
from pathlib import Path
from PIL import Image

ASSETS = Path("assets")

CUE_PATH = ASSETS / "Cue.png"
SOLID_IN = ASSETS / "solid_ball.png"
STRIPES_IN = ASSETS / "stripes_ball.png"
EIGHT_IN = ASSETS / "eight_ball.png"

# outputs (use other names if you prefer to overwrite)
SOLID_OUT = ASSETS / "solid_ball_std.png"
STRIPES_OUT = ASSETS / "stripes_ball_std.png"
EIGHT_OUT = ASSETS / "eight_ball_std.png"


def crop_to_alpha(img: Image.Image) -> Image.Image:
    """
    Crop image to the bounding box of non-transparent pixels.
    If there is no alpha or no transparent pixels, returns img unchanged.
    """
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    alpha = img.split()[3]
    bbox = alpha.getbbox()
    if bbox is None:
        return img  # nothing to crop

    return img.crop(bbox)


def standardise(src: Path, dst: Path,
                ref_canvas_size, ref_diameter: int) -> None:
    """Make `src` have the same canvas + ball diameter as the cue ball."""
    img = Image.open(src).convert("RGBA")
    cropped = crop_to_alpha(img)

    w, h = cropped.size
    scale = ref_diameter / max(w, h)
    new_size = (int(w * scale), int(h * scale))

    resized = cropped.resize(new_size, Image.LANCZOS)

    canvas = Image.new("RGBA", ref_canvas_size, (0, 0, 0, 0))
    x = (ref_canvas_size[0] - new_size[0]) // 2
    y = (ref_canvas_size[1] - new_size[1]) // 2
    canvas.paste(resized, (x, y), resized)

    canvas.save(dst)
    print(f"Saved: {dst}  size={canvas.size}, ball={new_size}")


def main():
    # cue ball is the reference
    cue = Image.open(CUE_PATH).convert("RGBA")
    cue_canvas_size = cue.size
    cue_cropped = crop_to_alpha(cue)
    cue_diameter = max(cue_cropped.size)

    print(f"Cue canvas: {cue_canvas_size}, ball diameter: {cue_diameter}")

    standardise(SOLID_IN,   SOLID_OUT,   cue_canvas_size, cue_diameter)
    standardise(STRIPES_IN, STRIPES_OUT, cue_canvas_size, cue_diameter)
    standardise(EIGHT_IN,   EIGHT_OUT,   cue_canvas_size, cue_diameter)


if __name__ == "__main__":
    main()
