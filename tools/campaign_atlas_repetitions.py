"""Find cross-leaf caption recurrence and check whether an identified drawing recurs with it."""
from collections import Counter,defaultdict
import json
from pathlib import Path
from tools.campaign_known_book import save

BASE=Path(__file__).resolve().parents[1]/"results/E2360"


def clear(w):
    if w and w["strict_tokens"] and not w["invalid_locus"] and not w["alternatives"] and not w["flags"]:
        return tuple(w["strict_tokens"])
    return None


def inventory(rows,pages,owners,view):
    labels=defaultdict(list)
    for r in rows:
        readings={w["source_id"]:clear(w) for w in r["witnesses"]}
        if view=="agreed":
            text=readings.get("ZL") if readings.get("ZL")==readings.get("IT") else None
        else:
            text=readings.get(view)
        if text:
            labels[text].append(dict(group=pages[r["page"]],page=r["page"],locator=r["inscription_id"],
                                     selected_object=owners.get(r["inscription_id"])))
    repeated={" ".join(k):v for k,v in labels.items() if len({r["group"] for r in v})>=2}
    return dict(eligible=sum(map(len,labels.values())),unscorable=len(rows)-sum(map(len,labels.values())),
                types=len(labels),cross_leaf_types=len(repeated),cross_leaf_tokens=sum(map(len,repeated.values())),
                independent_owner_types=sum(len({r["group"] for r in v if r["selected_object"]})>=2 for v in repeated.values()),
                repeated=repeated)


if __name__=="__main__":
    rows=[json.loads(s) for s in (BASE/"census_v1/inscriptions.jsonl").read_bytes().splitlines()]
    pages={r["page"]:r["group"] for r in map(json.loads,(BASE/"census_v1/pages.jsonl").read_bytes().splitlines())}
    owners={r["id"]:r["selection"] for r in json.loads((BASE/"visual_review_v4.json").read_bytes())["inscriptions"]}
    report={s:{w:inventory([r for r in rows if r["stratum"]==s],pages,owners,w) for w in ("ZL","IT","agreed")}
            for s in ("pharmaceutical","zodiac")}
    save(BASE/"cross_leaf_labels.json",report)
    print({s:{w:(r["eligible"],r["types"],r["cross_leaf_types"],r["independent_owner_types"])
                for w,r in per.items()} for s,per in report.items()})
