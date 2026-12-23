"""Separate editorial key preparation from the opaque opening predictor."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from html import unescape
from pathlib import Path
import json
import re
import sys

OUT = Path("results/preparation/herbal_degrees_20261203")
ORIGINAL = Path("literature/raw/MACER_DEGREES_20261203/baudet1845.htm")
CLASSES = ("none", "shared", "different")


def entries():
    html = ORIGINAL.read_text("utf-8")
    rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, re.S | re.I)
    assert len(rows) == 155
    def cells(row):
        return [" ".join(unescape(re.sub("<[^>]+>", " ", c)).split())
                for c in re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S | re.I)]
    for n in range(1, 33):
        latin_head, french_head = cells(rows[2 * n - 1])
        # The sixth Latin heading repeats V; the paired French cell says VI.
        if n == 6:
            assert latin_head == "V. PLANTAGO." and french_head.startswith("VI. ")
        else:
            assert latin_head.split(".")[0] == french_head.split(".")[0]
        latin, french = cells(rows[2 * n])
        assert latin and french
        yield n, latin, french


def ident(word):
    return sha256(("mac1845:frame:" + word).encode()).hexdigest()[:20]


def fields(text):
    return [ident(w) for w in re.findall(r"[^\W\d_]+", text.lower())]


def save(name, x):
    data = (json.dumps(x, indent=2, ensure_ascii=False) + "\n").encode()
    path = OUT / name
    if path.exists():
        assert path.read_bytes() == data
    else:
        path.write_bytes(data)


def predict(cases, grades):
    train = {i:x for i,x in cases.items() if i <= 16 and grades[i] in CLASSES}
    class_counts = Counter(grades[i] for i in train)
    def call(words, marker, width):
        return CLASSES[min(2, words[:width].count(marker))]
    def ordering(window_marker):
        width, marker = window_marker
        hits = Counter(grades[i] for i,x in train.items() if call(x,marker,width) == grades[i])
        recall = sum(Fraction(hits[c], class_counts[c]) for c in class_counts)
        return -recall, width, marker
    options = [(w, m) for w in (12,24,50) for m in {a for x in train.values() for a in x[:w]}]
    width, marker = min(options, key=ordering)
    def length_call(n):
        group = Counter(grades[i] for i,x in train.items() if len(x[:50])//10 == n//10)
        counts = group or class_counts
        return max(CLASSES, key=lambda c: counts[c])
    out = {}
    for i,x in cases.items():
        op = x[:50]
        others = iter(reversed([z for z in op if z != marker]))
        foil = [marker if z == marker else next(others) for z in op]
        assert Counter(foil) == Counter(op)
        out[i] = dict(opening=call(op,marker,width), baseline=length_call(len(op)),
                      later=call(x[50:100],marker,width), later_size=len(x[50:100]),
                      foil=call(foil,marker,width), foil_changed=foil!=op)
    return dict(trained=len(train), class_counts=class_counts,width=width,marker=marker,cases=out)


if __name__ == "__main__":
    op=sys.argv[1]
    if op == "opaque":
        save("opaque.json",{n:fields(latin)[:100] for n,latin,_ in entries()})
    elif op == "predict":
        cases={int(n):v for n,v in json.loads((OUT/"opaque.json").read_text()).items()}
        grades={int(n):v for n,v in json.loads((OUT/"calibration.json").read_text()).items()}
        assert set(grades)==set(range(1,17))
        save("predictions.json",predict(cases,grades))
    elif op in ("calibration-key","comparison-key"):
        if op=="comparison-key": assert (OUT/"predictions.json").exists()
        for n,latin,french in entries():
            if (n<=16) != (op=="calibration-key"): continue
            # The translator can also describe a degree much later in an entry.
            print(n, french[:285], " | ", [french[max(0,m.start()-70):m.end()+55] for m in re.finditer(r'degr[ée]',french,re.I)])
