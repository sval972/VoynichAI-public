"""Present the already-audited marks and cross-tables. No measurements or fitting."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


ROOT=Path("results/E2406/whole_work")


def report(root):
    def read(name):
        return json.loads((root/name).read_bytes())
    scored=read("scored.json")
    audit=read("audited.json")
    sealed=read("audited_inputs.json")
    assert audit["verified"] and audit["offers"]==6080
    assert sealed=={k:sha256((root/(f+".json")).read_bytes()).hexdigest() for k,f in (("scored","scored"),("audit","audited"))}
    tables=read("descriptive_tables.json")
    inv=read("inventory.json")
    assert len(tables)==6
    lines=[]
    say=lines.append
    def table(head,rows):
        say("| "+" | ".join(head)+" |")
        say("|"+"---|"*len(head))
        for row in rows:say("| "+" | ".join(map(str,row))+" |")
        say("")
    def counts(values):
        return ", ".join(f"{k} {n}" for k,n in sorted(Counter(values).items())) or "none"
    def yes(v):return "yes" if v else "no"
    wins=[k for k,c in tables.items() if c["mark"]]
    say("# E2406 historical whole-work tournament")
    say("")
    say(f"**{len(wins)} of six ten-book marks passed.** The two Naibbe marks test recognition on Dante and Manzoni. Grille and self-citation use two seed batches with nominal work labels. Both masks score the same book. The fixed-reader and original-statistic results are descriptive. The primary threshold uses only the fitted reader and revised novelty gain per observed word. It cannot isolate improvement due to fitting because calibration bands and reference scales also differ.")
    say("")
    say("## Joint results")
    say("")
    say("Each count below is out of ten assigned books. Correct requires the same supported unique truth in both full masks and survives any calibrated reduced contradiction. False counts an observed full admission or tie even if the other full mask lacks support. A pass requires ≥8 correct in each present arm, all ten jointly assessable omissions, ≥9 clean refusals, ≤1 false admission, ten distinct book hashes and the deletion check.")
    say("")
    rows=[]
    for k,d in tables.items():
        work,fam,*_=k.split("/")
        cell=scored["combined"][k]
        tr=cell["totals"]
        rows.append([work,fam,*[tr[f] for f in ("full","wrong_removed","support","refusals","false")],
                     cell["distinct_books"],yes(cell["deletion_veto"]),yes(cell["deletion_missing"]),
                     "pass" if d["mark"] else "no mark"])
    table(["Work / batch","Family","All six correct","Wrong omitted correct","True omitted assessable","Credited refusals","Observed false","Hashes","Deletion veto","Deletion missing","Mark"],rows)
    for k,d in tables.items():
        if d["qualifications"]:
            say(f"- {k.split('/')[0]} / {k.split('/')[1]} credited-slot qualifications: "+", ".join(d["qualifications"])+".")
    say("")
    say("Manzoni was generated last. The following counts retain missing books, distinguish the default and alternate halves, and show the maximum support available for the two present offers. Grille's alternate is represented in the fitting grid. Naibbe's combination and the self-citation interpolation are unseen.")
    say("")
    rows=[]
    for k in tables:
        cell=scored["combined"][k]
        for half,idx in (("default",range(5)),("alternative",range(5,10))):
            sub=[s for s in cell["slots"] if s["i"] in idx]
            rows.append([*k.split("/")[:2],half,*[f"{sum(s['correct'] for s in sub if s['arm']==a)}/{sum(s['supported'] for s in sub if s['arm']==a)}" for a in ("full","wrong_absent")],sum(s["supported"] for s in sub if s["arm"]=="true_absent")])
    table(["Work / batch","Family","Setting half","All six correct / supported","Wrong omitted correct / supported","True omitted supported / 5"],rows)
    say("## Descriptive reader and statistic comparisons")
    say("")
    say("Each triplet below counts joint correct full offers, joint correct wrong-family omissions and credited true-omission refusals, each out of ten. Only the fitted/revised column is eligible for a primary mark. Both setting selection and calibration scales differ between readers. The linked evidence retains the actual settings, all 224 raw cells and their paired transitions.")
    say("")
    rows=[]
    for k in tables:
        work,family,*_=k.split("/")
        values=[]
        for version,reader in (("original","fixed"),("original","fitted"),("joint","fixed"),("joint","fitted")):
            totals=scored["combined"]["/".join((work,family,version,reader))]["totals"]
            values.append(" / ".join(str(totals[name]) for name in ("full","wrong_removed","refusals")))
        rows.append([work,family,*values])
    table(["Work / batch","Family","Original, fixed","Original, fitted","Revised, fixed","Revised, fitted"],rows)
    say("## Deterministic outcomes and deletion support")
    say("")
    rows=[]
    for k,c in scored["combined"].items():
        if c["primary"] and c["ten_book_mark"] is None:
            out=c["outcomes"]
            rows.append([*k.split("/")[:2],c["distinct_books"],len(out),counts("correct" if r["correct"] else "false" if r["false"] else "refused" if r["refusal"] else "other supported" if r["supported"] else "unsupported" for r in out)])
    table(["Work","Family","Book hashes","Distinct observed book/roster outcomes","Counts after collapsing repetitions"],rows)
    for w in ("Dante","Manzoni"):
        slots=scored["deletion"][w+"/joint/fitted"]
        hashes={s["book"] for s in slots if s["book"] is not None}
        say(f"- {w}: {len(hashes)} distinct available deletion outputs across the ten assigned draws. Six Vitruvius deletion draws were unused by design.")
    say("")
    say("## Other present truths on each true-omission roster")
    say("")
    say("Each row has a true mechanism available among the five candidates. These ten wrong-family omissions per primary mark used exactly the roster that produced the corresponding true-omission calls.")
    say("")
    rows=[]
    for k,d in tables.items():
        for s in d["other_present_on_identical_roster"]:
            rows.append([*k.split("/")[:2],s["truth"],s["i"],s["full_mask_status"]["IT"],s["full_mask_status"]["ZL"],yes(s["supported"]),yes(s["correct"]),", ".join(s["full_admitted"]) or "none"])
    table(["Work","Family absent","Present truth","Draw (0–9)","IT full","ZL full","Joint support","Credited correct","Admitted in either full mask"],rows)
    say("## Deletion-control calls accompanying the four source-free batch marks")
    say("")
    say("Each batch uses the same roster models on all twenty source-based deletion controls. The four columns retain status and all admitted or tied recipients. A missing assessment cannot pass this control.")
    say("")
    for k,d in tables.items():
        if "deletion_on_both_source_works" not in d:continue
        say("### "+" / ".join(k.split("/")[:2]))
        say("")
        rows=[]
        for s in d["deletion_on_both_source_works"]:
            calls=s["calls"]
            renders=[calls[a]["status"]+(" ("+", ".join(calls[a]["recipients"])+")" if calls[a]["recipients"] else "") for a in ("IT/full","ZL/full","IT/reduced","ZL/reduced")]
            rows.append([s["work"],s["slot"],*renders,yes(s["calibrated_reduced"]),yes(s["missing"])])
        table(["Deletion work","Draw","IT full","ZL full","IT reduced","ZL reduced","Calibrated reduced admission to batch family","Missing for family"],rows)
    say("## Resources and interpretation")
    say("")
    available=read("generation_complete.json")
    say(f"The generator sealed {sum(available.values())}/{len(available)} distinct scheduled books. Audit verified {audit['offers']:,} offers, {audit['roster_models']} roster models, {audit['raw_cells']} raw cells and {audit['combined_cells']} combined cells. Support depends on both generated queries and usable reference and calibration books.")
    say("")
    rows=[]
    for key,record in sorted(inv["summary"].items()):
        work,family=key.split("/")
        scheduled=[r for r in inv["records"].values() if (r["work"],r["family"])==(work,family)]
        rows.append([work,family,len(scheduled),sum(r["hash"] is not None for r in scheduled),record["hashes"],record["passages"]])
    table(["Work / batch","Family","Distinct scheduled books","Books sealed","Distinct output hashes","Distinct source interval sets"],rows)
    rows=[]
    for family in sorted({r["family"] for r in inv["records"].values()}):
        folder=root/family
        grants=list(folder.glob("*.grant.json"))
        processes=[json.loads(p.read_bytes()) for p in folder.glob("*.process.json")]
        faults=[json.loads(p.read_bytes()) for p in folder.glob("*.fault.json")]
        scheduled=sum(r["family"]==family for r in inv["records"].values())
        sizes=sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())
        rows.append([family,scheduled,len(grants),len(processes),counts(f["reason"] for f in faults),
                     round(sum(p["whole_python_cpu"] for p in processes),2),sizes])
    table(["Family","Scheduled","Grants issued","Child exits retained","Monitor faults","Measured whole Python CPU seconds","Retained bytes"],rows)
    rows=[]
    for mode in ("scored","audited"):
        r=read(mode+".resources.json")
        rows.append([mode,r["cpu_seconds"],r["final"]["peak_working_set_bytes"],r["final"]["peak_pagefile_bytes"],r["final"]["private_bytes"]])
    table(["Pass","CPU seconds","Peak working set, bytes","Peak pagefile, bytes","Final private bytes"],rows)
    say("The audit replayed decisions from sealed evidence. Reference distances, settings and centroids were computed in the score pass. The historical experiment recognizes particular implementations at this layout. It supplies no manuscript placement, reading or evidence for reopening a literal exclusion. Supervision adjudicates any next prediction on another work or generator lineage.")
    say("")
    say("[All original and revised statistics, fixed and fitted calls, paired transitions, raw half/setting counts, omissions and calibrated reduced views](../results/E2406/whole_work/scored.json) · [Two cross-tables with exact book hashes](../results/E2406/whole_work/descriptive_tables.json) · [Independent audit](../results/E2406/whole_work/audited.json) · [Registered thresholds, historical scope and resource limits](../experiments/E2406_WHOLE_WORK_TOURNAMENT.md)")
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    assert json.loads((ROOT/"binding.json").read_bytes())["registration"]=="E2406"
    with Path("reports/E2406_HISTORICAL_TOURNAMENT_DECISION.md").open("x",encoding="utf-8") as f:
        f.write(report(ROOT))
