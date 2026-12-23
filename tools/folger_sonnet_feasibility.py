"""Apply E2341's three comparisons to the Folger's numbered sequence."""
import hashlib
import json
from pathlib import Path
import re
from src.statistics.line_ending_alternation import study

SOURCE = Path("literature/raw/FOLGER_SONNETS/sonnets.txt")
OUT = Path("results/exploratory/20261202_folger_sonnets.json")
def analyze():
    raw = SOURCE.read_bytes()
    main, appendix = raw.decode("utf-8-sig").split("Two Sonnets from The Passionate Pilgrim")
    assert "[138]" in appendix and "[144]" in appendix
    blocks = re.split(r"(?m)^\s*(\d+)\s*$", main)
    poems = {int(num): body.strip().splitlines() for num,body in zip(blocks[1::2],blocks[2::2])}
    assert list(poems) == list(range(1,155))
    groups = {key:{} for key in ("anchored","sliding","reordered")}
    exclusions = {}
    for num, body in poems.items():
        lines = [line for line in body if line.strip()]
        matches = [re.search(r"([A-Za-z]+(?:['’][A-Za-z]+)*)[^A-Za-z]*$",s) for s in lines]
        if len(lines)!=14 or not all(matches):
            exclusions[num] = len(lines)
            continue
        words = [m[1].lower() for m in matches[:12]]
        # Fixed hash order, independent of wording. Same first twelve endings in each arm.
        shuffle = sorted(range(12), key=lambda i:hashlib.sha256(f"folger-e2341-null-v1/{num}/{i}".encode()).digest())
        for key, seq, starts in (("anchored",words,(0,4,8)), ("sliding",words,range(9)),
                                 ("reordered",[words[i] for i in shuffle],range(9))):
            groups[key][num]=[tuple(seq[i:i+4]) for i in starts]
    results = {}
    for key, inputs in groups.items():
        out=study(inputs,True)
        gaps=out["observed"]["gaps"]["alternate"]
        results[key] = {k:out[k] for k in ("n","windows","observed","omission_min")}
        results[key]["passes"]=out["n"]>=60 and gaps[0]>=.03 and gaps[1]>=.02
    return dict(sha256=hashlib.sha256(raw).hexdigest(),numbered=len(poems),excluded=exclusions,**results)
if __name__=="__main__":
    answer=analyze()
    OUT.write_text(json.dumps(answer,indent=2)+"\n")
    print(answer["excluded"],[(k,answer[k]["passes"],answer[k]["observed"]["gaps"]["alternate"]) for k in ("anchored","sliding","reordered")])
