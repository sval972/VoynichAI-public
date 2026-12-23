"""Look for narrow aligned marks beside broader horizontal ink at page-survey scale."""

from collections import defaultdict
import json

import cv2
import numpy as np
from PIL import Image, ImageDraw
from tools.folio_margin_image_survey import WORK, roster


def candidates(row, *, exterior=False):
    gray = np.asarray(Image.open(WORK / (row["id"] + ".jpg")).convert("L"))
    # Use darkness relative to the local vellum and keep faint symbols available in the photo survey.
    ink = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 41, 18
    )
    if exterior:
        smooth = cv2.GaussianBlur(gray, (3, 3), 0.65)
        ink = cv2.adaptiveThreshold(
            smooth, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 41, 17
        )
    merged = cv2.morphologyEx(
        ink, cv2.MORPH_CLOSE, np.ones((2, 3 if exterior else 4), np.uint8)
    )
    _, _, stats, _ = cv2.connectedComponentsWithStats(merged)
    shapes = [
        (int(x), int(y + h / 2), int(w), int(h))
        for x, y, w, h, a in stats[1:]
        if 3 <= h <= 22 and w >= 2 and a >= 9
    ]
    page_h, page_w = gray.shape
    nearby = defaultdict(list)
    for x, y, w, h in shapes:
        if 18 <= w <= 190:
            nearby[y // 9].append((x, y, w, h))
    marks = []
    for x, y, w, h in shapes:
        if w > 15 or h < 4 or y < 25 or y > page_h - 25 or x < 5 or x > page_w - 12:
            continue
        near = [
            p
            for k in (y // 9 - 1, y // 9, y // 9 + 1)
            for p in nearby[k]
            if abs(p[1] - y) <= 6
        ]
        for direction in (1, -1):
            gaps = [u - x - w if direction == 1 else x - u - v for u, _, v, _ in near]
            if not any(8 <= g <= (135 if exterior else 88) for g in gaps) or any(
                -3 <= g < 8 for g in gaps
            ):
                continue
            if exterior:
                # A page-edge candidate needs an open gap before the next word
                # and very little ink on its OUTSIDE over the same line height.
                lo, hi = (x - 50, x - 3) if direction == 1 else (x + w + 3, x + w + 50)
                outside = ink[max(0, y - 5) : y + 6, max(0, lo) : min(page_w, hi)]
                if outside.size and np.mean(outside > 0) > 0.055:
                    continue
                if (
                    x > page_w * 0.45
                    and direction == 1
                    or x < page_w * 0.55
                    and direction == -1
                ):
                    continue
            marks.append((x + w // 2, y, direction))
    ranked = []
    for slope in (
        (-0.12, -0.08, -0.04, 0, 0.04, 0.08, 0.12)
        if exterior
        else (-0.06, -0.03, 0, 0.03, 0.06)
    ):
        bins = defaultdict(list)
        for x, y, direction in marks:
            for offset in (0, 5):
                bins[int((x - y * slope + offset) // 10), direction, offset].append(
                    (x, y)
                )
        for (_, d, _), points in bins.items():
            # Count separate baselines. Break at gaps exceeding six typical written lines.
            kept = []
            for pt in sorted(points, key=lambda p: p[1]):
                if kept and pt[1] - kept[-1][1] > 115:
                    if len(kept) >= 4:
                        ranked.append((len(kept), d, kept))
                    kept = []
                if not kept or pt[1] - kept[-1][1] >= 11:
                    kept.append(pt)
            if len(kept) >= 4:
                ranked.append((len(kept), d, kept))
    return max(ranked, default=(0, 0, []))


def run(exterior=False):
    rows = []
    for r in roster():
        n, d, pts = candidates(r, exterior=exterior)
        rows.append(dict(id=r["id"], label=r["label"], count=n, side=d, points=pts))
    rows.sort(key=lambda r: -r["count"])
    prefix = "outer" if exterior else ""
    (WORK / (prefix + "rank.json")).write_text(
        json.dumps(rows, indent=1), encoding="utf8"
    )
    for start in range(0, min(72, len(rows)), 12):
        sheet = Image.new("RGB", (1440, 900), "white")
        draw = ImageDraw.Draw(sheet)
        for j, r in enumerate(rows[start : start + 12]):
            if not r["points"]:
                continue
            gray = Image.open(WORK / (r["id"] + ".jpg"))
            x, y = (j % 6) * 240, (j // 6) * 450
            draw.text((x, y + 2), f"{r['label'][:16]}   {r['count']}", fill="black")
            for i, (cx, cy) in enumerate(r["points"][:20]):
                # Center only. Compare marks; exclude neighboring prose context.
                pic = gray.crop((cx - 8, cy - 9, cx + 8, cy + 9)).resize((32, 36))
                sheet.paste(pic, (x + i % 4 * 46, y + 20 + i // 4 * 45))
        sheet.save(WORK / f"{prefix}cand{start // 12}.jpg", quality=94)
    print([(r["label"], r["count"]) for r in rows[:32]])
    print(
        "Controls",
        [(r["label"], r["count"]) for r in rows if r["label"] in ("49v", "76r")],
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--exterior", action="store_true")
    run(parser.parse_args().exterior)
