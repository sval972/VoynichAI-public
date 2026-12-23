"""One original-volume invented fold for new conditional-width delivery cost."""
from pathlib import Path
import json
import os
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import count_extent_width_study as study
from tools import E2232 as io

SOURCES = {
    'results/E2232/owned/1795217856727792600/producer.json.gz': '2012ebe9c4136224bf9ec7498a45c3980e1e4487665cc76bb5417ecf8bd26f70',
    'results/E2228/owned/1795196330931457500/producer_models.json.gz': '276dcbed1a09ce0118b2752185d9243011a309de3654072e9f68a16eb07647e6'}


def run(audit, directory):
    phase = 'auditor' if audit else 'producer'
    io.write(directory+'/'+phase+'_started.json', dict(pid=os.getpid(), started_unix=time.time(),
        native_source_body_admissions=0, source_role='OWNED_INVENTED_NEW_KN_WIDTH_PURPOSE'))
    started, peak = time.monotonic(), 0

    def budget():
        nonlocal peak
        peak = max(peak, io.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 1200

    parameters = []
    with (ROOT/directory/(phase+'_source_journal.jsonl')).open('xb') as journal:
        for path, sha in SOURCES.items():
            journal.write(io.files.encode(dict(path=path, sha256=sha, role='OWNED_INVENTED')))
            journal.flush()
            parameters.append(io.read_archive(path, sha, 64*1024**2))
    split, folds = io.layout(True)
    frames, fits = study.project(*parameters, split, folds, True, audit, budget)
    setup = time.monotonic()-started
    view, fold = 'ZL_EVA', 0
    fit = fits[view][fold]
    held = [x for x in frames[view] if x['fold'] == fold]
    forecast_start = time.monotonic()
    forecasts = study.forecast(held, fit, audit, budget)
    forecast_seconds = time.monotonic()-forecast_start
    draw_start = time.monotonic()
    hashes, moments = {}, {}
    supplied = study.schedule(held)
    for mi, mode in enumerate(study.MODELS):
        hashes[mode], moments[mode] = [], []
        for cohort in range(2):
            texts = study.draw_schedule(supplied, fit, mode, 2233000+100*mi+cohort, audit, budget)
            hashes[mode].append(study.base.digest(texts))
            moments[mode].append(study.base.moments(held, texts, fit['stock'], audit))
            io.write(directory+'/'+phase+'_'+mode+'_'+str(cohort)+'.json.gz', dict(texts=texts), True)
            print(phase, mode, cohort, 'COMPLETE', flush=True)
    draw_seconds = time.monotonic()-draw_start
    n = sum(len(x['text'].split(' ')) for x in held)
    projection = 1.5*(setup+forecast_seconds*17676/n+draw_seconds*17676*19/(n*2)+120)
    result = dict(status='PASS' if projection < 9000 else 'COST_PARK', audit=audit,
        seconds=time.monotonic()-started, setup_seconds=setup, forecast_seconds=forecast_seconds,
        draw_seconds=draw_seconds, peak_working_set_bytes=peak, records=len(held), words=n,
        forecasts=forecasts, cohort_hashes=hashes, moments=moments,
        conservative_full_phase_seconds=projection, planned_phase_seconds=9000,
        native_source_body_admissions=0)
    io.write(directory+'/'+phase+'_complete.json', result)
    return result


def main():
    directory = sys.argv[1]
    assert directory.startswith('results/preparation/20261120_kn_width/')
    assert not (ROOT/directory).exists()
    print('BENCHMARK_STARTED', directory, flush=True)
    try:
        p = run(False, directory)
        a = run(True, directory)
        assert p['cohort_hashes'] == a['cohort_hashes'] and p['moments'] == a['moments']
        delta = io.compare(p['forecasts'], a['forecasts'])
        assert delta[0] < 1e-8
        result = dict(status='PASS' if p['status'] == a['status'] == 'PASS' else 'COST_PARK',
            maximum_forecast_delta=delta, conservative_seconds=[p['conservative_full_phase_seconds'], a['conservative_full_phase_seconds']],
            native_source_body_admissions=0)
        io.write(directory+'/pair_check.json', result)
        print(json.dumps(result), flush=True)
    except BaseException as error:
        import traceback
        io.write(directory+'/original_failure.json', dict(error_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc(), native_source_body_admissions=0))
        raise


if __name__ == '__main__':
    main()
