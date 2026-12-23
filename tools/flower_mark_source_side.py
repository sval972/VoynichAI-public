"""E2383 historical calibration. This program has no Voynich input."""
from collections import Counter
from hashlib import file_digest
import argparse
import json
import zipfile

import cv2
import numpy as np

from tools.bleed_source_intake import ARCHIVE, FIT, HELD, ROOT, sides, visible


ARCHIVE_HASH = "c36a07dda1c501d0825cc33d400b315987d5a7052a7149786cf7fa5cbeb7c175"
OUT = ROOT / "results" / "E2383"


def features(ink, reverse, x, y):
    front = ink[y:y+64, x:x+64]
    search = reverse[y-8:y+72, x-8:x+72]
    mask = visible(front)
    if mask is None or search.shape != (80, 80):
        raise ValueError("Incomplete or uninformative challenge")
    kernel = mask.astype(np.float32) / mask.sum(dtype=np.float32)
    affinity = cv2.matchTemplate(search, front, cv2.TM_CCOEFF_NORMED).max()
    contrast = cv2.matchTemplate(np.maximum(search, 0), kernel, cv2.TM_CCORR).max()
    level = max(4, 0.5*np.median(front[mask]))
    supported = cv2.dilate((search >= level).astype(np.float32), np.ones((3, 3), np.uint8))
    coverage = cv2.matchTemplate(supported, kernel, cv2.TM_CCORR).max()
    return [float(affinity), float(np.log1p(contrast/front[mask].mean())), float(coverage)]


def observations(book, manuscripts):
    rows = []
    for ms in manuscripts:
        for side, front, back, windows in sides(book, ms):
            for x, y, band, label in windows:
                rows.append(dict(ms=ms, side=side, x=x, y=y, band=band, label=label,
                                 features=features(front, back, x, y)))
    return rows


def logistic(z):
    return 1/(1+np.exp(-np.clip(z, -40, 40)))


def fit(rows):
    data = [r for r in rows if r["label"] in ("crowded", "no_front")]
    counts = Counter((r["ms"], r["label"]) for r in data)
    w = np.array([1/counts[r["ms"], r["label"]] for r in data])
    w /= w.sum()
    x = np.array([r["features"] for r in data])
    y = np.array([r["label"] == "crowded" for r in data])
    center = w @ x
    spread = np.maximum(np.sqrt(w @ ((x-center)**2)), 1e-9)
    design = np.column_stack([np.ones(len(x)), (x-center)/spread])
    penalty = np.diag([0., 0.05, 0.05, 0.05])
    beta = np.zeros(4)
    for _ in range(40):
        p = logistic(design @ beta)
        gradient = design.T @ (w*(p-y)) + penalty @ beta
        curvature = design.T @ ((w*p*(1-p))[:, None]*design) + penalty
        step = np.linalg.solve(curvature, gradient)
        beta -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return dict(center=center.tolist(), spread=spread.tolist(), beta=beta.tolist())


def probability(model, row):
    x = (np.array(row["features"]) - model["center"]) / model["spread"]
    return float(logistic(model["beta"][0] + x @ model["beta"][1:]))


def calibrate(rows):
    held_out = []
    for ms in sorted({r["ms"] for r in rows}):
        model = fit([r for r in rows if r["ms"] != ms])
        for row in rows:
            if row["ms"] == ms and row["label"] == "no_front":
                held_out.append(probability(model, row))
    if len(held_out) != 75:
        raise ValueError("Development enrollment changed")
    cutoff = float(np.nextafter(sorted(held_out)[-2], 1.0))
    return dict(model=fit(rows), cutoff=cutoff)


def grade(rows):
    counts = Counter((r["label"], r["local"]) for r in rows)
    return {label: [counts[label, True], counts[label, True]+counts[label, False]]
            for label in ("no_front", "crowded", "clear")}


def main(mode):
    with ARCHIVE.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != ARCHIVE_HASH:
            raise ValueError("Changed ISOS archive")
    OUT.mkdir(exist_ok=True)
    frozen = OUT / "development.json"
    with zipfile.ZipFile(ARCHIVE) as book:
        if mode == "fit":
            data = observations(book, FIT)
            result = calibrate(data)
            frozen.write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
            print(json.dumps(result))
            return
        trained = json.loads(frozen.read_bytes())
        held = observations(book, HELD)
    for r in held:
        r["probability"] = probability(trained["model"], r)
        r["local"] = r["probability"] >= trained["cutoff"]
    totals = grade(held)
    by_ms = {ms: grade([r for r in held if r["ms"] == ms]) for ms in HELD}
    if [totals[k][1] for k in ("no_front", "crowded", "clear")] != [152, 152, 104]:
        raise ValueError("Held enrollment changed")
    passing = [ms for ms, g in by_ms.items() if 2*g["crowded"][0] >= g["crowded"][1]
               and g["no_front"][0] <= max(1, g["no_front"][1]/10)]
    passes = (20*totals["no_front"][0] <= 152 and 10*totals["crowded"][0] >= 7*152 and
              10*totals["clear"][0] >= 7*104 and len(passing) >= 8)
    result = dict(totals=totals, by_ms=by_ms, passing_ms=passing, passed=passes)
    print(json.dumps(result))
    (OUT / "historical.json").write_text(json.dumps(dict(**result, windows=held), indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("fit", "held"))
    main(parser.parse_args().mode)
