"""Transport frozen optional width bounds within the reused EVA authority."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1718 as query, E1729 as tails

base,page,encode = query.base,query.page,query.encode
adapter,scope,setup = query.adapter,query.scope,query.setup
TAG = query.TAG
OUT = 'results/E1730'
REG = 'data/metadata/E1730_registration.json'
AUTH = 'data/metadata/E1730_standing_authority_application.json'
PROTOCOL = 'experiments/E1730_REUSED_OPTIONAL_WIDTH_TAIL_PROTOCOL.md'
NEXT = 'experiments/20261107_POST_E1730_TRAIN_PRESELECTION.md'
CODE = 'tools/E1730.py'


def run_once(protected,grant,split,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<120
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def read(v):
                p,h = protected[v]
                assert p not in consumed
                journal.write(encode(dict(path=p,sha256=h,role=TAG)))
                journal.flush()
                consumed.append(p)
                return scope.transport.read_once(p,h)
            lines,identities,shared = query.authorized.transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
            common = set(shared)
            views = {}
            for v in adapter.VIEWS:
                budget()
                rows = [r for r in query.project(lines[v],identities[v],audit) if r['kind']]
                views[v] = dict(full=tails.describe(rows,audit,True),
                                agreed=tails.describe([r for r in rows if r['locus'] in common],audit,False),role=TAG)
                checkpoint(dict(view=v,runs=len(rows),role=TAG))
            a,b = (z['agreed'] for z in views.values())
            assert all(a[k]==b[k] for k in ('runs','groups','width_counts','per_law_counts'))
            incompatible = [m for m in tails.CAPS if all(z['full']['tests'][m]['contradicts'] for z in views.values())]
            unassessable = [m for m in tails.CAPS if any(not z['full']['tests'][m]['supported'] for z in views.values())]
            status = ('ALL_THREE_TAIL_BOUNDS_TRANSPORT' if len(incompatible)==3 else 'PARTIAL_TAIL_TRANSPORT' if incompatible
                      else 'UNASSESSABLE' if len(unassessable)==3 else 'UNRESOLVED')
            result = dict(outcome=status,role=TAG,decision=dict(incompatible=incompatible,unassessable=unassessable),
                          views=views,identities=identities,shared_complete_tails=len(shared))
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    tails.qualify()
    split,_ = setup.layout_metadata()
    groups = [f'f{200+i}' for i in range(17)]
    pages = [g+s for g in groups for s in ('r','v')]
    grant = dict(groups=groups,pages=pages)
    for g in groups:
        split[g] = dict(split='validation',pages=[g+'r',g+'v'])
    protected = {}
    for v in adapter.VIEWS:
        p = out+'/'+v+'.jsonl.gz'
        with gzip.open(ROOT/p,'xb') as f:
            for row in query.authorized.transport.transport.fake_query(v,groups):
                k,j = row['index'],row['source_index']
                row['base'] = list('daiiin' if (j+k)%3==0 else 'daiin' if k%2==0 else 'dain')
                f.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        protected[v] = p,base.sha(p)
    invalid = b'{"source_index":1,"locus":"f200r.1","index":1,"page":"f200r","group":"outside","base":INVALID}\n'
    for audit in (False,True):
        try:
            adapter.ledger(invalid,grant,split,audit)
        except (ValueError,AssertionError) as error:
            assert not isinstance(error,json.JSONDecodeError)
        else:
            raise AssertionError('OUTSIDE_ROLE_DECODED')
        receipt = run_once(protected,grant,split,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='ALL_THREE_TAIL_BOUNDS_TRANSPORT'
    for v in adapter.VIEWS:
        count,words,_,group_count = adapter.EXPECTED[v]
        identity = r['identities'][v]
        assert (len(identity['lines']),identity['words'],len(identity['groups']))==(count,words,group_count)
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['role refusal before spelling','exact conditional probability caps','native metadata loader',
                'full invented two-view dimensions and exact audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg['role']==auth['role']==TAG and reg['train_payload_passes']==0
    assert auth['question_item_id']==grant['question_item_id'] and auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha(CODE)
    assert auth['preselected_train_sha256']==base.sha(NEXT)
    assert not (set(reg['bindings']) & (set(grant['sources'])|set(tails.SOURCE)))
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,_ = setup.layout_metadata()
    protected = {v:(scope.val_path(v),grant['sources'][scope.val_path(v)]) for v in adapter.VIEWS}
    print(json.dumps(run_once(protected,grant,split,OUT,audit,freeze)))


if __name__=='__main__':
    main()
