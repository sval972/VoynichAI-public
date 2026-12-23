"""E2399 private preparation, immutable mask/grade commitments and blind matrix."""
import hashlib
import json
import platform
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from tools.fuchs_transfer import attachments, predict
from tools.fuchs_transfer_encode import encode
from tools.fuchs_transfer_r02 import view


RUNTIME = ("3.13.15", "2.3.2", "4.13.0")
MASK_RULE = ("Present this crop alone under its random name. Keep it only if it shows "
             "only woodcut linework and blank paper. Whiten it if there are letters, numerals, "
             "rules, borders, ornaments, scanner background, rulers or colour targets, or other "
             "content. Judge visible content alone. Record the flag before any comparison.")
GIT_RECEIPT = "results/E2399/seals"


def runtime():
    actual = (platform.python_version(), np.__version__, cv2.__version__)
    if actual != RUNTIME:
        raise ValueError(f"unreviewed image runtime {actual}")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def first(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as writer:
        writer.write(raw)


def png(array):
    ok, data = cv2.imencode(".png", array)
    if not ok:
        raise ValueError("PNG encoding failed")
    return data.tobytes()


def crop_from(raw):
    image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None or image.shape[1] != 760:
        raise ValueError("760-pixel original derivative unavailable")
    h, w = image.shape
    return image[int(h*.17):int(h*.46), int(w*.26):int(w*.71)]


def derivative(canvas):
    from tools.fuchs_transfer_release_r02 import release
    release()
    if type(canvas) is not int or canvas <= 0:
        raise ValueError("invalid enrolled canvas")
    url = f"https://www.e-rara.ch/i3f/v20/{canvas}/full/760,/0/default.jpg"
    with urllib.request.urlopen(url, timeout=45) as response:
        return response.read()


def prepare(folder, secret, sources, fetch=derivative):
    """Custody only. Each source is (side, private page handle, canvas), all cuts enrolled."""
    runtime()
    mapping = {}
    for side, page, canvas in sources:
        if side not in {"a", "b"} or any((side, page) == (v["side"], v["page"]) for v in mapping.values()):
            raise ValueError("invalid source pool")
        opaque = encode(secret, "art-" + side, page)
        raw = fetch(canvas)
        first(folder/"private"/(opaque + ".jpg"), raw)
        crop = png(crop_from(raw))
        first(folder/"anonymous"/(opaque + ".png"), crop)
        mapping[opaque] = dict(side=side, page=page, canvas=canvas, derivative=sha(raw), crop=sha(crop))
    first(folder/"private"/"map.json", dump(mapping))
    return mapping


def masked(raw, keep):
    if type(keep) is not bool:
        raise ValueError("missing closed flag")
    crop = crop_from(raw)
    if not keep:
        return np.full_like(crop, 255)
    blur = cv2.GaussianBlur(crop, (0, 0), 6)
    return np.where(blur.astype(int) - crop > 27, 0, 255).astype(np.uint8)


def masks(folder, flags):
    mapping = json.loads((folder/"private"/"map.json").read_bytes())
    if set(flags) != set(mapping):
        raise ValueError("flag roster mismatch")
    bindings = {}
    for handle, source in sorted(mapping.items()):
        raw = (folder/"private"/(handle + ".jpg")).read_bytes()
        crop = (folder/"anonymous"/(handle + ".png")).read_bytes()
        if sha(raw) != source["derivative"] or sha(crop) != source["crop"] or crop != png(crop_from(raw)):
            raise ValueError("derivative or crop substituted")
        image = png(masked(raw, flags[handle]))
        first(folder/source["side"]/(handle + ".png"), image)
        bindings[handle] = dict(source, keep=flags[handle], masked=sha(image))
    first(folder/"private"/"flags.json", dump(bindings))


def commitment(case, evidence):
    """Commit this small digest outside private storage. Evidence includes fresh private nonce."""
    return dump(dict(case=case, sha256=sha(dump(evidence))))


def verify_git_receipt(revision, name, expected):
    if not re.fullmatch("[a-f0-9]{40}", revision) or not re.fullmatch("[a-z0-9-]+", name):
        raise ValueError("unbound release")
    path = GIT_RECEIPT + "/" + name + ".json"
    raw = subprocess.check_output(["git", "show", revision + ":" + path])
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], check=True)
    if raw.rstrip(b"\r\n") != expected:
        raise ValueError("seal differs from commit")


