"""Deliver the same unobserved navigation under the frozen technical recovery."""
from hashlib import sha256
from pathlib import Path
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT/"results/E2214/physical"


def main():
    source = DIRECTORY/"navigation.png"
    target = DIRECTORY/"navigation_delivery.jpg"
    assert not target.exists()
    with Image.open(source) as image:
        assert image.size == (1800, round(3701*1800/2663))
        image.convert("RGB").save(target, format="JPEG", quality=85,
                                  subsampling=0, optimize=True)
    receipt = dict(
        source_navigation="results/E2214/physical/navigation.png",
        source_sha256=sha256(source.read_bytes()).hexdigest(),
        delivery="results/E2214/physical/navigation_delivery.jpg",
        delivery_sha256=sha256(target.read_bytes()).hexdigest(),
        source_bytes=source.stat().st_size, delivery_bytes=target.stat().st_size,
        dimensions=[1800, round(3701*1800/2663)], encoding="JPEG quality85 subsampling0",
        navigation_only=True, lossy_delivery=True,
        original_pixel_measurement=False, manuscript_pixels_observed_before_delivery=0,
        scope="SAME_REGISTERED_UNOBSERVED_NAVIGATION")
    with (DIRECTORY/"navigation_delivery_receipt.json").open("x",encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
