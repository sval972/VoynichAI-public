"""E2378. Native input is reduced to per-witness agreement masks only."""

from contextlib import closing
from functools import lru_cache
from hashlib import sha256
from itertools import groupby, permutations
import json
from pathlib import Path
import re
import sys

from tools.f49_tally import MANIFEST, connect
from tools.f58_column_opportunity import units

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "literature/raw/MARGIN_COLUMN"
SIGNS = ("Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius")
PAGES = ("f72r3", "f72v3", "f72v2", "f72v1", "f73r", "f73v")
PLANETS = ("Jupiter", "Venus", "Mercury", "Mars", "Saturn")
GLYPHS = "\u2643\u2640\u263f\u2642\u2644"
KEYS = list(permutations(range(5)))  # observed code -> source planet
ALL = (1 << len(KEYS)) - 1
PAIRS = {
    (o, p): sum(1 << i for i, key in enumerate(KEYS) if key[o] == p)
    for o in range(5)
    for p in range(5)
}
CIPHER = (3, 4, 1, 0, 2)  # planet -> arbitrary opening code
EXPECTED = sum(
    1 << i for i, k in enumerate(KEYS) if all(k[CIPHER[j]] == j for j in range(5))
)


def verified(name, digest):
    path = RAW / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Source changed: {name}")
    return path


def robbins():
    html = verified(
        "ptolemy_terms_book1.html",
        "39222a252fa86724ebf6be2a7acdeaf10fa237a04acf089aef86f8a76b4fbd9e",
    ).read_text("utf8")
    out = []
    for heading in ("Terms according to the Egyptians.", "Terms according to Ptolemy."):
        table = html.split(heading, 1)[1].split("<TABLE>", 1)[1].split("</TABLE>", 1)[0]
        data = {}
        for row in re.findall(r"<TR>(.*?)</TR>", table, re.S):
            cells = [c.strip() for c in re.findall(r"<TD\b[^>]*>(.*?)</TD>", row, re.S)]
            if cells and cells[0] in SIGNS:
                data[cells[0]] = tuple(
                    (GLYPHS.index(g), int(n)) for g, n in (c.split() for c in cells[1:])
                )
        out.append([data[s] for s in SIGNS])
    return out


def riley():
    sys.path.insert(0, str(ROOT / "environments/E560_pypdf610"))
    from pypdf import PdfReader

    pdf = PdfReader(
        verified(
            "valens_riley_anthologies.pdf",
            "0581d4cd17ff899becf1915aef3c01a9c2c35a0b2abb1bbcadd9e3f310e40b9c",
        )
    )
    text = " ".join(" ".join(pdf.pages[i].extract_text() for i in (5, 6, 7)).split())
    rows = []

    def starts(s):
        return re.search(r"The first \d+\xb0 (?:of|in) " + s + " belong", text).start()

    for sign, next_sign in zip(SIGNS, SIGNS[1:] + ("Capricorn",)):
        section = text[starts(sign) : starts(next_sign)]
        pattern = (
            r"(\d+)\xb0(?: of \w+)?[,]? (?:belong(?:s)?|fall) to ("
            + "|".join(PLANETS)
            + ")"
        )
        row = tuple(
            (PLANETS.index(planet), int(n))
            for n, planet in re.findall(pattern, section)
        )
        if len(row) != 5 or sum(n for _, n in row) != 30:
            raise ValueError(f"Inspect Valens transcription for {sign}: {row}")
        rows.append(row)
    return rows


