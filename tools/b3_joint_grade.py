"""R02 joint grading from sealed calls. Reduced calibration precedes all joint decisions."""
from collections import Counter, defaultdict

from tools.phase1_b3_grades import AXES, load_sealed, paired

MASKS = ("IT", "ZL")
DETERMINISTIC = {"abbreviate", "coordinate", "plain"}


def decode(call, bridge):
    names = bridge["candidates"]
    truth = bridge["truth"]
    accepted = sorted(names[h] for h in call["accepted"])
    status = call["status"]
    if status == "separated":
        status = "correct" if accepted == [truth] else "wrong"
    key = next((h for h in names if names[h] == truth), None)
    selected = None
    represented = key is not None and bridge["truth_setting"] in bridge["settings"][key].values()
    sensitivity = "unassessable"
    if key in call["evidence"]:
        evidence = call["evidence"]
        item = evidence[key]
        selected = bridge["settings"][key][item["setting"]]
        defeated = any(all(x-y > call["margin"] for x, y in zip(item["scores"], r["scores"], strict=True))
                       for r in evidence.values())
        if max(item["scores"]) > item["band"] or defeated:
            sensitivity = "contrary"
        else:
            sensitivity = "retained" if status == "correct" else "tie"
    return dict(i=bridge["index"], arm=bridge["arm"], book=bridge["book"], offered=sorted(names.values()),
                status=status, accepted=accepted, truth_setting=bridge["truth_setting"], selected=selected,
                represented=represented, sensitivity=sensitivity)


def calibrated(rows):
    present = [r for r in rows if r["arm"] == "full"]
    absent = [r for r in rows if r["arm"] == "true_absent"]
    correct = sum(r["status"] == "correct" for r in present)
    errors = sum(bool(r["accepted"]) for r in absent)
    supported = sum(r["status"] != "unassessable" for r in absent)
    return dict(correct=correct, false=errors, supported=supported,
                passed=len(present) == len(absent) == supported == 10 and correct >= 8 and errors <= 1)


def joint_slot(full, reduced, calibration, arm):
    supported = all(r["status"] != "unassessable" for r in full.values())
    full_admitted = sorted({f for r in full.values() for f in r["accepted"]})
    flags = {}
    for w in MASKS:
        if not calibration[w] or reduced[w]["status"] == "unassessable":
            flags[w] = "unassessable"
        elif arm == "true_absent":
            flags[w] = "contrary" if reduced[w]["accepted"] else "retained"
        else:
            flags[w] = reduced[w]["sensitivity"]
    contrary = "contrary" in flags.values()
    return dict(supported=supported, full_admitted=full_admitted, reduced=flags,
                correct=arm != "true_absent" and all(r["status"] == "correct" for r in full.values()) and not contrary,
                false=arm == "true_absent" and bool(full_admitted),
                refusal=arm == "true_absent" and all(r["status"] == "refusal" for r in full.values()) and not contrary)


