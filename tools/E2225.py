"""Frozen repeat-event versus conditional-identity decomposition."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import recall_decomposition_study as study
from tools.benchmark_recall_decomposition import OWNED,LAYOUT

files,write,load,compare = study.readable.files,study.readable.write,study.readable.load,study.readable.compare
read_archive = study.readable.read_archive
SOURCE = {
    'native':{'results/E2223/producer.json.gz':'1afa84472504b14968ee6d05ef4e114fdb3da6beae6f08df70b4bca8bbe2788c'},
    'readable':{'results/E2224/producer.json.gz':'10f77a27a6a808e64d11d607300a835b2013691f2aa7782ef9db37dca8790612'}}
OUT,REG = 'results/E2225','data/metadata/E2225_registration.json'
CODE,PROTOCOL = 'tools/E2225.py','experiments/E2225_RECALL_DECOMPOSITION_PROTOCOL.md'
HARD_SECONDS = 9000
MAIN_BYTES,TABLE_BYTES,PACKAGE_BYTES = 48*1024**2,8*1024**2,128*1024**2


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    assert set(sources)=={'native','readable'}
    assert not (ROOT/out/(phase+'_started.json')).exists()
    started,peak = time.monotonic(),0
    consumed = []
    write(out+'/'+phase+'_started.json',dict(freeze_commit=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < HARD_SECONDS, 'time or memory cap'
    try:
        result,tables = {},{}
        with (ROOT/out/(phase+'_progress.jsonl')).open('xb') as stream:
            def checkpoint(row):
                stream.write(files.encode(row))
                stream.flush()
                assert stream.tell() < 5*1024**2
                budget()
            for corpus in ('native','readable'):
                path,expected = next(iter(sources[corpus].items()))
                consumed.append(dict(corpus=corpus,path=path,sha256=expected,
                    role='OWNED_INVENTED' if owned else 'DERIVED_E2223_ALL_TRAIN_FRAMES' if corpus=='native' else 'DERIVED_E2224_HISTORICAL_PAIRED_FRAMES'))
                write(out+'/'+phase+'_'+corpus+'_source_journal.json',dict(consumed=list(consumed)))
                archive = read_archive(path,expected)
                if corpus=='native':
                    result[corpus],tables[corpus] = study.evaluate_native(archive,split,folds,audit,owned,budget,checkpoint)
                else:
                    result[corpus],tables[corpus] = study.evaluate_readable(archive,audit,owned,budget,checkpoint)
                del archive
        result.update(unfamiliar_cohort_only=True,supplied_widths_counts_alphabet_layout=True,
            changed_model_parameters=0,new_rate_searches=0,new_generations=0,shared_class_offset=0.,
            offset_invariance_applies=True,all_pieces_original_unfamiliar_denominator=True,
            numerical_cross_corpus_ranking=False,old_native_historical_TOTAL_identity_checks=True)
        assert len(files.encode(result)) < MAIN_BYTES and len(files.encode(tables)) < TABLE_BYTES
        output = out+('/auditor_candidate.json.gz' if audit else '/producer.json.gz')
        table_path = out+'/'+phase+'_model_tables.json.gz'
        write(output,result,True)
        write(table_path,tables,True)
        outputs = {path:files.digest(ROOT/path) for path in (output,table_path)}
        receipt = dict(status='CANDIDATE_UNVERIFIED' if audit else 'COMPLETE',freeze_commit=freeze,
            outcomes={corpus:result[corpus]['outcome'] for corpus in ('native','readable')},
            sources_consumed=consumed,outputs=outputs,seconds=time.monotonic()-started,peak_working_set_bytes=peak)
        if audit:
            write(out+'/auditor_candidate.json',receipt)
            producer = load(out+'/producer_complete.json')
            assert producer['status']=='COMPLETE' and producer['freeze_commit']==freeze
            assert all(files.digest(ROOT/path)==expected for path,expected in producer['outputs'].items())
            delta = compare(read_archive(out+'/producer.json.gz',producer['outputs'][out+'/producer.json.gz']),result)
            delta = compare(read_archive(out+'/producer_model_tables.json.gz',producer['outputs'][out+'/producer_model_tables.json.gz'],TABLE_BYTES),
                read_archive(table_path,outputs[table_path],TABLE_BYTES),'tables',delta)
            receipt.update(status='AUDIT_PASS',maximum_audit_delta=delta)
        assert sum(path.stat().st_size for path in (ROOT/out).rglob('*') if path.is_file()) < PACKAGE_BYTES
        budget()
        receipt.update(seconds=time.monotonic()-started,peak_working_set_bytes=peak)
        write(out+'/'+phase+'_complete.json',receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json',dict(type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),sources_consumed=consumed,seconds=time.monotonic()-started,peak_working_set_bytes=peak))
        raise


def main():
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    registration = load(REG)
    assert registration['source']==SOURCE
    assert not {path for sources in SOURCE.values() for path in sources} & set(registration['bindings'])
    assert all(files.digest(ROOT/path)==expected for path,expected in registration['bindings'].items())
    assert load(registration['qualification'])['status']=='PASS'
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',freeze+':'+path],cwd=ROOT)).hexdigest()==files.digest(ROOT/path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    audit = '--audit' in sys.argv
    if audit:
        producer = load(OUT+'/producer_complete.json')
        assert producer['status']=='COMPLETE' and producer['freeze_commit']==freeze
        assert all(files.digest(ROOT/path)==expected for path,expected in producer['outputs'].items())
    split,folds = study.native.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
