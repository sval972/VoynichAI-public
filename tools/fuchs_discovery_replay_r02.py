"""Check only the original exposed 23 by 25 discovery matrix on the pinned runtime."""
from pathlib import Path
import json
import tempfile

from tools.fuchs_art_r02 import first, masked, png, runtime, sha


def run():
    from tools.fuchs_art_r02 import subprocess, sys
    runtime()
    root = Path("results/preparation/20261203_fuchs_caption")
    local = Path("downloads/fuchs_basel_20261203")
    key = json.loads((root/"discovery_image_key.json").read_bytes())
    expected = (root/"locked_image_scores.json").read_bytes()
    # Original alphabetical handles also fix the order of the OpenCV calls.
    with tempfile.TemporaryDirectory(prefix="fuchs-r02-discovery-", dir="tmp") as d:
        folder = Path(d).resolve()
        for h, v in key.items():
            side = "a" if v["canvas"] >= 543000 else "b"
            original = (local/"opaque"/side/(h+".png")).read_bytes()
            candidate = png(masked((local/(str(v["canvas"])+".jpg")).read_bytes(), True))
            if candidate != original or sha(original) != v["sha256"]:
                raise ValueError("discovery derivative or mask differs")
            first(folder/side/(h+".png"), original)
        code = ("import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);"
                "import fuchs_masked_impressions as m;m.ROOT=Path(sys.argv[2]);m.calculate(m.ROOT)")
        subprocess.run([sys.executable, "-I", "-c", code, str(Path(__file__).resolve().parent), str(folder)], check=True)
        actual = (folder/"locked_image_scores.json").read_bytes()
    if json.loads(actual) != json.loads(expected):
        raise ValueError("discovery scores changed")
    data = json.loads(actual)
    return dict(raw_equal=actual==expected, expected_sha256=sha(expected), replay_sha256=sha(actual),
                verified_masks=len(key), cells=sum(map(len, data.values())), runtime=list(__import__(
                    "tools.fuchs_art_r02", fromlist=["RUNTIME"]).RUNTIME))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