def manifest(folder):
    evidence = json.loads((folder/"private"/"flags.json").read_bytes())
    for side in ("a", "b"):
        actual = {p.stem for p in (folder/side).glob("*.png")}
        if actual != {h for h, v in evidence.items() if v["side"] == side}:
            raise ValueError("changed anonymous roster")
    for h, v in evidence.items():
        raw = (folder/"private"/(h + ".jpg")).read_bytes()
        crop = (folder/"anonymous"/(h + ".png")).read_bytes()
        art = (folder/v["side"]/(h + ".png")).read_bytes()
        if (sha(raw), sha(crop), sha(art)) != (v["derivative"], v["crop"], v["masked"]):
            raise ValueError("changed source bytes")
        if crop != png(crop_from(raw)) or art != png(masked(raw, v["keep"])):
            raise ValueError("invalid mask")
    return evidence


def matrix(folder, case, revision, committed, verify=verify_git_receipt):
    """Only the isolated art worker executes the original classifier on a/ and b/."""
    runtime()
    if manifest(folder) != committed["bindings"]:
        raise ValueError("mask binding differs")
    verify(revision, case + "-masks", commitment(case, committed))
    # The unmodified discovery script uses its module ROOT as its output directory.
    script = Path(__file__).resolve().with_name("fuchs_masked_impressions.py")
    code = ("import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);"
            "import fuchs_masked_impressions as m;m.ROOT=Path(sys.argv[2]);m.calculate(m.ROOT)")
    subprocess.run([sys.executable, "-I", "-c", code, str(script.parent), str(folder.resolve())], check=True)


def grade_manifest(originals):
    required = {"input", "print1", "print2", "print_key", "art_original", "art_key", "roster"}
    if set(originals) != required or any(not p.is_file() or not p.stat().st_size for p in originals.values()):
        raise ValueError("missing independent evidence")
    return {name: sha(p.read_bytes()) for name, p in originals.items()}


def bridge(folder, case, revision, committed_grades, originals, secret, roles, pages, matrix_revision, verify=verify_git_receipt):
    """Release only after all seven groups' originals and grades have been sealed."""
    runtime()
    if set(originals) != set(committed_grades["groups"]) or len(originals) != 7:
        raise ValueError("incomplete seven-group seal")
    for group, paths in originals.items():
        if grade_manifest(paths) != committed_grades["groups"][group]:
            raise ValueError("changed grade originals")
    verify(revision, "all-grades", commitment("all-grades", committed_grades))
    bindings = manifest(folder)
    rhs = {h: v["page"] for h, v in bindings.items() if v["side"] == "b"}
    lhs = {h: v["page"] for h, v in bindings.items() if v["side"] == "a"}
    if set(lhs.values()) != set(roles.values()) or set(roles) != {"A", "B"} or set(rhs.values()) != set(pages):
        raise ValueError("private page bridge differs from candidate frame")
    if case not in originals:
        raise ValueError("unbound group")
    fixed_input = json.loads(originals[case]["input"].read_bytes())
    fixed_roster = json.loads(originals[case]["roster"].read_bytes())
    if pages != fixed_input["pages"] or roles != fixed_roster["roles"] or bindings != fixed_roster["bindings"]:
        raise ValueError("unbound token input or role map")
    matrix_bytes = (folder/"locked_image_scores.json").read_bytes()
    # The isolated image worker commits the raw matrix before the bridge receives it.
    verify(matrix_revision, case + "-matrix", commitment(case, {"matrix":sha(matrix_bytes),"bindings":sha(dump(bindings))}))
    raw = json.loads(matrix_bytes)
    if set(raw) != set(lhs) or any(set(row) != set(rhs) for row in raw.values()):
        raise ValueError("matrix lost a frozen plate")
    matches = attachments({a: {b: score[0] for b, score in row.items()} for a, row in raw.items()})
    by_source = {lhs[a]: (None if b is None else encode(secret, "page", rhs[b])) for a, b in matches.items()}
    group = view(secret, pages)
    group["art"] = {r: by_source[p] for r, p in roles.items()}
    result = {"art": group["art"], "calls": predict(group)}
    first(folder/"predictions.json", dump(result))
    return result
