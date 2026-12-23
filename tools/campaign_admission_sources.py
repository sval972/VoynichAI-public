"""Retain documentary sources. Only named method files can be downloaded."""
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1] / "literature/raw/campaign_w1"
REPOS = {
    "u2": ("Whitehatnetizen/voynich-investigation", {"generation_tournament.py", "generate_model.py"}),
    "slots": ("mzattera/v4j", {"SlotAlphabet.java"}),
    "human": ("danielgaskell/voynich", {"README.md"}),
}


def get(url):
    req = Request(url, headers={"User-Agent": "VoynichAI-research"})
    with urlopen(req, timeout=25) as response:
        return response.read()


def retain(folder, name, url):
    path = folder / name
    if not path.exists():
        data = get(url)
        path.write_bytes(data)
    return {"url": url, "file": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def repository(label, repo, targets):
    folder = ROOT / label
    folder.mkdir(parents=True, exist_ok=True)
    api = "https://api.github.com/repos/" + repo
    meta = retain(folder, "repository.json", api)
    info = json.loads((folder / meta["file"]).read_bytes())
    revision = retain(folder, "revision.json", api + "/commits/" + info["default_branch"])
    commit = json.loads((folder / revision["file"]).read_bytes())["sha"]
    tree = retain(folder, "tree.json", api + "/git/trees/" + commit + "?recursive=1")
    listing = json.loads((folder / tree["file"]).read_bytes())
    if listing["truncated"]:
        raise ValueError("Incomplete listing")
    rows = [meta, revision, tree]
    for entry in listing["tree"]:
        path = entry["path"]
        if path.split("/")[-1] in targets or path.lower() in {"license","license.md","license.txt"}:
            rows.append(retain(folder, path.split("/")[-1], f"https://raw.githubusercontent.com/{repo}/{commit}/{path}"))
    print(label, commit, info["license"], [r["file"] for r in rows[3:]], flush=True)
    return {"commit": commit, "licence_metadata": info["license"], "files": rows}


if __name__ == "__main__":
    for label, (repo, targets) in REPOS.items():
        result = repository(label, repo, targets)
        (ROOT / label / "manifest.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    url = "https://hydeandrugg.wordpress.com/2014/03/02/hoaxing-the-voynich-manuscript-part-7-producing-the-text/"
    folder = ROOT / "rugg"
    folder.mkdir(exist_ok=True)
    row = retain(folder, "procedure.html", url)
    (folder / "manifest.json").write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")
