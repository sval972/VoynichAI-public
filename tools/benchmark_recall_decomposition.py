"""Bound a one-fold, both-corpus invented delivery cost probe."""
from pathlib import Path
from math import fsum
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import recall_decomposition_study as study

PREP = 'results/preparation/20261120_recall_decomposition'
OWNED = {
    'native':('results/E2223/owned/1795150369565387600/producer.json.gz',
              '168dd169130778aa30f87794dc5af51c6a98d2980a1cecdf6d5e0ebdba3dd88f'),
    'readable':('results/E2224/owned/1795164897236828600/producer.json.gz',
                '2f16fa5c14d224a05e0242a5af20388c71d785344e08b01f70833a985e87b3df')}
LAYOUT = 'results/E2223/owned/1795150369565387600/invented_layout.json'


def main():
    global PREP
    if '--output' in sys.argv:
        PREP=sys.argv[sys.argv.index('--output')+1]
    files,write = study.native.files,study.native.write
    start,peak = time.monotonic(),0
    write(PREP+'/prototype_started.json',dict(actual_input_admissions=0,fold=0,total_seconds_cap=2400,phase_forecast_cap=9000))
    timings,outputs = {},{}
    def budget():
        nonlocal peak
        peak = max(peak,files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-start < 2400
    try:
        for corpus,(path,expected) in OWNED.items():
            outputs[corpus] = []
            for audit in (False,True):
                phase = 'auditor' if audit else 'producer'
                now = time.monotonic()
                archive = study.readable.read_archive(path,expected)
                with (ROOT/(PREP+'/'+corpus+'_'+phase+'_progress.jsonl')).open('xb') as stream:
                    def checkpoint(row):
                        stream.write(files.encode(row))
                        stream.flush()
                        budget()
                    if corpus == 'native':
                        layout = study.native.load(LAYOUT)
                        result,tables = study.evaluate_native(archive,layout['split'],layout['folds'],audit,True,budget,checkpoint,0)
                    else:
                        result,tables = study.evaluate_readable(archive,audit,True,budget,checkpoint,0)
                seconds = time.monotonic()-now
                outputs[corpus].append((result,tables))
                timings[corpus+'_'+phase] = dict(seconds=seconds,conservative_full_seconds=seconds*7.5,
                    unfamiliar_targets=sum(row['assessment']['support']['words'] for row in result['representations'].values()))
                write(PREP+'/prototype_'+corpus+'_'+phase+'.json',timings[corpus+'_'+phase])
            difference = study.native.base.compare(list(outputs[corpus][0]),list(outputs[corpus][1]))
            write(PREP+'/prototype_'+corpus+'_comparison.json',dict(status='PASS',maximum_delta=difference))
            del outputs[corpus]
        combined={phase:fsum(timings[corpus+'_'+phase]['conservative_full_seconds'] for corpus in OWNED) for phase in ('producer','auditor')}
        forecast = dict(status='CONTINUE' if max(combined.values()) < 9000 else 'PARK_COST', combined_phase_forecasts=combined,
            timings=timings,seconds=time.monotonic()-start,peak_working_set_bytes=peak,actual_input_admissions=0)
        write(PREP+'/cost_forecast.json',forecast)
        print(json.dumps(forecast))
    except BaseException as error:
        import traceback
        write(PREP+'/prototype_original_failure.json',dict(error=str(error),type=type(error).__name__,
            traceback=traceback.format_exc(),seconds=time.monotonic()-start,actual_input_admissions=0))
        raise


if __name__ == '__main__':
    main()
