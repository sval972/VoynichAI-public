"""Replay the bounded lexical eligibility and roles without touching predictions."""
from collections import Counter, defaultdict
from pathlib import Path
import json
from tools.new_stem_lexical_custody import choose,QUERY,CPATH,BPATH,OUT,lexicon,digest
from tools.abbr_direction_custody import dump,immutable

def main():
    mf=json.loads((OUT/"lexical_preflight.json").read_bytes())
    raw=(CPATH/"key.json").read_bytes()
    assert digest(raw)==mf["key_sha256"]
    k=json.loads(raw)
    report={}
    for col in QUERY:
        fit,att,triads,groups=choose(col)
        assert not(set(groups["fit"])&set(groups["attestation"]) or
                   set(groups["held"])&(set(groups["attestation"])|set(groups["fit"])))
        ann=lexicon(col)
        fitfamilies={l for l,r in fit}
        queryfamilies={l for q,y,*_ in triads for w in (q[3],y[3],*att)
                       for l,pos in ann[w]}
        assert not fitfamilies&queryfamilies
        ids=[(q,z) for q,z in k["offers"].items() if z["collection"]==col]
        assert Counter(z["kind"] for _,z in ids)=={"present":1,"absent":1,"unchanged":1}
        for q,z in ids:
            raw=(BPATH/(z["block"]+".json")).read_bytes()
            assert digest(raw)==mf["payload_sha256"][z["block"]]
            data=json.loads(raw)
            assert set(data)=={"id","fit","queries"} and len(data["queries"])==1
            item=data["queries"][0]
            assert set(item)=={"id","word","offer"} and item["id"]==q
            assert len(set(tuple(o["w"]) for o in item["offer"]))==3
            assert all(len(o["w"])>len(item["word"]) and o["n"]>0 for o in item["offer"])
            assert all(set(f)=={"w","n"} and type(f["n"]) is int and f["n"]>0 for f in data["fit"])
            assert sum(f["n"] for f in data["fit"])==len(fit)
        report[col]=dict(fit_tokens=len(fit),fit_types=len({r[2] for l,r in fit}),
                         fit_families=len(fitfamilies),fit_edited=sum(r[2]!=r[3] for l,r in fit),
                         fit_groups_used=len({r[0] for l,r in fit}),
                         independent_attestation_groups=len({r[0] for rs in att.values() for r in rs}),
                         attestation_tokens=sum(map(len,att.values())),
                         held_groups=len(groups["held"]),held_independent_lexeme_families=1)
    immutable(CPATH/"support_replay.json",dump(report))
    print(report)

if __name__=="__main__":main()
