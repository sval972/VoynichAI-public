"""Correct display labels from E2358's already sealed prediction arrays only."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"results"/"E2358"


def verify():
    results=[]
    for phase in ("producer","auditor"):
        raw=(ROOT/(phase+"_predictions.json")).read_bytes()
        scores=json.loads(raw)
        counts={}
        for view,rows in scores.items():
            models={}
            for model in ("flat","width","initial","joint","displaced"):
                cells=Counter()
                for row in rows:
                    actual=bool(row["mark"])
                    called=row["probabilities"][model]>=.5
                    cells[(actual,called)]+=1
                tp,fp,fn,tn=[cells[k] for k in ((True,True),(False,True),(True,False),(False,False))]
                assert tp+fp+fn+tn==len(rows)
                models[model]=dict(true_positive=tp,false_positive=fp,false_negative=fn,true_negative=tn,
                    precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None)
            counts[view]=models
        results.append(dict(prediction_sha256=sha256(raw).hexdigest(),counts=counts))
    assert results[0]==results[1]
    with (ROOT/"verified_confusion.json").open("x",encoding="utf8") as f:
        json.dump(results[0],f,sort_keys=True,indent=2)
    print({k:v["joint"] for k,v in results[0]["counts"].items()})


if __name__=="__main__":
    verify()
