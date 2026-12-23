"""Compute E2314's feasibility ceiling from pinned page counts alone."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FILES = [("results/E719/v1/page_role_counts.json", "75ad59d1f4f4853b7ba9695fc00da60c14c814519920c11ba3b1da2deabefd1f"),
         ("data/metadata/folio_split.json", "8bbc9d6aa1cb718e4f18b1af2ad3a07368d9aa0542d95e99d318ace087c5006e")]


def summarize(counts, split, witness, audit):
    mapping = {p:g for g,r in split.items() if r["split"]=="train" for p in r["pages"]}
    assert counts.keys() <= mapping.keys()
    result = {}
    for label in ("rows","plain_single"):
        groups = defaultdict(int)
        totals = [0, 0]
        pages = {}
        for p, entries in sorted(counts.items()):
            sides = [entries.get(witness+"|"+role,{}).get(label,0) for role in ("Lc","Lf")]
            totals = [a+b for a,b in zip(totals,sides)]
            if min(sides):
                pages[p] = sides
                groups[mapping[p]] += min(sides)
        if audit:
            pairs = [(p,k) for p, entries in counts.items()
                     for k in range(entries.get(witness+"|Lc",{}).get(label,0))
                     if k < entries.get(witness+"|Lf",{}).get(label,0)]
            assert len(pairs)==sum(groups.values())
            assert {mapping[p] for p,_ in pairs}==set(groups)
        result[label] = dict(totals=totals,pages=pages,groups=groups,pairs=sum(groups.values()))
    q = result["plain_single"]
    result["eligible"] = len(q["groups"])>=3 and q["pairs"]>=10
    return result


def main(phase):
    assert phase in ("producer","auditor")
    folder = ROOT/"results/E2314"
    folder.mkdir(exist_ok=True)
    paths = [ROOT/p for p,_ in FILES]
    with (folder/(phase+"_started.json")).open("x") as f:
        json.dump(FILES,f)
    values = []
    for path,(_,expected) in zip(paths,FILES):
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest()==expected
        values.append(json.loads(data))
    result = {w:summarize(*values,w,phase=="auditor") for w in ("ZL","IT")}
    payload = json.dumps(result,sort_keys=True,indent=2).encode("ascii")
    with (folder/(phase+".json")).open("xb") as f:
        f.write(payload)
    if phase=="auditor":
        assert payload==(folder/"producer.json").read_bytes()
    print({w:(r["plain_single"]["pairs"],len(r["plain_single"]["groups"]),r["eligible"]) for w,r in result.items()})


if __name__=="__main__":
    main(sys.argv[1])
