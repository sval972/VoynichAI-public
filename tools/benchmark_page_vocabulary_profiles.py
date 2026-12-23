"""Owned single-view/fold delivery-cost check before full-volume qualification."""
from pathlib import Path
import gzip
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import page_vocabulary_study as study
from tools import E2231 as reference

def run(audit):
    started,peak = time.monotonic(),0
    def budget():
        nonlocal peak
        peak = max(peak,reference.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 1200
    archive = reference.read_archive("results/E2231/owned/1795214995294143400/producer.json.gz",
        "994ea78902f4ced538a05c3aa9e3a6fda296eb9ec836f8c21fe6c3996595f849",64*1024**2)
    models = reference.read_archive("results/E2228/owned/1795196330931457500/producer_models.json.gz",
        "276dcbed1a09ce0118b2752185d9243011a309de3654072e9f68a16eb07647e6",64*1024**2)
    split,folds = reference.layout(True)
    frames,fits = study.projected(archive,models,split,folds,audit,True,budget)
    view,fold = "ZL_EVA",0
    fit = fits[view][fold]
    reserved = [r for r in frames[view] if r["fold"] == 1]
    held = [r for r in frames[view] if r["fold"] == 0]
    fitting_started = time.monotonic()
    fitted = study.reserve_fit(reserved,fit,audit,budget)
    fit_seconds = time.monotonic()-fitting_started
    assert fitted["support"]["passes"]
    forecast_started = time.monotonic()
    forecasts = study.forecast(held,fit,fitted["alpha"],audit,budget)
    forecast_seconds = time.monotonic()-forecast_started
    drawing_started = time.monotonic()
    hashes,diagnostics = {},{}
    for mi,mode in enumerate(study.GEN_MODELS):
        hashes[mode],diagnostics[mode] = [],[]
        for cohort in range(2):
            generated = study.draw(held,fit,fitted["alpha"],mode,2232000+100*mi+cohort,audit,budget)
            hashes[mode].append(study.base.digest(generated["texts"]))
            diagnostics[mode].append(generated["diagnostics"])
    draw_seconds = time.monotonic()-drawing_started
    n = len(forecasts)
    projection = 1.5*(fit_seconds*17676/max(1,fitted["support"]["words"])+
                     forecast_seconds*17676/n+draw_seconds*17676*19/(n*2)+60)
    return dict(status="PASS" if projection < 9000 else "COST_PARK",audit=audit,
        seconds=time.monotonic()-started,peak_working_set_bytes=peak,fit_seconds=fit_seconds,
        forecast_seconds=forecast_seconds,draw_seconds=draw_seconds,word_count=n,
        fitting=fitted,forecasts=forecasts,cohort_hashes=hashes,diagnostics=diagnostics,
        conservative_full_phase_seconds=projection,planned_phase_seconds=9000,
        native_source_body_admissions=0)

if __name__ == "__main__":
    phase = sys.argv[1]
    assert phase in ("producer","auditor")
    out = "results/preparation/20261120_vocab_state/benchmark_"+phase+".json"
    result = run(phase == "auditor")
    reference.write(out,result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("forecasts","fitting","diagnostics")}))