def masks():
    scope = json.loads(MANIFEST.read_bytes())
    data = []
    with closing(connect()) as db:
        for page in PAGES:
            group = page[:3]
            entry = scope[group]
            if (
                entry["split"] not in ("train", "validation")
                or page not in entry["pages"]
            ):
                raise ValueError("Protected input")
            rows = {}
            for wit, raw in db.execute(
                """SELECT source_id,record_json FROM loci WHERE page=? AND folio_group=?
                AND split=? AND locus_type='Lz' AND source_id IN ('IT','ZL')""",
                (page, group, entry["split"]),
            ):
                r = json.loads(raw)
                first = (
                    units(r["segments"][0])
                    if r["segments"] and not r["invalid_locus"]
                    else ()
                )
                rows.setdefault(int(r["locus_number"]), {})[wit] = first[:1]
            if len(rows) != 30:
                raise ValueError("Incomplete registered panel")
            bands = []
            for _, block in groupby(enumerate(sorted(rows)), lambda x: x[1] - x[0]):
                bands.append(
                    tuple(
                        bool(rows[n].get("IT"))
                        and rows[n].get("IT") == rows[n].get("ZL")
                        for _, n in block
                    )
                )
            data.append(tuple(bands))
    return data


def expand(row):
    seq = tuple(p for p, n in row for _ in range(n))
    if len(seq) != 30:
        raise ValueError("Malformed degree row")
    return seq


def fixture(row, mask, reverse):
    seq = expand(row)
    if reverse:
        seq = seq[::-1]
        seq = seq[7:] + seq[:7]
    offset = 0
    bands = []
    for usable in mask:
        bands.append(
            tuple(
                CIPHER[seq[offset + i]] if ok else None for i, ok in enumerate(usable)
            )
        )
        offset += len(usable)
    return tuple(bands)


@lru_cache(maxsize=80000)
def band_keys(observed, piece):
    result = 0
    for direction in (piece, piece[::-1]):
        doubled = direction * 2
        for j in range(len(piece)):
            possible = ALL
            for i, code in enumerate(observed):
                if code is not None:
                    possible &= PAIRS[code, doubled[j + i]]
                    if not possible:
                        break
            result |= possible
    return result


def panel_keys(reference, observed):
    seq = expand(reference) * 2
    result = 0
    for ordered in permutations(observed):
        for start in range(30):
            pos = start
            possible = ALL
            for band in ordered:
                possible &= band_keys(band, seq[pos : pos + len(band)])
                if not possible:
                    break
                pos += len(band)
            result |= possible
    return result


def protocols(egypt, alternative, valens):
    yield "Egyptian", egypt
    yield "Valens", valens
    yield "alternative", alternative
    for i in range(1, 6):
        yield f"sign_shift_{i}", egypt[i:] + egypt[:i]
    yield "six_each", [tuple((p, 6) for p, n in row) for row in egypt]
    yield "swap_terms_2_3", [(r[0], r[2], r[1], r[3], r[4]) for r in egypt]
    yield (
        "move_first_boundary",
        [((r[0][0], r[0][1] + 1), (r[1][0], r[1][1] - 1), *r[2:]) for r in egypt],
    )


def grade(reference, panels):
    fit = joint = ALL
    counts = []
    for i, (row, observed) in enumerate(zip(reference, panels, strict=True)):
        keys = panel_keys(row, observed)
        counts.append(keys.bit_count())
        joint &= keys
        if i < 4:
            fit &= keys
    return dict(
        panel_keys=counts,
        fit_keys=fit.bit_count(),
        joint_keys=joint.bit_count(),
        expected_fit_only=fit == EXPECTED,
        support=fit.bit_count() == 1 and joint != 0,
    )


def main():
    egypt, other = robbins()
    historical = riley()
    mask = masks()
    res = {}
    for name, rows in protocols(egypt, other, historical):
        for reverse in (False, True):
            panel = [
                fixture(row, m, reverse) for row, m in zip(rows, mask, strict=True)
            ]
            res[f"{name}/{int(reverse)}"] = grade(egypt, panel)
    out = ROOT / "results/E2378"
    out.mkdir(exist_ok=True, parents=True)
    (out / "calibration.json").write_text(
        json.dumps(res, indent=2) + "\n", encoding="utf8"
    )
    print([(k, v["fit_keys"], v["joint_keys"]) for k, v in res.items()])


if __name__ == "__main__":
    main()
