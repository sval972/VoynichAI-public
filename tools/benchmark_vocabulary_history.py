"""Forecast exact expectation analysis using one original invented cohort."""
from math import fsum
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2217 as previous
from tools import vocabulary_history as history
from src.statistics import stopped_word_stock as stock_law

SOURCE="results/E2217/owned/1795112412086524200/producer.json.gz"
SHA="5257bd70762a0b2edd86a980e62bd59fe99f18a090a04642b0aa0e31ac3c832c"
LAYOUT="results/E2217/owned/1795112412086524200/invented_layout.json"
OUT="results/preparation/20261119_vocabulary_history"


def main():
    archive=previous.read_archive(SOURCE,SHA)
    packet=previous.load(LAYOUT)
    frames=previous.schema.projected(archive,packet["split"],packet["folds"],True)
    fits={view:previous.core.reconstruct(records)[0] for view,records in frames.items()}
    compiled={view:{held:stock_law.compile_stock(parts[2],previous.reference.ALPHABET)
                    for held,parts in groups.items()} for view,groups in fits.items()}
    timings={}
    vectors={}
    for audit in (False,True):
        start=time.monotonic()
        native_values=[]
        def budget():
            assert time.monotonic()-start<600,"OWNED_PROBE_COST_CAP"
        for view,records in frames.items():
            for group,saved in archive["views"][view]["ledger"].items():
                members=[records[index] for index in saved["record_indices"]]
                held=members[0]["fold"]
                prior,_,stock=fits[view][held]
                mixture=archive["views"][view]["fits"][str(held)]["mixture"]
                result=history.trace(members,[row["text"] for row in members],prior,compiled[view][held],stock,mixture,
                                     audit,[word[3] for word in saved["words"]])
                native_values.extend(result["probabilities"])
                budget()
        native_seconds=time.monotonic()-start
        start=time.monotonic()
        generated_values=[]
        replays=0
        for view,records in frames.items():
            for group,saved in archive["views"][view]["ledger"].items():
                members=[records[index] for index in saved["record_indices"]]
                held=members[0]["fold"]
                prior,_,stock=fits[view][held]
                mixture=archive["views"][view]["fits"][str(held)]["mixture"]
                layout=previous.model.shapes(members)
                for mi,name in enumerate(previous.MODELS):
                    texts=previous.model.draw(layout,prior,mixture,mi==1,saved["seed"],audit)
                    assert previous.base.digest("\n".join(texts))==saved["generation"][name][0]["sha256"]
                    assert previous.base.moments(members,texts,stock,audit)==saved["generation"][name][0]["moments"]
                    result=history.trace(members,texts,prior,compiled[view][held],stock,mixture,audit)
                    generated_values.extend(row[mi] for row in result["probabilities"])
                    replays+=1
                    budget()
        generated_seconds=time.monotonic()-start
        phase="auditor" if audit else "producer"
        vectors[phase]=dict(native=native_values,generated=generated_values)
        timings[phase]=dict(native_seconds=native_seconds,two_model_cohort_seconds=generated_seconds,
            conservative_forecast=1.5*(native_seconds+19*generated_seconds)+30,
            original_cohort_replays=replays,native_word_events=len(native_values),
            generated_word_events=len(generated_values))
    delta=previous.base.compare(vectors["producer"],vectors["auditor"])
    proof=dict(status="ADMIT" if max(cell["conservative_forecast"] for cell in timings.values())<1800 else "PARK_COST",
        timings=timings,maximum_audit_delta=delta,actual_payload_reads=0,protected_payload_reads=0,
        original_generation_sidecar_reads=0,seconds_per_phase_cap=1800)
    previous.write(OUT+"/cost_forecast.json",proof)
    print(proof)


if __name__=="__main__":
    try:
        main()
    except BaseException as error:
        import traceback
        previous.write(OUT+"/original_cost_failure.json",dict(type=type(error).__name__,error=str(error),traceback=traceback.format_exc()))
        raise
