"""Transport exact coherent duration and scaffold constraints under standing scope."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1689 as transport, E1700 as prior, E1621 as duration

base, page, encode = prior.base, prior.page, prior.encode
adapter, scope, setup = transport.adapter, transport.scope, transport.setup
OUT = 'results/E1708'
REG = 'data/metadata/E1708_registration.json'
AUTH = 'data/metadata/E1708_standing_authority_application.json'
PROTOCOL = 'experiments/E1708_REUSED_RUN_SIGNATURE_PROTOCOL.md'
NEXT = 'experiments/20261107_POST_E1708_TRAIN_PRESELECTION.md'
CODE = 'tools/E1708.py'
TAG = transport.TAG
SIGNS = prior.SIGNS


def alignment(records, audit, budget):
    left, right = [records[v] for v in adapter.VIEWS]
    loci = sorted(left.keys() & right.keys())
    sizes = [(1+sum(map(len,left[l][2])))*(1+sum(map(len,right[l][2]))) for l in loci]
    support = dict(common_lines=len(loci), cells=sum(sizes), largest=max(sizes,default=0))
    if support['cells'] > 15_000_000 or support['largest'] > 250_000:
        return None, None, support
    rows, entries = [], {v: {} for v in adapter.VIEWS}
    for l in loci:
        budget()
        g,p,a = left[l]
        rg,rp,b = right[l]
        assert (g,p)==(rg,rp)
        cost,count,_,matches = prior.aligned.align.model.mapping(a,b,audit)
        m = [[i+1,j+1,prior.edits.word_hash(a[i]),prior.edits.word_hash(b[j]),'ALIGNED',[]] for i,j in matches]
        rows.append(dict(locus=l,group=g,page=p,cost=cost,optimal_paths=count,matched=m))
        for v,tail in zip(adapter.VIEWS,(a,b),strict=True):
            entries[v][l] = dict(tokens=['',*tail])
    return entries, rows, support


def moment(fixed, options, sign, index, audit, budget):
    all_states, omitted, capacity = {}, [], [0]
    for g in sorted(fixed.keys() | options.keys()):
        rows = prior.frontier(fixed[g],options[g],audit,budget,capacity)
        if min(n for n,_,_ in rows)==0:
            omitted.append(g)
        else:
            all_states[g] = rows
    n = sum(min(state[0] for state in rows) for rows in all_states.values())
    support = dict(guaranteed_runs=n,groups=len(all_states),passes=n>=120 and len(all_states)>=12)
    result = dict(support=support,omitted_groups=omitted,
                  state_counts={g:len(rows) for g,rows in all_states.items()})
    if not support['passes']:
        return result
    lines = {g:[(Fraction(2*a,n),-Fraction(b,n),(n,a,b)) for n,a,b in p] for g,p in all_states.items()}
    lower,t,picked,knots = prior.bound.optimum(lines,audit,budget)
    rows = []
    for g,(state,c) in picked.items():
        mask = all_states[g][state]
        assert prior.replay(fixed[g],options[g],mask)==state
        rows.append(dict(group=g,glyphs=1,gain_bits=float(c),state=state,mask=hex(mask),contribution=str(c)))
    upper,x,y = prior.difference([r['state'] for r in rows])
    assert lower<=upper
    boot = base.reference_bootstrap if audit else base.bootstrap
    uncertainty = boot(rows,1708000+index)
    stats = uncertainty['summary']
    stats['negative_groups'] = sum(r['gain_bits']<-1e-10 for r in rows)
    margin = Fraction(2,5) if sign=='i' else Fraction(3,100)
    return result | dict(lower=str(lower),upper=str(upper),exact=lower==upper,dual=str(t),
        replay_moments=[str(x),str(y)],knots=knots,certificates=rows,
        resampling=uncertainty,passes=lower>margin and stats['low']>1e-10)


def scaffold(entries, lines, audit, budget):
    out = {s: defaultdict(Counter) for s in SIGNS}
    skipped = 0
    for r in lines:
        budget()
        l,g,p = (r[k] for k in ('locus','group','page'))
        a,b = [entries[v][l]['tokens'] for v in adapter.VIEWS]
        for i,j,h1,h2,_,_ in r['matched']:
            if h1!=h2:
                continue
            w = a[i]
            assert w==b[j]
            last = i==len(a)-1
            if last!=(j==len(b)-1):
                skipped += 1
                continue
            for s,start,n in duration.word_runs(w,audit):
                stop = start+n
                if start and stop<len(w):
                    key = sha256(encode([w[:start],w[stop:],last])).hexdigest()
                    out[s][g,p,key][n] += 1
    results = {}
    for sign, counts in out.items():
        repeated, conflict = set(),set()
        n,paid,ledger = 0,0,[]
        for (g,p,key),hist in sorted(counts.items()):
            size = hist.total()
            if size<2:
                continue
            repeated.add(g)
            n += size
            gap = min(size-hist[k] for k in hist) if audit else size-max(hist.values())
            paid += gap
            if gap:
                conflict.add(g)
            ledger.append(dict(group=g,page=p,scaffold=key,paid=gap,counts=dict(sorted(hist.items()))))
        support = n>=100 and len(repeated)>=8
        floor = Fraction(paid,n) if n else None
        margin = Fraction(3,20) if sign=='i' else Fraction(1,50)
        passes = support and paid>=20 and len(conflict)>=8 and floor>=margin
        results[sign] = dict(repeated=n,paid=paid,repeated_groups=len(repeated),conflicting_groups=len(conflict),
                             support=support,passes=passes,floor=None if floor is None else str(floor),cells=ledger)
    return results,skipped


def evaluate(read,grant,split,audit,budget,checkpoint,owned):
    records,receipts,shared = transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
    entries,lines,capacity = alignment(records,audit,budget)
    if entries is None:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',role=TAG,capacity=capacity,receipts=receipts)
    fixed,options,span_receipts,projection = prior.project(entries,dict(receipts=lines),audit,budget)
    floors,skipped = scaffold(entries,lines,audit,budget)
    results = {}
    for i,s in enumerate(SIGNS):
        d = moment(fixed[s],options[s],s,i,audit,budget)
        f = floors[s]
        label = ('UNASSESSABLE_SUPPORT' if not(d['support']['passes'] and f['support']) else
                 'JOINT_REUSED_SIGNATURE' if d['passes'] and f['passes'] else 'JOINT_REUSED_NONPASS')
        results[s] = dict(decision=label,duration=d,scaffold=f)
        checkpoint(dict(sign=s,duration=d['support'],scaffold_events=f['repeated'],role=TAG))
    return dict(outcome=results['i']['decision'],role=TAG,capacity=capacity,projection=projection,
                spans=span_receipts,exact_anchor_role_disagreements=skipped,
                identical_tail_loci=shared,receipts=receipts,signs=results)


def run_once(protected,grant,split,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
                ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def read(v):
                path,digest = protected[v]
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=TAG)))
                journal.flush()
                consumed.append(path)
                return scope.transport.read_once(path,digest)
            result = evaluate(read,grant,split,audit,budget,checkpoint,owned)
            assert set(consumed)=={p for p,_ in protected.values()}
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,
            error_type=type(error).__name__,error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    prior.qualify()
    split,_ = setup.layout_metadata()
    groups = [f'f{200+i}' for i in range(17)]
    pages = [g+side for g in groups for side in ('r','v')]
    grant = dict(groups=groups,pages=pages)
    for g in groups:
        split[g] = dict(split='validation',pages=[g+'r',g+'v'])
    protected = {}
    for v in adapter.VIEWS:
        path = out+'/'+v+'.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r in transport.transport.fake_query(v,groups):
                i,j = r['source_index'],r['index']
                if j%2:
                    w = 'dain' if (i+j)%4==0 else 'daiin'
                else:
                    w = 'del' if (i+j)%3==0 else 'deel'
                if v=='IT_EVA' and i%29==0 and j==2:
                    w = 'dor'
                r['base'] = list(w)
                f.write((json.dumps(r,separators=(',',':'))+'\n').encode())
        protected[v] = path,base.sha(path)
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
    assert r['outcome']=='JOINT_REUSED_SIGNATURE' and r['projection']['discordant_gaps']>0
    assert r['capacity']['common_lines']==307
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['role-first outside refusal','actual metadata loader','exact coherent frontier and replay',
                '307/702 invented envelopes with a positive i signature','independent complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg['role']==auth['role']==TAG
    assert auth['question_item_id']==grant['question_item_id']
    assert auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha(CODE)
    assert auth['preselected_train_sha256']==base.sha(NEXT)
    assert not (set(reg['bindings']) & set(grant['sources']))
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
