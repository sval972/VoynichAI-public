"""Frozen common-support calibration of current unfamiliar cache-return laws."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import current_recall_calibration as study

files,write,load,compare=study.reference.files,study.reference.write,study.reference.load,study.reference.compare
read_archive=study.reference.read_archive
SOURCE={'results/E2225/producer.json.gz':'e34ff8be5e1be621e0097e9e6b0e6377a7fe8a9b8ddb30b83ed29d100dd7d4b4'}
OWNED_SOURCE='results/E2225/owned/1795181059440493500/producer.json.gz'
OWNED_SHA='ba80c3406cf394e3da77cc2f47896d3863193dba87bb690e222949916ba49ccc'
OUT,REG='results/E2226','data/metadata/E2226_registration.json'
CODE,PROTOCOL='tools/E2226.py','experiments/E2226_CURRENT_RECALL_MATCH_PROTOCOL.md'
HARD_SECONDS=300
MAIN_BYTES,PACKAGE_BYTES=8*1024**2,32*1024**2


def run_once(path,expected,out,audit,freeze,owned=False):
    phase='auditor' if audit else 'producer'
    assert not (ROOT/out/(phase+'_started.json')).exists()
    start,peak=time.monotonic(),0
    write(out+'/'+phase+'_started.json',dict(freeze_commit=freeze,owned=owned))
    write(out+'/'+phase+'_source_journal.json',dict(path=path,sha256=expected,
        role='OWNED_INVENTED_CURRENT_RECALL' if owned else 'DERIVED_E2225_CURRENT_RECALL_NUMERIC_RECORDS'))
    def budget():
        nonlocal peak
        peak=max(peak,files.working_set())
        assert peak<768*1024**2 and time.monotonic()-start<HARD_SECONDS,'time or memory cap'
    try:
        result=study.evaluate(read_archive(path,expected),audit,owned,budget)
        assert len(files.encode(result))<MAIN_BYTES
        output=out+('/auditor_candidate.json.gz' if audit else '/producer.json.gz')
        write(output,result,True)
        receipt=dict(status='CANDIDATE_UNVERIFIED' if audit else 'COMPLETE',freeze_commit=freeze,
            outcome=result['outcome'],sources_consumed=[path],outputs={output:files.digest(ROOT/output)},
            seconds=time.monotonic()-start,peak_working_set_bytes=peak)
        if audit:
            write(out+'/auditor_candidate.json',receipt)
            p=load(out+'/producer_complete.json')
            assert p['status']=='COMPLETE' and p['freeze_commit']==freeze
            assert all(files.digest(ROOT/name)==digest for name,digest in p['outputs'].items())
            maximum=compare(read_archive(out+'/producer.json.gz',p['outputs'][out+'/producer.json.gz'],MAIN_BYTES),result)
            receipt.update(status='AUDIT_PASS',maximum_audit_delta=maximum)
        assert sum(p.stat().st_size for p in (ROOT/out).rglob('*') if p.is_file())<PACKAGE_BYTES
        budget()
        receipt.update(seconds=time.monotonic()-start,peak_working_set_bytes=peak)
        write(out+'/'+phase+'_complete.json',receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json',dict(type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),sources_consumed=[path],seconds=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def main():
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    reg=load(REG)
    assert reg['source']==SOURCE and not set(SOURCE)&set(reg['bindings'])
    assert all(files.digest(ROOT/path)==digest for path,digest in reg['bindings'].items())
    assert load(reg['qualification'])['status']=='PASS'
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',freeze+':'+path],cwd=ROOT)).hexdigest()==files.digest(ROOT/path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    audit='--audit' in sys.argv
    if audit:
        p=load(OUT+'/producer_complete.json')
        assert p['status']=='COMPLETE' and p['freeze_commit']==freeze
        assert all(files.digest(ROOT/path)==digest for path,digest in p['outputs'].items())
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()
