"""Grade E2385 after independent release, checking the opaque answers against the pre-inference digest."""
import json
from pathlib import Path
from historical_word_grade import grade, decision
from release_historical_word_challenge import CUSTODY,OUT,ROOT,sha,once

def main():
    pred=OUT/"predictions.json"
    key=CUSTODY/"grade_key.json"
    manifest=json.loads((OUT/"custody_manifest.json").read_bytes())
    release=json.loads((CUSTODY/"grade-release.json").read_bytes())
    if release["predictions_sha256"]!=sha(pred.read_bytes()) or sha(key.read_bytes())!=manifest["grade_key_sha256"]:
        raise ValueError("The key or predictions differ from their commitments")
    scores=json.loads(pred.read_bytes())
    truth=json.loads(key.read_bytes())
    limits=json.loads((ROOT/"results/feasibility/fresh_words_20261130/development_cutoffs.json").read_bytes())
    panels=grade(scores,truth,limits)
    decisions={v["block"]:decision(v) for v in panels.values()}
    if len(decisions)!=2:raise ValueError("Missing source block")
    encode=lambda x:(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
    once(OUT/"grade.json",encode(panels))
    once(OUT/"decision.json",encode(decisions))
    once(OUT/"grade-release.json",(CUSTODY/"grade-release.json").read_bytes())
    print(decisions)

if __name__=="__main__": main()
