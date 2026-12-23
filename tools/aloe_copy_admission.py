"""Masked Bock source verification and a separate historical root control."""
import argparse
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

from tools.historical_aloe_pilot import ROOT, SOURCES, dark_pixels, jaccard


def checked(name, digest):
    path = ROOT / "tmp" / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Source checksum mismatch: {path.name}")
    return path


def page_image(source, page, dpi, directory):
    prefix = Path(directory) / f"page_{page}"
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-f", str(page), "-l", str(page),
                    "-r", str(dpi), str(source), str(prefix)], check=True)
    return prefix.with_suffix(".png")


def source_verification(source, directory):
    bock = checked("bock1546_n735.jpg", "085bbc545950585f139cab68d4c22fecce3da40a923a559f4dbc3e242b893cdf")
    with Image.open(bock) as scan:
        if scan.size != (2865, 4576):
            raise ValueError("Unexpected Bock canvas")
        b = scan.crop((50, 100, 2800, 1100))
        b.thumbnail((880, 320))
    with Image.open(page_image(source, 27, 100, directory)) as plate:
        f = plate.crop((362, 449, 565, 624))
    out = Image.new("RGB", (880, b.height + f.height + 10), "white")
    out.paste(b)
    out.paste(f, ((out.width - f.width) // 2, b.height + 10))
    out.save(ROOT / "tmp" / "bock_fuchs_verified_tops.png")


def comparison(source, directory):
    plates = {
        (19, 118): {"Michiel": (532, 446, 680, 509), "Roccabonella": (155, 376, 307, 510),
                    "Calzolari": (201, 815, 268, 905)},
        (30, 112): {"Marini": (110, 505, 181, 554)},
    }
    crops = {}
    for (page, dpi), boxes in plates.items():
        with Image.open(page_image(source, page, dpi, directory)) as plate:
            for label, box in boxes.items():
                crops[label] = plate.crop(box).convert("L").resize((48, 32), Image.Resampling.BILINEAR)
    results = []
    for fraction in (0.25, 0.50, 0.75):
        query = dark_pixels(crops["Marini"], fraction)
        scores = {}
        for name in ("Michiel", "Roccabonella", "Calzolari"):
            crop = crops[name]
            scores[name] = [jaccard(query, dark_pixels(view, fraction))
                            for view in (crop, ImageOps.mirror(crop))]
        results.append((fraction, scores))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("verify", "control"))
    args = parser.parse_args()
    source = checked("eggli_aloe_2024.pdf", SOURCES["eggli_aloe_2024"][0])
    with TemporaryDirectory(dir=ROOT / "tmp") as directory:
        if args.mode == "verify":
            source_verification(source, directory)
        else:
            for fraction, scores in comparison(source, directory):
                print(fraction, scores)
