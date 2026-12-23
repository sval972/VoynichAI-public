"""Additional producer tables for the linked revision. Thresholds come from r01."""
from tools.slot_space_study import compare

METHODS = ("SPELL", "EDGE", "LENGTH")


def supplement(rows):
    def panel(rs):
        curves, gain = compare(rs)
        return dict(parser_budget=sum(r["gold"] == 0 and bool(r["slot"]) for r in rs),
                    parser_exact=sum(bool(r["gold"]) and r["slot"] == r["gold"] for r in rs),
                    curves=curves, gain=gain)

    sheets = sorted({r["sheet"] for r in rows})
    overall = panel(rows)
    omissions = {s: panel([r for r in rows if r["sheet"] != s]) for s in sheets if len(sheets)>1}
    diagnostics = {}
    for s in sheets:
        local = [r for r in rows if r["sheet"] == s]
        d = dict(offers=len(local), exact=sum(bool(r["gold"]) and r["slot"]==r["gold"] for r in local),
                 false_insertions=sum(not r["gold"] and bool(r["slot"]) for r in local), rivals={})
        for m in METHODS:
            threshold = overall["curves"][m]["minimum_score"]
            calls = [(r, r[m][1] if threshold is not None and r[m][0]>=threshold and r[m][1] is not None else 0)
                     for r in local]
            active = [(r,c) for r,c in calls if r["gold"] and r["slot"]!=c and (r["slot"] or c)]
            d["rivals"][m] = dict(all=sum(r["slot"]!=c for r,c in calls), split_comparisons=len(active),
                parser_only=sum(r["slot"]==r["gold"] for r,c in active), rival_only=sum(c==r["gold"] for r,c in active),
                known_hits=sum(r["known"] and bool(c) and c==r["gold"] for r,c in calls),
                unseen_hits=sum(not r["known"] and bool(c) and c==r["gold"] for r,c in calls))
        diagnostics[s] = d
    crossed = [r for r in rows if r["cross"]]
    return dict(overall=overall, omissions=omissions, sheets=diagnostics,
                missed_legal=sum(r["gold"] in r["alternatives"] and r["slot"]!=r["gold"] for r in rows),
                crossed_outcomes=dict(intact=sum(r["slot"]==0 for r in crossed),
                    abstain=sum(r["slot"] is None for r in crossed),
                    exact=sum(r["slot"]==r["gold"] for r in crossed),
                    wrong=sum(bool(r["slot"]) and r["slot"]!=r["gold"] for r in crossed)))
