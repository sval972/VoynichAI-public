"""Read one approved aggregate audit and print a report. No study imports or writes."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
INVENTED = "ef9975d7adff9c836446e106710805e85854b64c94f11a088469b89cb8720844"
ARMS = ("full", "cycle", "wrong_only", "switched", "shuffled", "outside")
VIEWS = ("IT", "ZL")
CUT = math.log(20)


def require(ok):
    if not ok:
        raise ValueError("incomplete evidence")


def compact(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def check_seal(raw, seal, expected):
    require(seal == expected.encode("ascii") and hashlib.sha256(raw).hexdigest() == expected)


def read_summary(test, expected):
    require(re.fullmatch("[0-9a-f]{64}", expected))
    require((expected == INVENTED) == test)
    folder = ROOT / ("tmp/artificial-seneca-pressure-v1" if test else
                     "results/request_ledgers/phase1-seneca-cycle-methods-r01")

    def read(name, bound):
        path = folder / name
        require(path.resolve(strict=True) == path and path.is_file())
        require(path.stat().st_size <= bound)
        return path.read_bytes()

    seal = read("audit.seal", 64)
    raw = read("audit.json", 1024 * 1024)
    check_seal(raw, seal, expected)
    if test:
        try:
            check_seal(raw, seal + b"\n", expected)
        except ValueError:
            pass
        else:
            raise ValueError("unexpected seal accepted")
    obj = json.loads(raw)
    require(raw == compact(obj))
    fields = {"stage", "parent", "artifacts", "resources", "cpu"}
    require(set(obj) == fields | ({"templates", "metrics"} if test else set()))
    require(obj["stage"] == "audit" and re.fullmatch("[0-9a-f]{64}", obj["parent"]))
    return obj["artifacts"]


def count(n, upper):
    return type(n) is int and 0 <= n <= upper


def passed(view):
    return view["minimum"] is not None and view["minimum"] >= CUT


def admitted(row):
    return row["views"]["IT"]["call"] if row["admitted"] else None


def accurate(view):
    return view["call"] == "L" and view["exact"] >= 116


def validate_row(r):
    cycle = r["arm"] == "cycle"
    keys = {"arm", "index", "views", "admitted", "pairs", "base", "certificate", "accurate"}
    require(set(r) == keys | ({"material", "paired", "changed"} if cycle else set()))
    require(r["arm"] in ARMS and count(r["index"], 12) and r["index"] > 0)
    require(count(r["pairs"], 115) and set(r["views"]) == set(VIEWS))
    views = list(r["views"].values())
    for v in views:
        require(set(v) == {"call", "base", "minimum", "certificate", "exact", "wrong", "abstain"})
        require(v["call"] in (None, "L", "F") and type(v["base"]) is bool)
        require(all(count(v[k], 144) for k in ("exact", "wrong", "abstain")))
        require(v["exact"] + v["wrong"] + v["abstain"] == 144)
        if v["call"] is None:
            require(not v["base"] and v["abstain"] == 144)
        gap = v["minimum"]
        if v["call"] and r["pairs"]:
            require(type(gap) in (int, float) and math.isfinite(gap))
        else:
            require(gap is None)
        require(v["certificate"] is (v["base"] and passed(v)))
    joined = views[0]["call"] is not None and views[0]["call"] == views[1]["call"]
    require(r["admitted"] is joined)
    require(r["base"] is (joined and all(v["base"] for v in views)))
    require(r["certificate"] is (r["base"] and all(map(passed, views))))
    require(r["accurate"] is all(map(accurate, views)))
    if cycle:
        require(set(r["changed"]) == set(VIEWS))
        require(all(count(x, 134) for x in r["changed"].values()))
        require(r["material"] is all(x >= 29 for x in r["changed"].values()))


def decision(s):
    if s["false_certificates"] or s["inaccurate"]:
        return "end candidate"
    if min(s["certified"], s["materially_paired"]) < 9 or s["negative_admissions"]:
        return "park"
    return "consider multi-author replication"


def reconcile(a):
    require(set(a) == {"rows", "summary", "outcome"})
    require(type(a["rows"]) is list and len(a["rows"]) == 72)
    arms = {name: {} for name in ARMS}
    for r in a["rows"]:
        validate_row(r)
        group = arms[r["arm"]]
        require(r["index"] not in group)
        group[r["index"]] = r
    require(all(set(g) == set(range(1, 13)) for g in arms.values()))
    groups = {name: [g[i] for i in range(1, 13)] for name, g in arms.items()}
    full, cycle = groups["full"], groups["cycle"]
    for f, c in zip(full, cycle, strict=True):
        require(all(f["views"][v]["call"] == c["views"][v]["call"] for v in VIEWS))
        require(c["paired"] is (c["material"] and f["certificate"]))
    negatives = [r for arm in ARMS[2:] for r in groups[arm]]
    qualified = [r for r in full if r["certificate"]]
    accepted = [r for r in full if admitted(r)]
    material = [r for r in cycle if r["material"]]
    paired = [r for r in material if r["paired"]]
    cleared = [r for r in paired if r["base"]]
    s = dict(
        certified=len(qualified), base=sum(r["base"] for r in full),
        inaccurate=sum(not r["accurate"] for r in qualified),
        false_certificates=sum(r["certificate"] for r in negatives + cycle),
        negative_admissions=sum(bool(admitted(r)) for r in negatives),
        material=len(material), materially_paired=len(paired),
        material_base=sum(r["base"] for r in material),
        paired_base=len(cleared), paired_base_blocked=sum(not r["certificate"] for r in cleared),
        admitted_genuine=len(accepted), inaccurate_admitted=sum(not r["accurate"] for r in accepted))
    require(compact(s) == compact(a["summary"]) and decision(s) == a["outcome"])
    return groups, s


def fraction(n, d):
    return f"{n}/{d}" if d else "none eligible"


def yn(value):
    return "Y" if value else "N"


def screens(r, name):
    views = r["views"]
    cells = [views[name]] if name else list(views.values())
    result = views[name] if name else r
    call = result["call"] if name else admitted(r)
    if not call:
        return "—"
    extra = yn(all(map(passed, cells))) if r["pairs"] else "empty"
    return f"{call} {yn(result['base'])} {extra} {yn(result['certificate'])}"


def tally(r, name):
    v = r["views"][name]
    return f"{v['exact']}/{v['wrong']}/{v['abstain']}"


def totals(rows, name):
    flags = [r["views"][name] if name else r for r in rows]
    admissions = sum(bool(x["call"]) if name else x["admitted"] for x in flags)
    base = sum(x["base"] for x in flags)
    cert = sum(x["certificate"] for x in flags)
    return f"{admissions} / {base} / {cert} (−{base-cert})"


def render(a, test, digest):
    groups, s = reconcile(a)
    full = groups["full"]
    negative = [r for k in ARMS[2:] for r in groups[k]]
    adverse = groups["cycle"] + negative
    out = ["# Invented report layout only" if test else "# Seneca late alphabet change test",
           "", f"Sealed audit SHA-256 `{digest}`.", "", f"**Decision — {decision(s)}.**",
           "", "A genuine offer needs the same admitted language and both screens in both views. "
           "Nine of twelve must certify. Each certified genuine must be Latin with at least 116 of 144 "
           "letters correct separately in IT and ZL. A single inaccurate genuine certificate or any "
           "adverse certificate ends the candidate. Other misses park the rule. Incomplete evidence "
           "is inconclusive.", "",
           "Full offers are genuine. The cycle changes the alphabet only on the final passage, "
           "with the original letters as answers. Wrong-only offers provide only French. "
           "Switched offers change the alphabet from admission onward. Shuffled offers rearrange "
           "each block separately and use the rearranged letters for the descriptive grade. "
           "Outside offers are Italian with only Latin and French available.", "",
           f"- Genuine certificates {s['certified']}/12. Inaccurate among these "
           f"{fraction(s['inaccurate'], s['certified'])}.",
           f"- Adverse certificates {s['false_certificates']}/60, including short cycles. "
           f"Joint admissions on noncycle negatives {s['negative_admissions']}/48. Both must be zero.",
           f"- Material cycles paired to certified genuine offers {s['materially_paired']}/12. "
           "At least nine are required.", "",
           "## Same offers with and without the additional screen", "",
           "Each cell gives admissions / four-rival passes / final certificates "
           "(loss from adding the exchange screen). Each column uses its own denominator N. "
           "The last two rows overlap the individual arms.", "",
           "|Arm|N|IT|ZL|Joint|", "|---|---:|---|---|---|"]
    for label, rows in [*groups.items(), ("Noncycle negatives", negative), ("All adverse", adverse)]:
        out.append(f"|{label}|{len(rows)}|" + "|".join(totals(rows, v) for v in (*VIEWS, None)) + "|")
    out.extend(["", "Every admission in the four noncycle negative arms is a false call in its column. "
                "Cycles share the genuine admissions by design. A certificate on any adverse arm is false. "
                "The joint column requires matching admissions. Neither view supplies independent replication.",
                "", "## Accuracy on every admitted genuine offer", "",
                "This stricter check includes admissions that failed a screen. Each view uses its own "
                "admissions. Joint accuracy requires Latin and at least 116 letters in both views.", ""])
    for name in (*VIEWS, None):
        chosen = [r for r in full if (r["views"][name]["call"] if name else admitted(r))]
        ok = sum(accurate(r["views"][name]) if name else r["accurate"] for r in chosen)
        wrong = sum((r["views"][name]["call"] if name else admitted(r)) != "L" for r in chosen)
        badcert = sum((r["views"][name]["certificate"] and not accurate(r["views"][name]))
                      if name else (r["certificate"] and not r["accurate"]) for r in chosen)
        out.append(f"- {name or 'Joint'} admitted {len(chosen)}/12. Accurate {fraction(ok, len(chosen))}. "
                   f"Wrong-language calls {wrong}. Inaccurate certificates {badcert}.")
    out.extend(["", "## Material changes", "",
                f"Material cycles {s['material']}/12 changed at least 29 of 134 forecast positions "
                "in each view. Paired means material and linked to a certified genuine offer.", "",
                f"- material_base = {s['material_base']} among {s['material']} material cycles.",
                f"- paired_base = {s['paired_base']} among {s['materially_paired']} paired cycles.",
                f"- paired_base_blocked = {s['paired_base_blocked']} among {s['paired_base']} "
                "paired cycles clearing the base screen.", ""])
    if not s["material_base"]:
        out.append("No material cycle cleared the base screen. Incremental protection was not demonstrated.")
    if not s["paired_base"]:
        out.append("No material paired cycle cleared base. This study gives no evidence about the added exchange screen.")
    out.extend(["", "## All 72 offers", "",
                "Screen columns give language (L Latin or F French), four-rival base, added exchanges, "
                "and certificate in order. Y means pass, N means fail, empty means no eligible exchange "
                "and cannot certify. A dash means no admission in that column. E/W/A counts exact, wrong "
                "and abstained letters out of 144. Changes show IT and ZL separately out of 134. "
                "Material and paired apply to cycles only.", "",
                "|Arm|No.|Pairs|IT screens|IT E/W/A|ZL screens|ZL E/W/A|Joint screens|Changes IT/ZL|Material|Paired|",
                "|---|---:|---:|---|---|---|---|---|---|---|---|"])
    for arm, rows in groups.items():
        for r in rows:
            cells = [arm, str(r["index"]), str(r["pairs"])]
            for v in VIEWS:
                cells.extend([screens(r, v), tally(r, v)])
            cells.append(screens(r, None))
            if arm == "cycle":
                cells.extend(["/".join(str(r["changed"][v]) for v in VIEWS),
                              yn(r["material"]), yn(r["paired"])])
            else:
                cells.extend(["—"] * 3)
            out.append("|" + "|".join(cells) + "|")
    out.extend(["", "## Interpretation", "",
                "Each view forecasts 134 positions after two supplied starts on each of five lines. IT "
                "duplicates the end of line three and clips the end of line five for both predictions "
                "and answers. Base requires a likelihood ratio of at least 20 against each of prefix "
                "copying, prefix trigram, prefix unigram and the other fitted language. The audit retains "
                "their combined result. The added screen requires at least 20 against every eligible "
                "exchange with transformed starts. Each exchange must change at least 29 forecast signs "
                "in both views.", "",
                "Blocking through the three within-triple exchanges is expected whenever the admitted law "
                "prefers fewer substituted letters. Reciprocal exchange rejection supplies no independent validation. "
                "Any success is limited to three-cycles of the top three ZL forecast handles in one Latin work "
                "(Seneca), with one Italian negative work (Compagni). At most it warrants considering "
                "multi-author replication. The public draw offers procedural blinding only. This gives no "
                "general validation, key recovery, natural-language identification or applicability to any "
                "manuscript. Any further diagnostic is post hoc and non-decisive.", ""])
    return "\n".join(out)


def invented_check():
    a = read_summary(True, INVENTED)
    report = render(a, True, INVENTED)
    table = report.split("## All 72 offers\n")[1].split("## Interpretation")[0]
    rows = [line.split("|")[1:-1] for line in table.splitlines() if line.startswith("|")][2:]
    require(len(rows) == 72 and all(len(row) == 11 for row in rows))
    indexed = {(r["arm"], str(r["index"])): r for r in a["rows"]}
    for fields in rows:
        row = indexed.pop(tuple(fields[:2]))
        for pos, view in ((3, "IT"), (5, "ZL")):
            v = row["views"][view]
            require(fields[pos].split()[0] == (v["call"] or "—"))
            require(tuple(map(int, fields[pos+1].split("/"))) ==
                    (v["exact"], v["wrong"], v["abstain"]))
        require(fields[7].split()[0] == (admitted(row) or "—"))
    require(not indexed)
    for key in ("material_base", "paired_base", "paired_base_blocked"):
        require(f"- {key} = {a['summary'][key]} " in report)
    # Arithmetic boundary checks only. No prediction, offer or audit is regenerated.
    ok = dict(certified=9, materially_paired=9, negative_admissions=0,
              false_certificates=0, inaccurate=0)
    require(decision(ok) == "consider multi-author replication")
    for miss in (dict(certified=8), dict(materially_paired=8), dict(negative_admissions=1)):
        require(decision(ok | miss) == "park")
        for fault in (dict(inaccurate=1), dict(false_certificates=1)):
            require(decision(ok | miss | fault) == "end candidate")
    for bad in (dict(rows=a["rows"][:-1]), dict(summary=a["summary"] | {"certified": -1}),
                dict(rows=a["rows"][:-1] + a["rows"][:1]), dict(outcome="")):
        try:
            render(a | bad, True, INVENTED)
        except ValueError:
            continue
        raise ValueError("validation did not close")
    print("Invented aggregate verified, 72 rows, 144 view counts, branch and incomplete checks OK")
    print("UTF-8 report bytes and SHA-256", len(report.encode()), hashlib.sha256(report.encode()).hexdigest())


def main(args):
    require(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize)
    if args == ["invented-check"]:
        invented_check()
        return
    # This option documents a human prerequisite. The digest cannot grant permission.
    require(len(args) == 2 and args[0] == "--post-audit-clearance")
    digest = args[1]
    report = render(read_summary(False, digest), False, digest)
    sys.stdout.buffer.write(report.encode("utf-8"))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception:
        sys.exit("No verified report. Hold for supervision. Incomplete evidence is inconclusive.")
