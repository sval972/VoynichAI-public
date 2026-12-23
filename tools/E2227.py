"""Frozen all-fit return calibration under the standing reused-EVA authority."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import reused_recall_calibration as study

files,write,load,compare=study.original.files,study.original.write,study.original.load,study.original.compare
read_archive=study.original.read_archive
custody=study.custody
TAG=custody.TAG
GRANT=custody.GRANT
TRAIN_SOURCES={
    'results/E2225/producer.json.gz':'e34ff8be5e1be621e0097e9e6b0e6377a7fe8a9b8ddb30b83ed29d100dd7d4b4',
    'results/E2225/producer_model_tables.json.gz':'39e8d2850d559d0633f7eaf8efc545074baaf97c1d4db67aeea9619b47115faf'}
OWNED_TRAIN={
    'results/E2225/owned/1795181059440493500/producer.json.gz':'ba80c3406cf394e3da77cc2f47896d3863193dba87bb690e222949916ba49ccc',
    'results/E2225/owned/1795181059440493500/producer_model_tables.json.gz':'2346965386dd835a59155fd05a8cdc0dff8a923ea3a9db977b71c02f9082f806'}
LAYOUT='results/E2225/owned/1795181059440493500/invented_layout.json'
OUT,REG='results/E2227','data/metadata/E2227_registration.json'
AUTH='data/metadata/E2227_standing_authority_application.json'
CODE='tools/E2227.py'
PROTOCOL='experiments/E2227_REUSED_RECALL_CALIBRATION_PROTOCOL.md'
NEXT='experiments/20261120_POST_RECALL_TRANSPORT_PRESELECTED_TRAIN.md'
PACKET='frozen_five_fit_unfamiliar_return_calibration_v1'
HARD_SECONDS=600
MAIN_BYTES,SEAL_BYTES,PACKAGE_BYTES=8*1024**2,8*1024**2,64*1024**2


def run_once(protected,train,grant,split,out,audit,freeze,owned=False):
    phase='auditor' if audit else 'producer'
    started,peak=time.monotonic(),0
    consumed=[]
    write(out+'/'+phase+'_started.json',dict(freeze_commit=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak=max(peak,files.working_set())
        assert peak<768*1024**2 and time.monotonic()-started<HARD_SECONDS,'time or memory cap'
    try:
        with (ROOT/out/(phase+'_source_journal.jsonl')).open('xb') as journal, (
                ROOT/out/(phase+'_progress.jsonl')).open('xb') as progress:
            def mark(path,digest,role):
                assert path not in consumed
                journal.write(files.encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
                budget()
            def checkpoint(row):
                progress.write(files.encode(row))
                progress.flush()
                assert progress.tell()<2*1024**2
                budget()
            assert len(train)==2 and set(protected)==set(study.VIEWS)
            params=[]
            for path,digest in train.items():
                mark(path,digest,'OWNED_MODEL_DEFINITION' if owned else 'FROZEN_TRAIN_MODEL_DEFINITION')
                params.append(read_archive(path,digest,64*1024**2))
            fits,packet=study.seal_models(*params,grant,split,owned)
            del params
            assert len(files.encode(packet))<SEAL_BYTES
            seal=out+'/'+phase+'_train_models.json.gz'
            write(seal,packet,True)
            if audit:
                original=load(out+'/producer_train_seal.json')
                assert original['freeze_commit']==freeze and original['sources']==train
                candidate=out+'/producer_train_models.json.gz'
                assert original['models']=={candidate:files.digest(ROOT/candidate)}
                assert compare(read_archive(candidate,original['models'][candidate],SEAL_BYTES),packet)[0]==0.
            seal_digest=files.digest(ROOT/seal)
            write(out+'/'+phase+'_train_seal.json',dict(freeze_commit=freeze,sources=train,
                models={seal:seal_digest},both_witnesses_five_fits=True,sealed_before_any_protected_read=True))
            checkpoint(dict(stage='ALL_TRAIN_MODELS_SEALED',models=10,sha256=seal_digest))
            def read(view):
                path,digest=protected[view]
                mark(path,digest,TAG)
                return custody.scope.transport.read_once(path,digest)
            lines,coverage=custody.projection.projected_validation(
                read,grant,split,audit,budget,checkpoint,owned)
            cells,counts,digests={},{},{}
            for view in study.VIEWS:
                records=custody.query_records(lines[view],coverage[view],audit)
                current,ledger,identity=study.project_view(records,fits[view],view,audit,budget,checkpoint)
                cells.update(current)
                counts.update(ledger)
                digests.update(identity)
            assert sha256(files.encode(study.export_models(fits,packet))).hexdigest()==sha256(files.encode(packet)).hexdigest()
            assessment=study.assess(cells,audit,grant['groups'])
            result=dict(outcome=study.verdict(assessment),assessment=assessment,cells=study.compact(cells),
                counts=counts,cohort_identity_sha256=digests,validation_projection=coverage,
                role=TAG,independent_confirmation=False,group_roster=grant['groups'],
                global_model_parameters_changed=0,new_rates=0,new_generations=0,
                original_MS_first_words_omitted=True,all_retained_words_update_causal_state=True,
                supplied_widths_layout_counts_alphabet=True,model_seal_sha256=seal_digest)
        budget()
        assert len(files.encode(result))<MAIN_BYTES
        output=out+('/auditor_candidate.json.gz' if audit else '/producer.json.gz')
        write(output,result,True)
        receipt=dict(status='CANDIDATE_UNVERIFIED' if audit else 'COMPLETE',freeze_commit=freeze,
            outcome=result['outcome'],sources_consumed=consumed,
            outputs={output:files.digest(ROOT/output),seal:seal_digest},
            seconds=time.monotonic()-started,peak_working_set_bytes=peak)
        if audit:
            write(out+'/auditor_candidate.json',receipt)
            p=load(out+'/producer_complete.json')
            assert p['status']=='COMPLETE' and p['freeze_commit']==freeze and p['sources_consumed']==consumed
            assert all(files.digest(ROOT/path)==digest for path,digest in p['outputs'].items())
            maximum=compare(read_archive(out+'/producer.json.gz',p['outputs'][out+'/producer.json.gz'],MAIN_BYTES),result)
            assert maximum[0]<1e-8
            receipt.update(status='AUDIT_PASS',maximum_audit_delta=maximum)
        assert sum(path.stat().st_size for path in (ROOT/out).rglob('*') if path.is_file())<PACKAGE_BYTES
        budget()
        receipt.update(seconds=time.monotonic()-started,peak_working_set_bytes=peak)
        write(out+'/'+phase+'_complete.json',receipt)
        return receipt
    except BaseException as error:
        import traceback
        protected_opened=any(path in {p for p,d in protected.values()} for path in consumed)
        write(out+'/'+phase+'_original_failure.json',dict(type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),sources_consumed=consumed,
            protected_opened=protected_opened,remaining_protected_passes_retired=protected_opened,
            seconds=time.monotonic()-started,peak_working_set_bytes=peak))
        raise


def frozen_scope():
    reg,grant,auth=load(REG),load(GRANT),load(AUTH)
    custody.scope.check_scope(reg,grant,auth)
    assert reg['role']==auth['role']==TAG and reg['train_sources']==TRAIN_SOURCES
    assert reg['projection']==auth['projection']==PACKET
    assert auth['question_item_id']==grant['question_item_id']
    for path,key in ((REG,'registration_sha256'),(GRANT,'standing_grant_sha256'),
        (CODE,'code_sha256'),(PROTOCOL,'protocol_sha256'),(NEXT,'preselected_train_sha256')):
        assert auth[key]==files.digest(ROOT/path)
    assert not set(reg['bindings'])&(set(TRAIN_SOURCES)|set(grant['sources']))
    assert all(files.digest(ROOT/path)==digest for path,digest in reg['bindings'].items())
    assert load(reg['qualification'])['status']=='PASS'
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,CODE,PROTOCOL,NEXT):
        assert sha256(subprocess.check_output(['git','show',freeze+':'+path],cwd=ROOT)).hexdigest()==files.digest(ROOT/path)
    return grant,freeze


def main():
    grant,freeze=frozen_scope()
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds=custody.setup.layout_metadata()
    assert all(split[group]['split']=='validation' and set(split[group]['pages'])>={group+'r',group+'v'} for group in grant['groups'])
    protected={view:(custody.scope.val_path(view),grant['sources'][custody.scope.val_path(view)]) for view in study.VIEWS}
    audit='--audit' in sys.argv
    phase='auditor' if audit else 'producer'
    assert not (ROOT/OUT/(phase+'_started.json')).exists()
    assert not any((ROOT/OUT/(p+'_original_failure.json')).exists() for p in ('producer','auditor'))
    if audit:
        receipt=load(OUT+'/producer_complete.json')
        assert receipt['status']=='COMPLETE' and receipt['freeze_commit']==freeze
        assert receipt['sources_consumed']==[*TRAIN_SOURCES,*[protected[v][0] for v in study.VIEWS]]
        assert all(files.digest(ROOT/path)==digest for path,digest in receipt['outputs'].items())
    print(json.dumps(run_once(protected,TRAIN_SOURCES,grant,split,OUT,audit,freeze)))


if __name__=='__main__':
    main()
