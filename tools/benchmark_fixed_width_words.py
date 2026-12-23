"""Forecast fixed-width execution using only existing full-size invented frames."""
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2217 as run


def main():
    archive=run.read_archive(run.OWNED_SOURCE,run.OWNED_SHA)
    packet=run.load(run.OWNED_LAYOUT)
    frames=run.projected(archive,packet["split"],packet["folds"],True)
    components={view:run.core.reconstruct(records)[0] for view,records in frames.items()}
    timings={}
    for audit in (False,True):
        start=time.monotonic()
        score=0.
        for view,records in frames.items():
            for group in sorted({row["group"] for row in records}):
                indices=[i for i,row in enumerate(records) if row["group"]==group]
                members=[records[i] for i in indices]
                held=members[0]["fold"]
                prior,widths,stock=components[view][held]
                mixture=archive["views"][view]["fits"][str(held)]["mixture"]
                panels,_,_=run.forecasts(members,indices,prior,widths,stock,mixture,audit)
                score+=sum(panels["FULL"]["sums"])
        score_seconds=time.monotonic()-start
        start=time.monotonic()
        digests=[]
        for vi,(view,records) in enumerate(frames.items()):
            for gi,group in enumerate(sorted({row["group"] for row in records})):
                members=[row for row in records if row["group"]==group]
                held=members[0]["fold"]
                prior,_,stock=components[view][held]
                mixture=archive["views"][view]["fits"][str(held)]["mixture"]
                layout=run.model.shapes(members)
                for mi in range(2):
                    texts=run.model.draw(layout,prior,mixture,mi==1,221700000+1000000*vi+10000*gi,audit)
                    digests.append(run.base.digest(texts))
                    run.base.moments(members,texts,stock,audit)
        cohort_seconds=time.monotonic()-start
        timings["auditor" if audit else "producer"]=dict(score_seconds=score_seconds,
            two_model_cohort_seconds=cohort_seconds,score_sum=score,generation_digests=digests,
            conservative_forecast=1.75*(score_seconds+19*cohort_seconds)+30)
    run.base.compare(timings["producer"]["score_sum"],timings["auditor"]["score_sum"])
    assert timings["producer"]["generation_digests"]==timings["auditor"]["generation_digests"]
    proof=dict(status="ADMIT" if max(cell["conservative_forecast"] for cell in timings.values())<run.HARD_SECONDS else "PARK_COST",
        timings=timings,actual_payload_reads=0,protected_payload_reads=0,seconds_cap=run.HARD_SECONDS)
    run.write("results/preparation/20261119_fixed_width_words/cost_forecast.json",proof)
    print({key:{name:value for name,value in cell.items() if name!="generation_digests"} for key,cell in timings.items()})
    print(proof["status"])


if __name__=="__main__":
    main()
