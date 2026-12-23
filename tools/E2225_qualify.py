"""Exercise decision branches, literal masses, isolation and input guards."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2225 as run
from tools import E2225_verify as verifier
from tools.qualify_recall_decomposition import kernel
from tools.E2222_qualify import rejects


def entrypoint_check():
    freeze='f'*40
    encoded=b'{"source_free":true}\n'
    originals=(run.load,run.run_once,run.read_archive,run.subprocess.check_output,run.files.digest,sys.argv)
    calls=[]
    def command(arguments,**kwargs):
        if arguments==['git','rev-parse','HEAD']:
            return freeze+'\n'
        assert arguments[:2]==['git','show']
        path=arguments[2].split(':',1)[1]
        assert path in (run.REG,run.CODE,run.PROTOCOL)
        return encoded if path==run.REG else (ROOT/path).read_bytes()
    def digest(path):
        return sha256(encoded).hexdigest() if Path(path).resolve()==(ROOT/run.REG).resolve() else originals[4](path)
    def forbidden(*args,**kwargs):
        raise AssertionError('Original source opening attempted')
    def phase(sources,split,folds,out,audit,commit,owned=False):
        assert sources==run.SOURCE and out==run.OUT and commit==freeze and not owned
        calls.append('auditor' if audit else 'producer')
        return dict(status='SOURCE_FREE_SENTINEL',audit=audit,actual_input_admissions=0)
    try:
        run.load=lambda path:dict(source=run.SOURCE,bindings={},qualification='fake') if path==run.REG else dict(status='COMPLETE',freeze_commit=freeze,outputs={}) if path.endswith('/producer_complete.json') else dict(status='PASS')
        run.subprocess.check_output,run.files.digest=command,digest
        run.read_archive,run.run_once=forbidden,phase
        for audit in (False,True):
            sys.argv=[run.CODE,'--freeze-commit',freeze]+(['--audit'] if audit else [])
            output=StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue())==dict(status='SOURCE_FREE_SENTINEL',audit=audit,actual_input_admissions=0)
    finally:
        run.load,run.run_once,run.read_archive,run.subprocess.check_output,run.files.digest,sys.argv=originals
    return calls


def main():
    start=time.monotonic()
    maximum=[0.,'']
    for event,identity,wanted in ((-.3,0.,'EVENT_ALLOCATION_LOSS_DOMINANT'),
        (0.,-.3,'CONDITIONAL_IDENTITY_LOSS_DOMINANT'),(.1,.1,'OPEN_OR_MIXED_RECALL_DECOMPOSITION')):
        scores=[event+identity,event,identity,identity,0.,event-identity]
        events=[dict(seen=True,scores={kind:scores for kind in run.study.MODELS},observed_repeat=1.,repeat_probabilities=[.5,.6,.7]) for _ in range(20)]
        book={str(group):dict(aggregate=run.study.aggregate(events)) for group in range(30)}
        assessment=run.study.assess(book,2225100)
        maximum=run.compare(assessment,run.study.assess(book,2225100,True),'assessment',maximum)
        assert run.study.verdict({view:dict(assessment=assessment) for view in run.study.native.VIEWS})==wanted
    assert run.study.verdict({'one':dict(assessment=dict(support=dict(passes=False)))})=='UNASSESSABLE_RECALL_DECOMPOSITION'
    prior=run.study.FactoredPrior(['ab aa bb aba ba ']*5,tuple('ab '))
    edge_checks=0
    for stock in (set(),{'aa','a'}, {'a','b'}):
        for width in (1,2,3):
            history=[('a',True),('b',True),('aa',True),('ba',False)]
            instance=kernel(prior,stock,history,width)
            if not __import__('math').isfinite(instance.fresh.log_unknown):
                continue
            actual=run.study.model.partition(instance)
            memory=verifier.LiteralMemory()
            for word,separator in history:
                memory.observe(word,separator)
            expected=verifier.literal_mass(instance.fresh.rows,stock,run.study.compile_stock(stock,prior.alphabet),memory,width,'b'*width)
            maximum=run.compare([run.study.model.encoded(actual[1]),run.study.model.encoded(actual[2])],
                [run.study.model.encoded(expected[1]),run.study.model.encoded(expected[2])],'literal_mass',maximum)
            edge_checks+=1
    # Causal trace invariance under changing the future record and next page.
    weights={'EXACT':dict(weights=[.6,0.,.4]),'SUBSTITUTION':dict(weights=[.5,.2,.3])}
    records=[dict(page='p',locus='p.1',text='a ba ab bb'),dict(page='p',locus='p.2',text='bb a ba'),dict(page='q',locus='q.1',text='ab ba')]
    left=run.study.trace(records,prior,{'aa'},run.study.compile_stock({'aa'},prior.alphabet),weights)
    shared=run.study.trace(records,prior,{'aa'},run.study.compile_stock({'aa'},prior.alphabet),weights,
        mutation=run.study.MutationIndex({'aa'},prior.alphabet))
    assert left==shared
    assert [run.study.unpack(json.loads(run.files.encode(run.study.pack(row))),weights) for row in left]==left
    changed=deepcopy(records)
    changed[1]['text']='aaa b a'
    right=run.study.trace(changed,prior,{'aa'},run.study.compile_stock({'aa'},prior.alphabet),weights)
    maximum=run.compare(left[:4],right[:4],'future_isolation',maximum)
    assert left[-2:]==right[-2:]
    # One complete toy trace independently reconstructs every cache and selected mass.
    proof=verifier.verify_trace(records,prior,{'aa'},run.study.compile_stock({'aa'},prior.alphabet),left,weights)
    layout=run.load(run.LAYOUT)
    archive=run.read_archive(*run.OWNED['native'])
    assert run.study.projected_native(archive,layout['split'],layout['folds'],True)
    guards=0
    for change in (dict(source_role='WRONG'),dict(input_container_role='WRONG'),dict(protected_access=True),
        dict(raw_frames_preserved=False),dict(base_model_parameter_changes=1),dict(query_refits=1),dict(conditional_offset_changes=1)):
        bad=dict(archive,**change)
        rejects(lambda:run.study.projected_native(bad,layout['split'],layout['folds'],True))
        guards+=1
    historical=run.read_archive(*run.OWNED['readable'])
    assert run.study.projected_readable(historical,True)
    for change in (dict(source_role='WRONG'),dict(input_container_role='WRONG'),dict(protected_access=True),
        dict(common_vocabulary_offset=.1),dict(original_stock_changes=1),dict(query_refits=1)):
        rejects(lambda:run.study.projected_readable(dict(historical,**change),True))
        guards+=1
    result=dict(status='PASS',native_entrypoint_branches=entrypoint_check(),actual_input_admissions=0,
        root_outcomes=4,source_guards=guards,literal_edge_cases=edge_checks,causal_future_and_page_isolation=True,
        trace_proof=proof,maximum_delta=maximum,exact_compact_event_roundtrip=True,seconds=time.monotonic()-start)
    destination=sys.argv[sys.argv.index('--output')+1] if '--output' in sys.argv else run.OUT+'/preparation/final_small/qualification.json'
    run.write(destination,result)
    print(json.dumps(result))


if __name__=='__main__':
    main()
