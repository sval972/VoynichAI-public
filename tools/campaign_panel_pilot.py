"""Exercise all targets on known generators with declared artificial layout covariates."""
import argparse
import hashlib
import json
from time import perf_counter

from src.statistics.campaign_generators import ROOT, check
from src.statistics.campaign_order import order_features
from src.statistics.campaign_panel import summarize
from src.statistics.campaign_prediction import predict


def fixture_rows(lines):
    # These covariates are supplied for engineering only. They are not predictions.
    rows=[]
    for i,words in enumerate(lines):
        page=i//16
        rows.append(dict(group=str(page),page=str(page),fold=page%2,ordinal=i%16,words=words,
                         start=i%8==1,end=i%8==0,section=str(page%2),hand="1",
                         **{"class":"AB"[page//2%2]}))
    return rows


def run_case(input_path, output_path, witness):
    sample=json.loads(input_path.read_bytes())
    rows=fixture_rows(sample["lines"])
    core=summarize([(r["page"],r["words"]) for r in rows])
    start=perf_counter()
    predictions,support,groups=predict(rows)
    boundary,boundary_support=order_features(rows,witness)
    scores=core["statistics"]|predictions|boundary
    if set(scores)!=set(range(1,28)):
        raise ValueError("Incomplete panel definition")
    data=dict(study="E2359",role="known-input engineering only",model=sample["model"],source=sample["source"],
              source_sha256=hashlib.sha256(input_path.read_bytes()).hexdigest(),projection=witness,
              statistics=scores,core_support=core["support"],predictive_support=support,
              order_support=boundary_support,group_sums=groups,seconds=perf_counter()-start,
              layout="supplied 16-line test pages, 8-line opening markers, artificial hand/sections/classes")
    output_path.write_bytes((json.dumps(data,indent=2)+"\n").encode())
    print(output_path.name,round(data["seconds"],2),"absent",[k for k,v in scores.items() if v is None],flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--case",choices=("timm","naibbe","abbreviate","plain","delete"),required=True)
    parser.add_argument("--witness",choices=("ZL","IT"),required=True)
    args=parser.parse_args()
    folder=ROOT/"results/E2359/generator_pilot_v1"
    output=ROOT/"results/E2359/panel_pilot_v1"
    output.mkdir(exist_ok=True)
    summary=json.loads((folder/"summary.json").read_bytes())
    for item in summary["cases"]:
        if item["model"]!=args.case:
            continue
        source=folder/item["file"]
        check(source,item["sha256"])
        run_case(source,output/(args.witness+"_"+source.name),args.witness)