def grade(folder):
    calls, joins = load_sealed(folder)
    grouped = defaultdict(dict)
    for ident, bridge in joins.items():
        key = tuple(bridge[a] for a in AXES)
        loc = (bridge["index"], bridge["arm"])
        assert loc not in grouped[key]
        grouped[key][loc] = decode(calls[ident], bridge)
    raw, calibration = {}, {}
    for key, table in grouped.items():
        work, truth, w, version, panel, method = key
        rows = [table[k] for k in sorted(table)]
        counts = defaultdict(Counter)
        halves = defaultdict(lambda: defaultdict(Counter))
        setting_grades = Counter()
        for r in rows:
            counts[r["arm"]][r["status"]] += 1
            halves[r["arm"]]["default" if r["i"] < 5 else "alternate"][r["status"]] += 1
            if r["represented"] and r["selected"] is not None:
                setting_grades["correct" if r["selected"] == r["truth_setting"] else "wrong"] += 1
        raw["/".join(key)] = dict(slots=rows, counts=counts, halves=halves, represented_setting_calls=setting_grades)
        if panel == "reduced" and truth != "delete":
            calibration[work, truth, w, version, method] = calibrated(rows)
    joint = {}
    deletions = {}
    for work, truth, w0, version, panel, method in sorted(grouped):
        if panel != "full" or w0 != "IT":
            continue
        indexed = grouped[work, truth, w0, version, panel, method]
        slots = []
        for (i, arm), anchor in sorted(indexed.items()):
            def views(p):
                return {w: grouped[work, truth, w, version, p, method][i, arm] for w in MASKS}
            full, reduced = views("full"), views("reduced")
            assert all((r["book"], r["offered"]) == (anchor["book"], anchor["offered"])
                       for r in (*full.values(), *reduced.values()))
            if arm == "deletion":
                seen = sorted({f for r in full.values() for f in r["accepted"]})
                qualified = sorted({f for w, r in reduced.items() for f in r["accepted"]
                                    if calibration[work,f,w,version,method]["passed"]})
                all_reduced = sorted({f for r in reduced.values() for f in r["accepted"]})
                missing = sorted(f for f in anchor["offered"] if any(
                    r["status"] == "unassessable" for r in full.values()) or any(
                    calibration[work,f,w,version,method]["passed"] and r["status"] == "unassessable"
                    for w,r in reduced.items()))
                result = dict(full_admitted=seen, reduced_admitted=qualified, reduced_only=sorted(set(qualified)-set(seen)),
                              all_reduced_admitted=all_reduced, all_reduced_only=sorted(set(all_reduced)-set(seen)), missing_for=missing)
            else:
                active = {w: calibration[work,truth,w,version,method]["passed"] for w in MASKS}
                result = joint_slot(full, reduced, active, arm)
            slots.append(dict(i=i, arm=arm, book=anchor["book"], offered=anchor["offered"], **result))
        if truth == "delete":
            deletions[work,version,method] = slots
        else:
            joint[work,truth,version,method] = slots
    result = {}
    for (work,truth,version,method), slots in joint.items():
        ds = deletions[work,version,method]
        veto = any(truth in r["full_admitted"] + r["reduced_admitted"] for r in ds)
        missing = len(ds) != 10 or any(truth in r["missing_for"] for r in ds)
        prior = {a:[r for r in slots if r["arm"] == a] for a in ("full","true_absent","wrong_absent")}
        totals = dict(full=sum(r["correct"] for r in prior["full"]), wrong_removed=sum(r["correct"] for r in prior["wrong_absent"]),
                      support=sum(r["supported"] for r in prior["true_absent"]), false=sum(r["false"] for r in prior["true_absent"]),
                      refusals=sum(r["refusal"] for r in prior["true_absent"]))
        hashes = {r["book"] for r in slots if r["book"] is not None}
        primary = (version,method) == ("joint","fitted")
        eligible = primary and truth not in DETERMINISTIC
        passed = (eligible and totals["full"] >= 8 and totals["wrong_removed"] >= 8 and totals["support"] == 10
                  and totals["false"] <= 1 and totals["refusals"] >= 9 and not veto and not missing)
        unique = {}
        for r in slots:
            if r["book"] is None:
                continue
            k = (r["book"], tuple(r["offered"]))
            outcome = {f:v for f,v in r.items() if f != "i"}
            assert unique.setdefault(k,outcome) == outcome
        result["/".join((work,truth,version,method))] = dict(slots=slots, totals=totals, primary=primary,
            deletion_veto=veto, deletion_missing=missing, distinct_books=len(hashes), outcomes=list(unique.values()),
            slot_mark=passed if eligible else None, ten_book_mark=(passed and len(hashes)==10) if eligible else None)
    return dict(raw=raw, paired=paired(raw), reduced_calibration={"/".join(k):v for k,v in calibration.items()},
                combined=result, deletion={"/".join(k):v for k,v in deletions.items()})
