"""Unseal the once-graded historical expansion pilot after the blind calls are committed."""
from pathlib import Path
import json
from tools.new_stem_lexical_custody import OUT,CPATH,BPATH,digest,dump,immutable

PRED_SHA="1654ab72fb5fa5b28af3486ceec71e60449e0adba1fe9f1929490ba50b15a649"

def main():
    key=(CPATH/"key.json").read_bytes()
    manifest=json.loads((OUT/"lexical_preflight.json").read_bytes())
    assert digest(key)==manifest["key_sha256"]
    rr=json.loads(key)
    raw=(OUT/"lexical_calls.json").read_bytes()
    assert digest(raw)==PRED_SHA
    calls=json.loads(raw)
    results=[]
    for q,v in rr["offers"].items():
        block=v["block"]
        assert set(calls[block])=={q}
        rec=calls[block][q]
        check=lambda i:(type(i) is int and 0<=i<3) or i is None
        assert all(check(i) for i in rec.values())
        right=v["correct_option"]
        def classify(i):
            if i is None:return "abstain"
            if right is None:return "false_admission"
            return "correct" if i==right else "wrong"
        results.append(dict(collection=v["collection"],kind=v["kind"],source=v["occurrence"][0],
                       written=v["occurrence"][2],diplomatic_expansion=v["expanded"],external_lemma=v["external_lemma"],
                       expected_index=right,call=rec,outcomes={m:classify(i) for m,i in rec.items()},id=q))
    assert set(calls)==set(manifest["payload_sha256"]) and len(results)==6
    report=dict(answer_sha256=digest(key),predictions_sha256=digest(raw),per_offer=results,
                support=json.loads((CPATH/"support_replay.json").read_bytes()))
    immutable(OUT/"lexical_grade.json",dump(report))
    immutable(OUT/"lexical_opened_seed.json",dump(dict(seed_hex=(CPATH/"seed.bin").read_bytes().hex(),predictions_sha256=PRED_SHA)))
    for row in results:
        print(row["collection"],row["kind"],row["expected_index"],row["outcomes"])

if __name__=="__main__":main()
