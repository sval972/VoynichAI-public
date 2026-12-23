"""Qualify source guards, model seals, native dispatch and rebuilt decisions."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2227 as run
from tools import E2227_verify as verifier
from tools.qualify_reused_recall import branches,trace_kernel
from src.statistics.factored_word_rows import FactoredPrior


def rejects(action):
    try:
        action()
    except (AssertionError,ValueError,PermissionError):
        return
    raise AssertionError('Guard failed')


def entrypoint_check():
    freeze='f'*40
    original=(run.load,run.run_once,run.read_archive,run.subprocess.check_output,run.files.digest,sys.argv)
    grant=run.load(run.GRANT)
    encoded={path:json.dumps(dict(path=path)).encode() for path in (run.REG,run.AUTH)}
    def digest(path):
        relative=Path(path).resolve().relative_to(ROOT).as_posix()
        assert relative not in set(run.TRAIN_SOURCES)|set(grant['sources']),'Original source hashing attempted'
        return sha256(encoded[relative]).hexdigest() if relative in encoded else original[4](path)
    def command(arguments,**kwargs):
        if arguments==['git','rev-parse','HEAD']:
            return freeze+'\n'
        assert arguments[:2]==['git','show']
        path=arguments[2].split(':',1)[1]
        return encoded[path] if path in encoded else (ROOT/path).read_bytes()
    reg=dict(sources=grant['sources'],groups=grant['groups'],pages=grant['pages'],
        passes_per_file=dict(producer=1,auditor=1),role=run.TAG,train_sources=run.TRAIN_SOURCES,
        projection=run.PACKET,bindings={},qualification='source_free_qualification')
    auth=dict(reg,status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True,
        question_item_id=grant['question_item_id'])
    for path,key in ((run.REG,'registration_sha256'),(run.GRANT,'standing_grant_sha256'),
        (run.CODE,'code_sha256'),(run.PROTOCOL,'protocol_sha256'),(run.NEXT,'preselected_train_sha256')):
        auth[key]=digest(ROOT/path)
    calls=[]
    def load(path):
        if path==run.REG:
            return reg
        if path==run.AUTH:
            return auth
        if path==run.GRANT:
            return grant
        if path.endswith('/producer_complete.json'):
            return dict(status='COMPLETE',freeze_commit=freeze,outputs={},
                sources_consumed=[*run.TRAIN_SOURCES,*[run.custody.scope.val_path(v) for v in run.study.VIEWS]])
        assert path=='source_free_qualification'
        return dict(status='PASS')
    def forbidden(*args,**kwargs):
        raise AssertionError('Original payload opening attempted')
    def phase(protected,train,received,split,out,audit,commit,owned=False):
        assert train==run.TRAIN_SOURCES and received==grant and out==run.OUT and commit==freeze and not owned
        assert set(protected)==set(run.study.VIEWS)
        calls.append('auditor' if audit else 'producer')
        return dict(status='SOURCE_FREE_SENTINEL',actual_source_admissions=0,audit=audit)
    try:
        run.load,run.run_once,run.read_archive=load,phase,forbidden
        run.subprocess.check_output,run.files.digest=command,digest
        for audit in (False,True):
            sys.argv=[run.CODE,'--freeze-commit',freeze]+(['--audit'] if audit else [])
            output=StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue())==dict(status='SOURCE_FREE_SENTINEL',actual_source_admissions=0,audit=audit)
    finally:
        run.load,run.run_once,run.read_archive,run.subprocess.check_output,run.files.digest,sys.argv=original
    return calls


def main():
    started=time.monotonic()
    kernel=run.load('results/preparation/20261120_reused_recall/canonical_kernel_qualification.json')
    assert kernel['status']=='PASS'
    split=run.load(run.LAYOUT)['split']
    grant=dict(groups=['f'+str(400+i) for i in range(17)])
    meta,tables=[run.read_archive(path,digest,64*1024**2) for path,digest in run.OWNED_TRAIN.items()]
    fits,sealed=run.study.seal_models(meta,tables,grant,split,True)
    assert run.compare(run.study.export_models(fits,sealed),sealed)[0]==0
    assert all(not fit['prior'].p.flags.writeable for models in fits.values() for fit in models)
    guards=0
    for key,value in (('protected_access',True),('source_role','WRONG'),('original_MS_first_words_omitted',False)):
        old=meta['native'][key]
        meta['native'][key]=value
        rejects(lambda:run.study.seal_models(meta,tables,grant,split,True))
        meta['native'][key]=old
        guards+=1
    rejects(lambda:run.study.seal_models(meta,tables,dict(groups=list(split)),split,True))
    guards+=1
    weight=meta['native']['representations']['ZL_EVA']['mixture_fits']['0']['models']['EXACT']['weights']
    old=weight[1]
    weight[1]=.01
    rejects(lambda:run.study.seal_models(meta,tables,grant,split,True))
    weight[1]=old
    guards+=1
    tiny=FactoredPrior(['ab ba ab ']*3,tuple('ab '))
    for audit in (False,True):
        state=trace_kernel(tiny,{'a','b'},[('a',True),('b',True)],1,audit)
        assert run.study.forecasts(*state,1,audit)==(frozenset(),0,0.,0.)
    outcomes=[]
    roster=['g'+str(i) for i in range(17)]
    lam=(.05-.0005)/(1-.0005)
    teacher_seal=dict(views={view:{str(fold):dict(weights=[1-lam,0.,lam]) for fold in range(5)} for view in run.study.VIEWS})
    for hits in (lambda group:2,lambda group:5,lambda group:10,lambda group:1 if group%2 else 9):
        cells=branches(hits)
        assessment=run.study.assess(cells,group_roster=roster)
        counts={panel:{group:dict(words=600,unfamiliar=600,familiar=0,outside_width=0,no_pool=0,
            uncertain_edge=0,outside_cells=0,eligible=600) for group in roster} for panel in run.study.PANELS}
        result=dict(cells=run.study.compact(cells),assessment=assessment,counts=counts,group_roster=roster,
            outcome=run.study.verdict(assessment))
        assert verifier.rebuild(result,teacher_seal)['status']=='PASS'
        outcomes.append(result['outcome'])
    scope_grant=run.load(run.GRANT)
    reg={k:scope_grant[k] for k in ('sources','groups','pages')}
    reg['passes_per_file']=dict(producer=1,auditor=1)
    auth=dict(reg,status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True)
    run.custody.scope.check_scope(reg,scope_grant,auth)
    for key in ('sources','groups','pages','passes_per_file'):
        bad=dict(reg)
        bad[key]={} if isinstance(reg[key],dict) else []
        rejects(lambda:run.custody.scope.check_scope(bad,scope_grant,auth))
        guards+=1
    proof=dict(status='PASS',actual_model_definition_admissions=0,actual_protected_source_admissions=0,
        owned_model_definitions_only=True,frozen_global_model_count=10,guards=guards,
        empty_unfamiliar_universe=True,independent_teacher_outcomes=outcomes,
        native_entrypoint_branches=entrypoint_check(),seconds=time.monotonic()-started)
    run.write(run.OUT+'/preparation/small/qualification.json',proof)
    print(json.dumps(proof))


if __name__=='__main__':
    main()
