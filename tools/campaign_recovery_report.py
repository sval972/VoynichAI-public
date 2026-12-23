"""Readable pre-manuscript release of every known-family recovery and refusal count."""
from collections import Counter
import json
from pathlib import Path
from math import comb

from src.statistics.campaign_calibration import ROSTER

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"results/E2359/calibration_v1"


def interval(k,n):
    def lower(count):
        if count==0:
            return 0.
        lo,hi=0.,1.
        for _ in range(60):
            mid=(lo+hi)/2
            tail=sum(comb(n,j)*mid**j*(1-mid)**(n-j) for j in range(count,n+1))
            if tail<.025:
                lo=mid
            else:
                hi=mid
        return (lo+hi)/2
    return [lower(k),1-lower(n-k)]


def main():
    known=json.loads((BASE/"recovery.json").read_bytes())
    lines=["# Which known mechanisms did the frozen panel recover?","",
        "Pre-manuscript challenge report, 23 November 2026. Sixty anonymous 3,360-line books were scored with the true family present and with each possible family omitted. Each reading applied its own observation mask. Six families supplied ten books each. The four reference and six adequacy-band books per family came from separate seeds and source thirds. A unique correct assignment counts as a recovery. Every accepted alternative on the omitted-family trial, including a tie, counts as a false admission.",""]
    intervals={}
    for w in ("ZL","IT"):
        intervals[w]={}
        for panel in ("full","reduced"):
            result=known[w][panel]
            intervals[w][panel]={}
            lines.extend([f"## {w}, {panel} panel","",
                "| True family | Correct of 10 | False admissions of 10 | Unique wrong | Ties | Refusals | Unsupported | Mark |",
                "|---|---:|---:|---:|---:|---:|---:|---|"])
            for f in ROSTER:
                c=result["counts"][f]
                cases=[a for a in result["cases"] if a["truth"]==f]
                states=Counter(a["present"] for a in cases)
                wrong=sum(a["present"]=="separated" and a["assigned"]!=[f] for a in cases)
                k,b=c["unique_correct"],c["false_admissions"]
                intervals[w][panel][f]={"recovery_95pct":interval(k,10),"false_admission_95pct":interval(b,10)}
                lines.append(f"| {f} | {k} | {b} | {wrong} | {states['tie']} | {states['refusal']} | {states['unsupported']} | {'pass' if c['pass'] else 'miss'} |")
            lines.extend(["","Assignments by true family follow. A dash indicates no accepted class. The table above separates a refusal from insufficient support.","",
                  "| True family | Counts by accepted class or set |","|---|---|"])
            for f in ROSTER:
                c=result["counts"][f]["confusion"]
                lines.append("| "+f+" | "+", ".join(f"{n} × {name}" for name,n in sorted(c.items()))+" |")
            lines.extend(["",f"Required mark for every family in this comparison: {'met' if result['passed'] else 'missed'}.",""])
    lines.extend(["## Decision and uncertainty","",
        "The IT grille reference books had zero eligible unseen-word junctions on statistic 14. Its within-family reference variation could not be estimated. Both IT panels require 14. An unsupported classification supplies no evidence that a held book belongs to a rival family. ZL remains separately reported. The frozen four-comparison rule therefore precludes naming a manuscript leader. A low error count on refused or unsupported cases does not establish successful discrimination.","",
        "The uncertainty table records two-sided 95% Clopper–Pearson intervals for both rates in every cell. With ten trials, even 10/10 recoveries have a lower bound of about 69.2%, and 0/10 false admissions have an upper bound of about 30.8%. The intervals describe the specified synthetic population conditional on the shared works, layout and implementation. The individual measurements, accepted sets, costs and reasons for rejection remain in the case records.","",
        "[Exact intervals](../results/E2359/calibration_v1/uncertainty.json) · [All withheld-family and present-family outcomes](../results/E2359/calibration_v1/recovery.json) · [Frozen design](../experiments/E2359_KNOWN_CHALLENGE.md)"])
    (BASE/"uncertainty.json").write_bytes((json.dumps(intervals,indent=2)+"\n").encode())
    (ROOT/"reports/E2359_CHALLENGE_RESULTS.md").write_bytes(("\n".join(lines)+"\n").encode())
    print({w:{p:known[w][p]["passed"] for p in known[w]} for w in known})


if __name__=="__main__":
    main()
