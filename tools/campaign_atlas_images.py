"""Select Yale images by complete canvas label, checking every depicted group."""
import hashlib
import json
from pathlib import Path
import re
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]


def safe_label(label, manifest):
    pattern = r"(\d+)([rv])(?: \(part\))?"
    panels = []
    for part in label.split(" and "):
        match = re.fullmatch(pattern, part)
        if not match:
            return False
        group, side = "f" + match[1], match[2]
        info = manifest.get(group, {})
        if info.get("split") not in {"train", "validation"}:
            return False
        panels.append(any(re.fullmatch(group + side + r"\d*", p) for p in info["pages"]))
    return all(panels)


def main():
    metadata = ROOT / "data/metadata"
    manifest = json.loads((metadata / "folio_split.json").read_bytes())
    canvases = json.loads((metadata / "yale_canvases.json").read_bytes())["canvases"]
    folder = ROOT / "data/images/E2360"
    folder.mkdir(exist_ok=True)
    requested = {"71r","71v and 72r","72v (part)","73r","73v","88r","99r","99v","100r",
                 "100v and 101r","101v (part)","101v (part) and 102r","102v (part)"}
    rows = []
    for canvas in canvases:
        label, = canvas["label"]["none"]
        if label not in requested:
            continue
        if not safe_label(label, manifest):
            raise ValueError(label)
        base = canvas["images"][0]["service"][0]["@id"]
        url = base + "/full/1400,/0/default.jpg"
        file = folder / (base.rsplit("/",1)[1] + ".jpg")
        if not file.exists():
            with urlopen(url, timeout=25) as response:
                data = response.read()
            if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
                raise ValueError("Incomplete JPEG")
            file.write_bytes(data)
        rows.append(dict(label=label, file=file.name, canvas=canvas["canvas_id"], url=url,
                         sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
        (folder / "manifest.json").write_bytes((json.dumps(rows, indent=2) + "\n").encode())
        print(label, file.name, flush=True)


if __name__ == "__main__":
    main()
