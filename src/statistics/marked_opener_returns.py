"""Exact return of a passage's opening word between two recorded end marks."""
from collections import Counter, defaultdict
from random import Random
from statistics import mean

from src.statistics.page_turn_repetition import native_edge


def ordinary(row):
    return (row["locus_type"] in ("P0", "P1") and row["locator"] in ("@", "+", "*")
            and not row["invalid_locus"] and "linked_fragment" not in row["line_analysis_exclusions"])


def observe(rows, audit):
    result = dict(group=rows[0]["folio_group"], page=rows[0]["page"], a=rows[0]["locus_number"],
                  b=rows[-1]["locus_number"], reason=None, opener=None, status="unknown",
                  complete=False, later="unknown", body=[])
    numbers = [r["locus_number"] for r in rows]
    if result["page"] == "f111r" and min(numbers) <= 14 <= max(numbers):
        result["reason"] = "masked"
    elif numbers != list(range(numbers[0], numbers[-1]+1)):
        result["reason"] = "coordinate_gap_or_reversal"
    elif any(not ordinary(r) for r in rows):
        result["reason"] = "role_or_link"
    elif any("%" in r["inline_annotations"] for r in rows[2:]):
        result["reason"] = "internal_start"
    if result["reason"]:
        return result
    lines = [native_edge(r)["words"] for r in rows[1:]]
    result["complete"] = all(lines)
    if not lines[0]:
        result["reason"] = "opening_line_uncertain"
        return result
    opening = lines[0][0]
    result["opener"] = opening
    subsequent = [w for line in lines[1:] if line for w in line]
    body = lines[0][1:] + subsequent
    def status(words, clear):
        found = any(w == opening for w in words) if audit else opening in set(words)
        return "yes" if found else ("no" if clear else "unknown")
    result.update(status=status(body, result["complete"]), later=status(subsequent, all(lines[1:])),
                  body=sorted(set(body)), reason=None if result["complete"] else "body_line_uncertain")
    return result


def collect(rows, split, audit):
    pages = defaultdict(list)
    for row in rows:
        group, page = row["folio_group"], row["page"]
        assert split[group]["split"] == row["split"] == "train" and page in split[group]["pages"]
        assert row["source_id"] in ("ZL", "IT")
        if group not in ("f1", "f116"):
            pages[row["source_id"], page].append(row)
    panels = {v: {} for v in ("ZL", "IT")}
    for (view, page), records in sorted(pages.items()):
        records.sort(key=lambda r: r["source_line_start"])
        anchors = [i for i,r in enumerate(records) if ordinary(r) and "$" in r["inline_annotations"]]
        for i,j in zip(anchors, anchors[1:]):
            event = observe(records[i:j+1], audit)
            key = (page, event["a"], event["b"])
            assert key not in panels[view]
            panels[view][key] = event
    return panels


def common(panels):
    left, right = panels["ZL"], panels["IT"]
    both = []
    for key in sorted(left.keys() & right.keys()):
        a, b = left[key], right[key]
        assert a["group"] == b["group"]
        same = a["opener"] is not None and a["opener"] == b["opener"]
        both.append(dict(group=a["group"], page=a["page"], a=a["a"], b=a["b"],
                         status=a["status"] if same and a["status"] == b["status"] else "unknown",
                         later=a["later"] if same and a["later"] == b["later"] else "unknown"))
    return both


def bounds(events, field="status"):
    counts = Counter(e[field] for e in events)
    size = len(events)
    return dict(n=size, yes=counts["yes"], no=counts["no"], unknown=counts["unknown"],
                lower=counts["yes"]/size if size else None,
                upper=1-counts["no"]/size if size else None)


def summarize(events):
    groups = sorted({r["group"] for r in events})
    deletions = {g: bounds([e for e in events if e["group"] != g]) for g in groups}
    result = bounds(events)
    eligible = result["n"] >= 40 and len(groups) >= 8
    outcomes = [result, *deletions.values()]
    def gate(status, side, sign):
        return (eligible and len({e["group"] for e in events if e["status"] == status}) >= 8
                and all(r[side] is not None and sign*(r[side]-.5) > 0 for r in outcomes))
    return dict(bounds=result, groups=len(groups), leave_one_out=deletions,
                fewer_than_half=gate("no","upper",-1), more_than_half=gate("yes","lower",1),
                later_multiline=bounds([e for e in events if e["b"]-e["a"] > 1], "later"))


def control(events, audit):
    pages = defaultdict(list)
    differences = defaultdict(list)
    for e in events:
        if e["complete"]:
            pages[e["page"]].append(e)
    own = 0
    for page in sorted(pages):
        panel = pages[page]
        if len(panel) < 2:
            continue
        frequency = Counter(r["opener"] for r in panel)
        for i, row in enumerate(panel):
            body = set(row["body"])
            hit = int(row["opener"] in body)
            own += hit
            foils = (sum(r["opener"] in body for j,r in enumerate(panel) if i != j) if audit
                     else sum(frequency[w] for w in body)-hit)
            differences[row["group"]].append(hit-foils/(len(panel)-1))
    means = [mean(differences[g]) for g in sorted(differences)]
    n = sum(map(len,differences.values()))
    out = dict(n=n, groups=len(means), actual=own, excess=mean(means) if means else None,
               interval=None, omission_min=None, passes=False)
    if len(means) >= 2:
        rng = Random(2354)
        draws = sorted(mean(rng.choices(means,k=len(means))) for _ in range(2000))
        low = min(mean(means[:i]+means[i+1:]) for i in range(len(means)))
        out.update(interval=[draws[49],draws[1949]], omission_min=low,
                   passes=n >= 40 and len(means) >= 8 and low > .05 and out["excess"] > .05 and draws[49] > 0)
    return out


def measure(rows, split, audit):
    panels = collect(rows, split, audit)
    common_rows = common(panels)
    summary = {"both": summarize(common_rows)}
    for view, panel in panels.items():
        events = list(panel.values())
        summary[view] = dict(**summarize(events), control=control(events, audit),
                             unmatched_geometry=len(panel)-len(common_rows),
                             reason=dict(Counter(e["reason"] or "clear" for e in events)))
    ledger = {v: [{k:t for k,t in e.items() if k != "body"} for e in panel.values()]
              for v,panel in panels.items()}
    return dict(summary=summary, ledger={**ledger,"both":common_rows})
