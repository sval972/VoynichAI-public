"""Reproduce the exploratory coordinate assistance retained by the observer."""
from hashlib import sha256
from pathlib import Path
import json
import PIL
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT/"results/E2214/physical"


def runs(values, origin):
    result = []
    start = None
    for index, value in enumerate(list(values)+[False]):
        if value and start is None:
            start = index
        if not value and start is not None:
            result.append([origin+start, origin+index-1])
            start = None
    return result


def main():
    fixtures = (([], []), ([False], []), ([True], [[10, 10]]),
                ([False, True, True, False, True], [[11, 12], [14, 14]]),
                ([True, False, True], [[10, 10], [12, 12]]))
    for mask, expected in fixtures:
        assert runs(mask, 10) == expected
    stored = json.loads((DIRECTORY/"observer_coordinate_profiles.json").read_text())
    receipt = []
    for item in stored["profiles"]:
        path = ROOT/item["path"]
        number = 1 if item["case"] == "T1" else 2
        binding = json.loads((DIRECTORY/f"strip_{number:02d}_receipt.json").read_text())
        assert sha256(path.read_bytes()).hexdigest() == binding["sha256"]
        image = Image.open(path).convert("L")
        low, high = item["horizontal"]
        top, bottom = item["band"]
        region = image.crop((low, top-item["source_top"], high, bottom-item["source_top"]))
        pixels = region.load()
        rebuilt = []
        for threshold in (100, 120, 140, 160):
            counts = [sum(pixels[x, y] < threshold for y in range(region.height))
                      for x in range(region.width)]
            rebuilt.append(dict(threshold=threshold, minimum_dark_pixels=3,
                                runs=runs([count >= 3 for count in counts], low),
                                column_dark_counts=counts))
        assert rebuilt == item["profiles"]
        receipt.append(dict(case=item["case"], selected_strip_sha256=binding["sha256"],
                            thresholds=4, columns=region.width, body_band=item["band"]))
    output = dict(status="PASS", source_free_run_fixtures=5,
                  selected_derived_image_reads=2, source_image_or_input_archive_reads=0,
                  additional_human_image_views=0, pillow_version=PIL.__version__,
                  profiles=receipt,
                  profiles_sha256=sha256((DIRECTORY/"observer_coordinate_profiles.json").read_bytes()).hexdigest(),
                  role="POST_OUTCOME_OBSERVER_COORDINATE_ASSISTANCE_REPRODUCTION")
    with (DIRECTORY/"observer_coordinate_profile_verification.json").open("x", encoding="utf-8") as stream:
        json.dump(output, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(output))


if __name__ == "__main__":
    main()
