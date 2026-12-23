"""Test held six-sign recurrence under exact page transition conservation."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import lcm
from pathlib import Path
from random import Random
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1921 as exchange, E1922 as laws

base,page,encode = laws.base,laws.page,laws.encode
context,markers,previous = laws.context,laws.markers,laws.previous
SOURCE = laws.SOURCE
OUT = 'results/E2008'
REG = 'data/metadata/E2008_registration.json'
PROTOCOL = 'experiments/E2008_ANCHORED_TAIL_ORIENTATION_PROTOCOL.md'
CODE = 'tools/E2008.py'
HARD_SECONDS = 300
VIEWS = ('ZL_EVA','IT_EVA')
REPEATS = 1999
MARGIN = .5


def event_counts(lines,audit):
    if audit:
        return Counter((len(s)-j-1,*s[j-2:j+1]) for s in lines for j in range(2,len(s)))
    result=Counter()
    for s in lines:
        for r,a,b,c in zip(range(len(s)-3,-1,-1),s,s[1:],s[2:]):
            result[r,a,b,c]+=1
    return result


def count_windows(lines,audit):
    if audit:
        return [s[i:i+6] for s in lines for i in range(len(s)-5)]
    return Counter(''.join(x) for s in lines for x in zip(s,s[1:],s[2:],s[3:],s[4:],s[5:]))


def candidates(a,b,audit):
    return [r for r in exchange.offsets(a,b,audit) if min(len(a),len(b))-r>=4]


def pair_record(a,b,ref,audit):
    cuts=candidates(a,b,audit)
    if not cuts:
        return dict(candidates=0)
    # Same distance from the end, with the most balanced available break.
    r=max(cuts,key=lambda r:(min(r,len(a)-r,len(b)-r),r))
    x,y=exchange.switch(a,b,[r],audit)
    assert candidates(x,y,audit)==cuts
    assert exchange.switch(x,y,[r],audit)==(a,b)
    assert (len(x),len(y),x[:2],y[:2])==(len(a),len(b),a[:2],b[:2])
    original=event_counts((a,b),audit)
    assert original==event_counts((x,y),audit)
    def crossing(s):
        i=len(s)-r
        return s[i-3:i+3]
    old=(crossing(a),crossing(b))
    new=(crossing(x),crossing(y))
    if audit:
        o,s=(sum(token==anchor for token in pair for anchor in ref) for pair in (old,new))
    else:
        o,s=(sum(ref[z] for z in pair) for pair in (old,new))
    return dict(candidates=len(cuts),tail=r,variable=sorted(old)!=sorted(new),
                observed=o,switched=s,old_sha=sha256(encode(old)).hexdigest(),
                switched_sha=sha256(encode(new)).hexdigest(),
                invariant_sha=sha256(encode(sorted(original.items()))).hexdigest())


def page_record(members,texts,audit,budget):
    numeric=[]
    rejected=[]
    for l in members:
        n=l.rsplit('.',1)[1]
        if re.fullmatch(r'[0-9]+',n):
            numeric.append((int(n),l))
        else:
            rejected.append(l)
    assert len(set(x[0] for x in numeric))==len(numeric)
    order=[l for _,l in sorted(numeric)]
    full=len(order)//3*3
    anchor=order[:full:3]+order[full:]
    targets=list(zip(order[1:full:3],order[2:full:3],strict=True))
    ref=count_windows([texts[l] for l in anchor],audit)
    n=len(ref) if audit else ref.total()
    assert n==sum(max(0,len(texts[l])-5) for l in anchor)
    pairs=[]
    for a,b in targets:
        z=pair_record(texts[a],texts[b],ref,audit)
        pairs.append(z|dict(loci=[a,b],lengths=[len(texts[a]),len(texts[b])]))
        budget()
    return dict(lines=len(members),numeric=len(order),excluded=sorted(rejected),
                anchor_loci=anchor,anchor_windows=n,pairs=pairs,
                anchor_digest=sha256(encode(sorted(Counter(ref).items()))).hexdigest())


def compress(groups):
    out={}
    for g,pages in groups.items():
        valid=[(p['anchor_windows'],t) for p in pages for t in p['pairs'] if t['candidates']]
        changes=[x['observed']-x['switched'] for _,x in valid]
        out[g]=dict(pairs=len(valid),variable=sum(t['variable'] for _,t in valid),
                    sensitive=sum(v!=0 for v in changes),opportunities=2*sum(n for n,_ in valid),
                    observed=sum(t['observed'] for _,t in valid),
                    switched=sum(t['switched'] for _,t in valid),changes=changes)
    return out


def exact_draws(terms,seed,audit,repeats=REPEATS):
    rng=Random(seed)
    n=len(terms)
    original=sum(terms)
    draws=[]
    for _ in range(repeats):
        mask=rng.getrandbits(n)
        if audit:
            draw=2*sum(t for i,t in enumerate(terms) if (mask//(2**i))%2)-original
        else:
            draw=sum(t if mask>>i&1 else -t for i,t in enumerate(terms))
        draws.append(draw)
    return draws


def scores(summary,seed,audit):
    valid={g:t for g,t in sorted(summary.items()) if t['opportunities']}
    n=len(valid)
    opp={g:t['opportunities'] for g,t in valid.items()}
    period=lcm(*opp.values())
    group={g:F(500*(t['observed']-t['switched']),opp[g]) for g,t in valid.items()}
    effect=context.partition.effects.effect({g:float(v) for g,v in group.items()},seed+1,audit)[0]
    terms=[(period//opp[g])*value for g,t in valid.items() for value in t['changes'] if value]
    actual=sum(terms)
    draws=exact_draws(terms,seed,audit)
    signed=sorted(draws)
    p_lo=1+sum(t<=actual for t in signed)
    p_hi=1+sum(t>=actual for t in signed)
    rate=F(500,n*period)
    assert rate*actual==sum(group.values())/n
    return dict(effect=effect,original_mean=float(sum(F(1000*t['observed'],opp[g])
        for g,t in valid.items())/n),expected_mean=float(sum(F(500*(t['observed']+t['switched']),opp[g])
        for g,t in valid.items())/n),conditional_range=[float(rate*signed[i]) for i in (49,1949)],
        positive_rank=p_hi,negative_rank=p_lo,rank_denominator=REPEATS+1,
        null_draw_sha=sha256(encode(draws)).hexdigest(),
        positive=p_hi<=50 and min(effect['mean'],effect['deletion'][0])>MARGIN and effect['range'][0]>0,
        negative=p_lo<=50 and max(effect['mean'],effect['deletion'][1])<-MARGIN and effect['range'][1]<0,
        equivalent=min(p_hi,p_lo)>50 and max(map(abs,(effect['mean'],*effect['deletion'],*effect['range'])))<MARGIN)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        src=entries[view]
        texts=previous.projection(src)
        assert all(len(s)>=3 and set(s)<=set(previous.ALPHABET) for s in texts.values())
        books=defaultdict(lambda:defaultdict(list))
        for locus,r in src.items():
            books[r['group']][r['page']].append(locus)
        got={}
        for g,parts in sorted(books.items()):
            got[g]=[page_record(lines,texts,audit,budget)|dict(page=p,fold=folds[g])
                    for p,lines in sorted(parts.items())]
            checkpoint(dict(view=view,group=g,stage='ANCHOR_AND_SWITCH',pages=len(parts)))
            budget()
        summary=compress(got)
        metrics=('opportunities','variable','sensitive')
        support={m:sum(z[m] for z in summary.values()) for m in metrics}
        support.update({m+'_groups':sum(z[m]>0 for z in summary.values()) for m in metrics})
        support.update(pages=sum(len(pages) for pages in got.values()),groups=len(got),lines=len(src))
        support['passes']=(support['opportunities']>=10000 and support['opportunities_groups']>=20
            and support['variable']>=60 and support['variable_groups']>=20
            and support['sensitive']>=25 and support['sensitive_groups']>=12)
        if not owned:
            assert (support['lines'],support['pages'],support['groups'])=={
                'ZL_EVA':(682,87,43),'IT_EVA':(1575,96,45)}[view]
        views[view]=dict(ledger=got,summary=summary,support=support)
    status='UNASSESSABLE'
    if all(v['support']['passes'] for v in views.values()):
        for j,view in enumerate(VIEWS):
            v=views[view]
            v['primary']=scores(v['summary'],2008000+100*j,audit)
        status='OPEN'
        for flag,label in (('positive','ORIGINAL_ENRICHED'),('negative','ORIGINAL_DEPLETED'),
                           ('equivalent','PRACTICAL_EQUIVALENCE')):
            if all(v['primary'][flag] for v in views.values()):
                status=label
    return dict(outcome=status,views=views,source_policy_counts=policy,protected_access=False)


def toy(alphabet):
    a=''.join(alphabet[:10])
    b=''.join([*alphabet[10:13],*alphabet[3:5],*alphabet[13:18]])
    return a,b,a[2:8]+alphabet[18]+b[2:8]+alphabet[19]+a[2:8]


def qualify():
    a,b,anchor=toy('abcdefghijklmnopqrst')
    c,d=exchange.switch(a,b,[5],False)
    assert a[:5]+b[5:]==c and b[:5]+a[5:]==d
    for audit in (False,True):
        ref=count_windows([anchor],audit)
        good=pair_record(a,b,ref,audit)
        bad=pair_record(c,d,ref,audit)
        assert good['tail']==5 and good['observed']==3 and good['switched']==0
        assert bad['observed']==0 and bad['switched']==3
        assert good['old_sha']==bad['switched_sha'] and good['invariant_sha']==bad['invariant_sha']
        assert not pair_record(a,a,ref,audit)['variable']
        assert not pair_record('x'*8,'z'*8,ref,audit)['candidates']
        assert event_counts([a,b],audit)==event_counts([c,d],audit)
        a2='m'+a
        assert event_counts([a2,b],audit)==event_counts(exchange.switch(a2,b,[5],audit),audit)
    k=[2,5,-9]
    exact=[sum(w*s for w,s in zip(k,p,strict=True)) for p in product((-1,1),repeat=len(k))]
    assert sum(exact)==0 and min(exact)==-sum(map(abs,k))
    x,y=(exact_draws(k,315,audit,100) for audit in (False,True))
    assert x==y and all(t in exact for t in x)
    assert len(set(x))==len(set(exact))


def fixture():
    _,templates,_,_=markers.edits.fixture(groups=1)
    alphabet=previous.ALPHABET
    all_codes={x:'123456789abcdefghijklmnopq'[i] for i,x in enumerate(alphabet)}
    groups=[f'f{i}' for i in range(700,722)]
    split={g:dict(split='train',pages=[g+'r',g+'v']) for g in groups}
    folds={g:i%5 for i,g in enumerate(groups)}
    for proto in (p for p in templates if p['view'].endswith('|strict-v1')):
        for i,g in enumerate(groups):
            ordered=alphabet[i%4:]+alphabet[:i%4]
            a,b,anchor=toy(ordered)
            for p in split[g]['pages']:
                for j,t in enumerate([anchor,a,b]*4,1):
                    words=[t[:3],t[3:6],t[6:]]
                    units=[['A'+all_codes[ch] for ch in w] for w in words]
                    spans=[[dict(start=k,end=k+1,code=u,rule_line=1) for k,u in enumerate(w)] for w in units]
                    yield proto|dict(locus_id=f'{p}.{j}',folio_group=g,fold=folds[g],
                                     tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
        assert result['outcome']=='ORIGINAL_ENRICHED' and not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['end-offset transition conservation and exact involution',
                'direct motif and reversed fixtures', 'exact independent small switch orbit',
                'supported complete independent pipelines']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
