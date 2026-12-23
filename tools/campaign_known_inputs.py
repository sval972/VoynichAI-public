"""Pin the author's two encoder examples and published U2 configuration sheet."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ("greshko/naibbe-cipher","f2675ec5dd275268bc64dd48ea64fc0e0e9827a2","input/examples/divina_commedia.txt","data/raw/LR007_naibbe/03_tree.json"),
    ("greshko/naibbe-cipher","f2675ec5dd275268bc64dd48ea64fc0e0e9827a2","input/examples/nathist_book16.txt","data/raw/LR007_naibbe/03_tree.json"),
    ("Whitehatnetizen/voynich-investigation","ccd5db0884adf356cd9b9c9be3f2cda3507ee86d","results/generation_tournament.json","literature/raw/campaign_w1/u2/tree.json"),
)


def main():
    folder = ROOT / "data/raw/campaign_known_inputs"
    folder.mkdir(exist_ok=True)
    rows = []
    for repo, commit, target, tree in SOURCES:
        expected, = [e for e in json.loads((ROOT/tree).read_bytes())["tree"] if e["path"]==target]
        url = f"https://raw.githubusercontent.com/{repo}/{commit}/{target}"
        file = folder / target.split("/")[-1]
        if file.exists():
            data = file.read_bytes()
        else:
            with urlopen(url,timeout=25) as response:
                data = response.read()
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if blob != expected["sha"]:
            raise ValueError("Upstream tree mismatch")
        if not file.exists():
            file.write_bytes(data)
        row = dict(url=url, commit=commit, file=file.name, sha256=hashlib.sha256(data).hexdigest())
        if repo.startswith("Whitehat"):
            # Only the published configuration is admitted from this document.
            doc = json.loads(data)
            row["published_config"] = (doc.get("config") or doc).get("u2_config")
            if row["published_config"] is None:
                row["published_config"] = next(v["u2_config"] for v in doc.values() if isinstance(v,dict) and "u2_config" in v)
        rows.append(row)
    out = ROOT / "results/E2359/admission/known_inputs.json"
    out.write_bytes((json.dumps(rows,indent=2)+"\n").encode())
    print([(r["file"],r.get("published_config")) for r in rows])


if __name__ == "__main__":
    main()
