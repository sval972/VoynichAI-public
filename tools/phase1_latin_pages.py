"""Allocate distinct, intact source windows to historical layout pages in source order."""
from collections import defaultdict
from itertools import groupby
from tools.phase1_latin_capacity import MODES, Naibbe, consumption, geometry, records, runs, save, seed_for


def support(trace,omit=None):
    layout = records("layout.jsonl")
    openings = records("opening_coordinates.jsonl")
    result = {}
    for w in ("IT","ZL"):
        lines = [r for r in layout if r["witness"] == w and seed_for("uncertainty",r["physical_group"])%4!=omit and
                 trace.get((r["page"],r["ordinal"]),(0,0))[0] >= 3]
        starts = [r for r in openings if r["witness"] == w and seed_for("uncertainty",r["physical_group"])%4!=omit
                  and all((r["page"],r["anchor"]+i) in trace for i in (1,2,3))
                  and trace[r["page"],r["anchor"]+1][1] > 1]
        result[w] = dict(lines=len(lines), groups=len({r["physical_group"] for r in lines}),
                         openings=len(starts), opening_groups=len({r["physical_group"] for r in starts}))
    return result


def allocation(name, spans=None, omissions=False):
    if spans is None:
        spans, _ = runs(name)
    cursor = run = 0
    ledger = []
    traces = defaultdict(dict)
    enc = Naibbe(seed_for("B3 page source capacity", name))
    random = enc.env["random"]
    for page, lines in groupby(geometry(), key=lambda r:r[0]):
        layout = list(lines)
        while run < len(spans):
            stock = spans[run][2][cursor:]
            # Keep the accepted book's RNG history when an input run is unusable.
            initial = random.getstate()
            used = {}
            trial = {}
            for mode in MODES:
                trace = {}
                out = consumption(stock,mode,layout,seed_for("B3 page source capacity",page,mode),
                                  enc if mode=="naibbe" else None,trace)
                if out["complete_lines"] != len(layout):
                    break
                used[mode] = out["input_consumed"]
                trial[mode] = trace
            if len(used) == len(MODES):
                stop = cursor + max(used.values())
                ledger.append(dict(page=page, run=run, start=cursor, stop=stop, used=used))
                for mode in MODES:
                    traces[mode].update(trial[mode])
                cursor = stop
                break
            random.setstate(initial)
            run += 1
            cursor = 0
        if run == len(spans):
            break
    for a,b in zip(ledger,ledger[1:]):
        assert a["run"] < b["run"] or (a["run"] == b["run"] and a["stop"] <= b["start"])
    result=dict(pages=len(ledger), rows=len(traces["plain"]), windows=ledger,
                distinct_reserved=sum(r["stop"]-r["start"] for r in ledger),
                consumed={m:sum(r["used"][m] for r in ledger) for m in MODES},
                support={m:support(traces[m]) for m in MODES})
    if omissions:
        result["omissions"]=[{m:support(traces[m],j) for m in MODES} for j in range(4)]
    return result


if __name__ == "__main__":
    book = {n:allocation(n) for n in ("Vitruvius","Livy","Sallust","Caesar","Tacitus")}
    save("page_windows.json",book)
    for n,r in book.items():
        print(n,r["pages"],r["rows"],r["distinct_reserved"],r["consumed"],
              {w:min(s[w]["lines"] for s in r["support"].values()) for w in ("IT","ZL")})
