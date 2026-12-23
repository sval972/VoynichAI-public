"""Report from sealed practice rows only; do not run or refit a reader."""
from pathlib import Path
import json

BASE=Path("results/preparation/phase1/practice_noise")
OUTPUT=Path("reports/PRACTICE_SIGN_LOSS_DECISION.md")


def report():
    docs=[json.loads((BASE/f"{i}.json").read_bytes()) for i in range(9)]
    summary=json.loads((BASE/"summary.json").read_bytes())
    marks=[]
    for d in docs:
        outcomes={}
        assert len({(r["arm"],r["author"],r["trial"]) for r in d["rows"]})==32
        for a in ("Guizot","Sallust"):
            rs=[r for r in d["rows"] if r["arm"]=="full" and r["author"]==a]
            assert len(rs)==4
            called=[r for r in rs if r["calls"][0]]
            outcomes[a]=len(called)>=3 and all(r["calls"][0]==r["language"] and r["scores"][0][0]>=116 for r in called) and sum(r["scores"][0][0]-r["scores"][1][0] for r in rs)>=58
        assert all(sum(q)==144 for r in d["rows"] for q in r["scores"])
        false=sum(r["calls"][0] is not None for r in d["rows"] if r["arm"]!="full")
        assert outcomes==d["author_marks"] and false==d["adverse_admissions"]
        marks.append(all(outcomes.values()) and false==0)
    assert marks==summary["passed"]
    positive=sum(marks[1:])
    s=["# Exact letter recovery after random sign loss","",
       f"The frozen practice criterion passed in **{positive} of 8** noisy blocks. "+
       ("Refer this hypothetical channel for separate historical calibration." if positive==8 else
        "The decision rule requires eight passes. Park this noise-tolerance claim."),
       "", "On the same prefix-seen clean positions, the true-language trigram and frequency keys recovered 573 versus 159 of 574 Guizot letters, and 564 versus 176 of 575 Sallust letters. Two French and one Latin grade positions used a handle unseen in the prefix. Under the actual admission rule, frequency matching refused all eight clean offers. Its unconditional correct counts were zero per author, compared with 573/576 and 564/576 for the trigram reader. Thus the advantage persisted when both keys were made to predict on exactly the same positions.",
       "", "An independent 5% deletion was followed by a 2% substitution among survivors in each role, with no replacement text. A retained wrong sign could still receive a prediction. Every original grade had 144 positions; deletions, refusals and prefix-unseen recorded handles counted as abstentions. Both readers used the earlier references and thresholds. The fit had no access to the deletion indices.",
       "", "| Block | Guizot released / 4 | Guizot exact / 576 | Sallust released / 4 | Sallust exact / 576 | Adverse admissions / 24 | Overall |",
       "|---|---:|---:|---:|---:|---:|---|"]
    for d,g,m in zip(docs,summary["positive_by_block"],marks,strict=True):
        a,b=g["Guizot"],g["Sallust"]
        s.append(f"| {d['block'] or 'Clean'} | {a['released']} | {a['exact']} | {b['released']} | {b['exact']} | {d['adverse_admissions']} | {'Pass' if m else 'Fail'} |")
    s+=["","The mark requires at least three correct releases per author, at least 116 exact letters on *each* release, at least 58 unconditional correct letters above frequency per author, and zero false admissions. The following counts distinguish refusal from a released reading that missed its letter threshold.",
        "", "| Noisy blocks | Genuine author marks / 8 | Releases below 116 | False-language genuine admissions | Unconditional trigram correct / 4,608 | Unconditional frequency correct / 4,608 | Forced true-language trigram / frequency / common positions |",
        "|---|---:|---:|---:|---:|---:|---|"]
    for a in ("Guizot","Sallust"):
        rs=[r for d in docs[1:] for r in d["rows"] if r["author"]==a and r["arm"]=="full"]
        f=[sum(r["forced_true_language"][j][0] for r in rs) for j in range(2)]
        e=[sum(r["scores"][j][0] for r in rs) for j in range(2)]
        opportunities=sum(144-r["forced_true_language"][0][2] for r in rs)
        s.append(f"| {a} | {sum(d['author_marks'][a] for d in docs[1:])} | {sum(bool(r['calls'][0]) and r['scores'][0][0]<116 for r in rs)} | {sum(bool(r['calls'][0]) and r['calls'][0]!=r['language'] for r in rs)} | {e[0]} | {e[1]} | {f[0]} / {f[1]} / {opportunities} |")
    s+=["","### Each passage and arm","",
        "Trial numbers below start at one. Each row gives eight repeated draws on the same offer, 1,152 original letter positions. Exact, wrong and abstaining columns use actual trigram admission. Full-menu forced-key comparisons and every frequency row remain in the linked records.","",
        "| Author | Passage | Arm | Clean exact / 144 | Noisy releases / 8 | Exact | Wrong | Abstain |",
        "|---|---:|---|---:|---:|---:|---:|---:|"]
    for r in sorted(summary["by_passage"],key=lambda x:(x["author"],x["trial"],x["arm"])):
        n=r["noisy"]
        s.append(f"| {r['author']} | {r['trial']+1} | {r['arm']} | {r['clean']['exact']} | {n['released']} | {n['exact']} | {n['wrong']} | {n['abstained']} |")
    s+=["","The eight draws reuse four passages per positive author and four outside-language offers. They quantify sensitivity to this stipulated channel on exposed prose. No manuscript error rates or held-author performance were measured. [Frozen method](../experiments/PRACTICE_SIGN_LOSS.md) · [Per-block and per-passage summaries](../results/preparation/phase1/practice_noise/summary.json)"]
    with OUTPUT.open("x",encoding="utf-8") as f:
        f.write("\n".join(s)+"\n")


if __name__=="__main__":
    report()

