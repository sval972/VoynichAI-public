"""Independently count common complete lines and verify the two finite-language bounds."""
from collections import Counter
import json
from pathlib import Path
import sqlite3

from tools.campaign_distance_audit import DOMAINS,edges,reference_audit,verify

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"results/E2359"


def main():
    manifest=json.loads((ROOT/"data/metadata/folio_split.json").read_bytes())
    views={w:{} for w in ("ZL","IT")}
    with sqlite3.connect((ROOT/"data/processed/corpus.sqlite3").as_uri()+"?mode=ro",uri=True) as db:
        for g,meta in manifest.items():
            if meta["split"] not in {"train","validation"}:
                continue
            for page in meta["pages"]:
                q="""SELECT source_id,record_json FROM loci WHERE folio_group=? AND page=? AND split=?
                     AND source_id IN ('IT','ZL') AND eligible=1 AND locus_type IN ('P0','P1')"""
                for w,raw in db.execute(q,(g,page,meta["split"])):
                    r=json.loads(raw)
                    if r["line_analysis_eligible"]:
                        key=page,r["locus_number"]
                        if key in views[w]:
                            raise ValueError("Duplicate")
                        views[w][key]=tuple(r["strict_tokens"])
    common={k for k in views["ZL"] if views["ZL"][k]==views["IT"].get(k)}
    words=Counter(w for k in common for w in views["ZL"][k])
    # Enumerate distinct prefixes, then extend them by each suffix independently.
    middles=["","a","o","e","ee","i","ol","ar","al"]
    starts=["","q","qo","o","ch","sh","d","t","k"]
    ends=["","y","dy","n","in","iin","r","l","s"]
    vocabulary={p+m for p in starts for m in middles}
    vocabulary={v+e for v in vocabulary for e in ends if v+e}
    digits="oqedy"
    pairs={digits[i//5]+digits[i%5] for i in range(23)}
    code={w for w in words if len(w)%2==0 and all(w[i:i+2] in pairs for i in range(0,len(w),2))}
    producer=json.loads((BASE/"native_v1/finite_support.json").read_bytes())
    agreed=producer["development"]["agreed"]
    assert (producer["agreed_lines"],agreed["types"],agreed["tokens"])==(len(common),len(words),sum(words.values()))
    assert len(vocabulary)==producer["grille_capacity"]
    for f,valid in (("grille",words.keys()&vocabulary),("coordinate",code)):
        assert agreed["families"][f]["admitted_types"]==len(valid)
        assert agreed["families"][f]["admitted_tokens"]==sum(words[k] for k in valid)
    settings=json.loads((BASE/"calibration_v1/thresholds.json").read_bytes())
    outcome=json.loads((BASE/"native_v1/evaluations.json").read_bytes())
    layout=[json.loads(s) for s in (BASE/"calibration_design/layout.jsonl").read_bytes().splitlines()]
    audit={}
    for w,book in views.items():
        target=json.loads((BASE/("native_v1/"+w+".json")).read_bytes())
        n=edges(book,w,target,layout)
        refs=reference_audit(w,settings[w])
        checked=sum(verify(target,refs,settings[w]["all"],outcome["comparisons"][w][p]["values"],domains)
                    for p,domains in DOMAINS.items())
        audit[w]=dict(checked_edges_on_lines=n,checked_joint_and_omission_scores=checked)
    receipt=dict(agreed_lines=len(common),agreed_types=len(words),agreed_tokens=words.total(),
                 finite_grille_capacity=len(vocabulary),coordinate_types_in_language=len(code),native=audit)
    (BASE/"native_v1/audit.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode())
    print(receipt)


if __name__=="__main__":
    main()
