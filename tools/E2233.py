"""Frozen delivery for new count-and-extent width comparison."""
from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import count_extent_width_study as study
from tools import E2232 as io

files, write, load, compare, read_archive = io.files, io.write, io.load, io.compare, io.read_archive
SOURCE = {
    'results/E2232/recovery1/producer.json.gz': '4fd221693409723d32122686a1adaddea6c1d651df106d12061012b54024900b',
    'results/E2228/producer_models.json.gz': '44fbacd98eaca171ca7c376ef76347155750063d694d8d8fcea658a463e74b19'}
OWNED_SOURCE = {
    'results/E2232/owned/1795217856727792600/producer.json.gz': '2012ebe9c4136224bf9ec7498a45c3980e1e4487665cc76bb5417ecf8bd26f70',
    'results/E2228/owned/1795196330931457500/producer_models.json.gz': '276dcbed1a09ce0118b2752185d9243011a309de3654072e9f68a16eb07647e6'}
OUT, REG = 'results/E2233', 'data/metadata/E2233_registration.json'
CODE, PROTOCOL = 'tools/E2233.py', 'experiments/E2233_COUNT_EXTENT_WIDTH_PROTOCOL.md'
HARD_SECONDS, MEMORY_BYTES = 13500, 768*1024**2
MAIN_BYTES, TABLE_BYTES = 64*1024**2, 16*1024**2
GENERATION_BYTES, PACKAGE_BYTES = 128*1024**2, 512*1024**2
OWNED_LAYOUT, layout = io.OWNED_LAYOUT, io.layout


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    assert sources == (OWNED_SOURCE if owned else SOURCE)
    phase = 'auditor' if audit else 'producer'
    started, peak, generated_bytes = time.monotonic(), 0, 0
    consumed, outputs, sealed = [], {}, []
    write(out+'/'+phase+'_started.json', dict(pid=os.getpid(), started_unix=time.time(),
        freeze_commit=freeze, owned=owned, source_role='DERIVED_TRAIN_COUNT_EXTENT_WIDTH_COMPARISON'))

    def budget():
        nonlocal peak
        peak = max(peak, files.working_set())
        assert peak < MEMORY_BYTES and time.monotonic()-started < HARD_SECONDS, 'time or memory cap'

    try:
        with (ROOT/out/(phase+'_source_journal.jsonl')).open('xb') as journal, (ROOT/out/(phase+'_progress.jsonl')).open('xb') as progress:
            def checkpoint(value):
                progress.write(files.encode(value)); progress.flush()
                assert progress.tell() < 5*1024**2
                budget()

            parameters = []
            for path, digest in sources.items():
                journal.write(files.encode(dict(path=path, sha256=digest, role='OWNED_INVENTED' if owned else 'DERIVED_TRAIN_KN_WIDTH_SOURCE')))
                journal.flush(); consumed.append(path)
                parameters.append(read_archive(path, digest, MAIN_BYTES))
                budget()

            def seal(packet):
                assert not sealed and len(files.encode(packet)) < TABLE_BYTES
                sealed.append(packet)
                path = out+'/'+phase+'_models.json.gz'
                write(path, packet, True); outputs[path] = files.digest(ROOT/path)
                if audit:
                    original = load(out+'/producer_model_seal.json')
                    assert original['freeze_commit'] == freeze and original['sources'] == sources
                    for p, digest in original['outputs'].items():
                        assert files.digest(ROOT/p) == digest
                    maximum = compare(read_archive(out+'/producer_models.json.gz', original['outputs'][out+'/producer_models.json.gz'], TABLE_BYTES), packet)
                    assert maximum[0] < 1e-8
                write(out+'/'+phase+'_model_seal.json', dict(freeze_commit=freeze, sources=sources,
                    outputs={path: outputs[path]}, original_parameters_changed=False, new_fits=0))
                checkpoint(dict(stage='ORIGINAL_MODEL_DEFINITIONS_SEALED', new_fits=0))

            def save_cohort(view, group, mode, draw, texts):
                nonlocal generated_bytes
                generated_bytes += len(files.encode(texts))
                assert generated_bytes < GENERATION_BYTES
                key = '/'.join((view, group, mode, str(draw)))
                path = out+'/generation/'+phase+'/'+key+'.json.gz'
                write(path, texts, True); outputs[path] = files.digest(ROOT/path)
                return dict(key=key, sha256=outputs[path])

            result = study.evaluate(*parameters, split, folds, audit, owned, budget, checkpoint, seal, save_cohort)
        assert len(sealed) == 1 and len(files.encode(result)) < MAIN_BYTES
        path = out+('/auditor_candidate.json.gz' if audit else '/producer.json.gz')
        write(path, result, True); outputs[path] = files.digest(ROOT/path)
        receipt = dict(status='CANDIDATE_UNVERIFIED' if audit else 'COMPLETE', freeze_commit=freeze,
            outcome=result['outcome'], sources_consumed=consumed, outputs=outputs, owned=owned,
            actual_source_file_admissions=0 if owned else len(consumed), generated_uncompressed_bytes=generated_bytes)
        if audit:
            write(out+'/auditor_candidate.json', receipt)
            p = load(out+'/producer_complete.json')
            assert p['status'] == 'COMPLETE' and p['freeze_commit'] == freeze and p['sources_consumed'] == consumed
            for path, digest in p['outputs'].items():
                assert files.digest(ROOT/path) == digest
            maximum = compare(read_archive(out+'/producer.json.gz', p['outputs'][out+'/producer.json.gz'], MAIN_BYTES), result)
            maximum = compare(read_archive(out+'/producer_models.json.gz', p['outputs'][out+'/producer_models.json.gz'], TABLE_BYTES), sealed[0], 'models', maximum)
            assert maximum[0] < 1e-8
            receipt.update(status='AUDIT_PASS', maximum_audit_delta=maximum)
        assert sum(p.stat().st_size for p in (ROOT/out).rglob('*') if p.is_file()) < PACKAGE_BYTES
        budget()
        receipt.update(seconds=time.monotonic()-started, peak_working_set_bytes=peak)
        write(out+'/'+phase+'_complete.json', receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+'/'+phase+'_original_failure.json', dict(error_type=type(error).__name__, error=str(error),
            traceback=traceback.format_exc(), sources_consumed=consumed, seconds=time.monotonic()-started,
            peak_working_set_bytes=peak))
        raise


def main():
    phase = sys.argv[1]
    assert phase in ('producer', 'auditor', 'preflight')
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = load(REG)
    assert reg['status'] == 'FROZEN_READY' and reg['sources'] == SOURCE
    assert not set(SOURCE) & set(reg['bindings'])
    assert all(files.digest(ROOT/path) == digest for path, digest in reg['bindings'].items())
    assert load(reg['qualification'])['status'] == 'PASS'
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, CODE, PROTOCOL):
        assert sha256(subprocess.check_output(['git', 'show', freeze+':'+path], cwd=ROOT)).hexdigest() == files.digest(ROOT/path)
    if phase == 'preflight':
        print('PREFLIGHT_PASS', flush=True)
        return
    split, folds = layout(False)
    receipt = run_once(SOURCE, split, folds, OUT, phase == 'auditor', freeze)
    print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}), flush=True)


if __name__ == '__main__':
    main()
