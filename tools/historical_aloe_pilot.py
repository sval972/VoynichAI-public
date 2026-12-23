"""Exposed root-crop pilot using published historical figures only."""

import hashlib
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "thomson_succulents_2025": ("bd9393e39e0e7f8b01fa249d2a4017f8144317b108aa52fb67e617947addf091", 6, 102),
    "eggli_aloe_2024": ("2b58dea29ee291d09a77e6e32606bed30460e437f28e30689e21f6a52a397e7a", 20, 120),
}
CROPS = {
    "Vienna original": ("thomson_succulents_2025", (94, 758, 202, 826)),
    "Vatican copy": ("thomson_succulents_2025", (247, 756, 347, 827)),
    "Paris alternative": ("eggli_aloe_2024", (150, 278, 225, 317)),
    "Vienna 2277 copy": ("eggli_aloe_2024", (509, 269, 603, 354)),
}


def render_crops(directory):
    crops = {}
    for name, (digest, page, resolution) in SOURCES.items():
        source = ROOT / "tmp" / (name + ".pdf")
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected PDF: {name}")
        prefix = Path(directory) / name
        subprocess.run(["pdftoppm", "-png", "-singlefile", "-f", str(page), "-l", str(page),
                        "-r", str(resolution), str(source), str(prefix)], check=True)
        with Image.open(prefix.with_suffix(".png")) as plate:
            for label, (source_name, bounds) in CROPS.items():
                if source_name == name:
                    crops[label] = plate.crop(bounds).convert("L").resize((48, 32), Image.Resampling.BILINEAR)
    return crops


def dark_pixels(crop, fraction):
    pixels = list(crop.tobytes())
    levels = sorted(pixels)
    dark, light = (levels[int(len(levels) * p)] for p in (0.05, 0.85))
    cutoff = dark + fraction * (light - dark)
    return {i for i, value in enumerate(pixels) if value <= cutoff}


def jaccard(a, b):
    return len(a & b) / len(a | b)


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "tmp") as directory:
        crops = render_crops(directory)
    for fraction in (0.25, 0.5, 0.75):
        masks = {key: dark_pixels(crop, fraction) for key, crop in crops.items()}
        for key in ("Vatican copy", "Vienna 2277 copy"):
            scores = [jaccard(masks[key], masks[k]) for k in ("Vienna original", "Paris alternative")]
            print(f"{fraction:.2f} {key}: Vienna {scores[0]:.3f}, Paris {scores[1]:.3f}")
