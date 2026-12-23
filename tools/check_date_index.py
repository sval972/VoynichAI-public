"""Read only assigned synthetic receipts and local methods notes. No scientific imports."""
from collections import Counter
from csv import DictReader
from fractions import Fraction as Q
from math import fsum
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "reports" / "material_date"


def rows(name):
    with (ROOT / (name + ".tsv")).open(encoding="utf-8", newline="") as f:
        yield from DictReader(f, delimiter="\t")


def validate():
    if not __debug__:
        raise RuntimeError("run with checks enabled")
    flags = [(10,) + (0,) * 9, (1,) * 10, (6, 4) + (0,) * 8,
             (6,) + (1,) * 4 + (0,) * 5]
    assert [sum(bool(x) for x in v) for v in flags] == [1, 10, 2, 5]
    for v in flags:
        assert len(v) == 10 and sum(v) == 10 and max(v) <= 10
    for n in range(2, 21):
        a = Q(1, n)
        same = sum((int(i == 0)-a)**2 for i in range(n))
        assert (same, 1+n*a*a) == (1-a, 1+a)

    reg = [x for x in rows("regions") if (x["level"], x["method"]) == ("68", "density")]
    assert len(reg) == len({(x["shape"], x["s"], x["step"], x["y"]) for x in reg}) == 80
    assert sum(int(x["pieces"]) > 1 for x in reg) == 21
    fields = ("shape", "s", "step", "analysis", "level", "method")
    fixed = {}
    for x in rows("years"):
        key = tuple(x[f] for f in fields)
        y = fixed.setdefault(key, {})
        t = int(x["t"])
        assert t not in y
        y[t] = float(x["coverage"])
    assert len(fixed) == 192
    seen = Counter()
    for x in rows("coverage"):
        key = tuple(x[f] for f in fields)
        y = fixed[key]
        assert set(y) == set(range(101))
        g = x["generating"]
        assert g in {"uniform", "ramp"}
        seen[key, g] += 1
        weights = [1 if g == "uniform" else i+1 for i in range(101)]
        avg = fsum(w*y[i] for i, w in enumerate(weights))/sum(weights)
        assert abs(avg - float(x["coverage"])) < 1e-12
        if g == x["analysis"]:
            assert abs(avg - float(x["posterior_mass"])) < 1e-12
        if key == ("reverse", "2", "0", "uniform", "95", "shortest") and g == "uniform":
            assert round(avg, 6) == .961864 and round(y[100], 6) == .868224
    assert len(seen) == 384 and set(seen.values()) == {1}

    pop = {int(x["k"]): x for x in rows("population")}
    assert set(pop) == set(range(25))
    limits = {x["design"]: x for x in rows("limits")}
    assert set(limits) == {"uniform", "replacement", "paired", "subset"}
    for d, expected in zip(("uniform", "replacement", "paired", "subset"), (11, 12, 16, 19)):
        x = limits[d]
        col = d + "_high" if d in ("paired", "subset") else d
        miss = [Q(pop[i][col]) for i in range(25)]
        assert [i for i, p in enumerate(miss) if p > Q(1, 20)] == list(range(expected+1))
        assert int(x["limit_after_zero"]) == expected
        assert Q(x["minimum_coverage"]) == 1 - max(miss[expected+1:])

    ledger = (ROOT / "BENCHMARK_SOURCES.md").read_text(encoding="utf-8")
    assert len(set(re.findall(r"`([0-9a-f]{64})`", ledger))) == 13
    for f in ROOT.glob("*.md"):
        for path in re.findall(r"\]\(([^)]+)\)", f.read_text(encoding="utf-8")):
            if not path.startswith(("https:", "http:", "#")):
                assert (ROOT / path.split("#")[0]).is_file(), (f.name, path)
    print("Synthetic index OK: 80 sets, 384 weighted comparisons, 4 limits, K examples, local links")
    print("13 distinct passage digest labels. No external source revalidation.")


if __name__ == "__main__":
    validate()
