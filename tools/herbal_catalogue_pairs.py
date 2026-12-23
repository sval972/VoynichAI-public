"""External locator inventory only. Never resolve a reproduction or compare subjects.
Run with Python -I -B -S from root. Optional --write creates a NEW roster once.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as et
from zipfile import ZipFile

BASE = Path("literature/papers")
OUT = Path("literature/notes/BNF_HERBAL_LOCATORS_20261218.tsv")
# Shelfmark, finding aid, illustrated text. Exclude other works in the volume.
KEYS = [("Latin 17844", "000068839", "mdgte4806"),
        ("Latin 17848", "000068842", "mdgte4722"),
        ("Latin 6823", "000013456", "mdgte4687")]


def source(name, digest):
    p = BASE / ("BnF_Mandragore_202609_" + name)
    assert sha256(p.read_bytes()).hexdigest() == digest
    return ZipFile(p)


def table():
    with source("ListeEntites.xlsx", "0372803bd77a89c0815acc18ebafed28c24c24337a1af6a1bd37e72c0bc8dcb8") as z:
        strings = ["".join(x.itertext()) for _, x in et.iterparse(z.open("xl/sharedStrings.xml"))
                   if x.tag.endswith("}si")]
        out = {}
        index = {te: (ms, "FRBNFEAD" + fid) for ms, fid, te in KEYS}
        for _, row in et.iterparse(z.open("xl/worksheets/sheet5.xml")):
            if not row.tag.endswith("}row"):
                continue
            vals = {}
            for cell in row:
                col = cell.get("r")[0]
                v = cell.findtext("{*}v")
                if cell.get("t") == "s":
                    vals[col] = strings[int(v)]
            row.clear()
            if vals.get("G") not in index:
                continue
            assert (vals["B"], vals["A"]) == index[vals["G"]]
            uid = vals["D"]
            assert uid not in out and re.fullmatch(r"ark:/12148/cgfbt[a-z0-9]+", vals["C"])
            out[uid] = (vals["G"], vals["E"], vals["F"].startswith("Flore :"), vals["C"])
        return out


def count(pairs, clean):
    # Boolean list of sides, alternate recto then verso, including absent sides.
    full = sum(a and b for a, b in zip(clean[::2], clean[1::2]))
    assert full == len(pairs)
    edges = sum(a and b for a, b in zip(clean, clean[1:]))
    runs = [len(list(g)) for value, g in groupby(clean) if value]
    assert edges == sum(n - 1 for n in runs)
    dp = [0, 0]
    for a, b in zip(clean, clean[1:]):
        dp.append(max(dp[-1], dp[-2] + int(a and b)))
    assert dp[-1] == sum(n // 2 for n in runs)
    return (full, edges, dp[-1], max(runs, default=0))


def windows(leaves, single):
    # p=previous verso, q=query recto, a=answer verso, s=next recto.
    # Enforce different leaves even for the p and s foils of different offers.
    eligible = [k for k in leaves if set(range(2*k-1, 2*k+3)) <= single]
    chosen = []
    for k in eligible:
        if not chosen or k - chosen[-1] >= 3:
            chosen.append(k)
    best = Counter()
    for k in leaves:
        best[k] = max(best[k-1], best[k-3]+int(k in eligible))
    assert len(chosen) == best[leaves[-1]]
    assert len({i for k in chosen for i in range(k-1,k+2)}) == 3*len(chosen)
    return eligible, chosen


def main():
    assert __debug__ and sys.argv[1:] in ([], ["--write"])
    ud = table()
    lines = ["shelfmark\tleaf\trecto_UD\tverso_UD\tsole_flore_each\twindow\tdisjoint"]
    with source("EAD.zip", "689b61eef657b3210a2720b8de7d391afaabcc5c31f37ab3e701828099bd6dac") as z:
        for ms, fid, te in KEYS:
            xml = et.fromstring(z.read("Mandragore/Latin/FRBNFEAD" + fid + ".xml"))
            block, = xml.findall(".//c[@id='" + te + "']")
            locs = defaultdict(list)
            scans = defaultdict(set)
            ambiguous = set()
            spans = 0
            for item in block.findall("c"):
                uid = item.get("id")
                loc = item.findtext("did/unitid")
                plant = "".join(item.find("did/unittitle").itertext()).strip().startswith("Flore :")
                alt, name, tag, ark = ud.pop(uid)
                assert (alt, name, tag) == (te, loc, plant)
                m = re.fullmatch(r"f\. (\d+)([rv])", loc)
                if not m:
                    a, b = map(int, re.fullmatch(r"f\. (\d+)v-(\d+)r", loc).groups())
                    assert b == a + 1
                    ambiguous.update((2*a+1, 2*b))
                    spans += 1
                    continue
                key = 2*int(m[1]) + int(m[2] == "v")
                locs[key].append((ark, plant))
                for ref in item.findall("dao"):
                    scans[ref.get("href")].add(key)
            first, last = min(locs)//2, max(locs)//2
            leaves = range(first, last+1)
            single = {i for i, v in locs.items() if len(v) == 1 and v[0][1]} - ambiguous
            pairs = {n for n in leaves if {2*n, 2*n+1} <= single}
            aliases = set().union(*(s for s in scans.values() if len(s)>1))
            assert all(sum(i in v for v in scans.values()) == 1 for i in locs)
            use, chosen = windows(leaves, single - aliases)
            print("leafs without single-side entries, alias sides, pairs without aliases, windows, disjoint",
                  len(leaves) - len({i//2 for i in locs}), sorted(aliases),
                  len(pairs - {i//2 for i in aliases}), len(use), len(chosen))
            print(ms, "extent", first, last, "records", len(block.findall("c")), "Flore",
                  sum(p for vals in locs.values() for _, p in vals), "single-side records + spreads",
                  sum(map(len, locs.values())), spans, "density", sorted(Counter(map(len, locs.values())).items()),
                  "cross-side scan aliases", sum(len(s)>1 for s in scans.values()))
            for label, s in (("indexed",set(locs)), ("sole-flore",single)):
                by_leaf = {j for j in leaves if 2*j in s and 2*j+1 in s}
                vector = [k in s for k in range(2*first, 2*last+2)]
                print(label, len(s), "sides; both, all adjacent, max disjoint, longest run",
                      count(by_leaf, vector), "both with indexed predecessor & following clean in same mask",
                      sum(2*j-1 in s and 2*j+2 in s for j in by_leaf))
            for n in leaves:
                def ids(i):
                    return ",".join(sorted(a for a, _ in locs.get(i, []))) or "-"
                lines.append(f"{ms}\t{n}\t{ids(2*n)}\t{ids(2*n+1)}\t{int(n in pairs)}"
                             f"\t{int(n in use)}\t{int(n in chosen)}")
    assert not ud
    payload = ("\n".join(lines)+"\n").encode("ascii")
    if sys.argv[1:]:
        with OUT.open("xb") as f:
            f.write(payload)
    assert OUT.read_bytes().replace(b"\r\n", b"\n") == payload
    print("LF SHA256", sha256(payload).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    main()
