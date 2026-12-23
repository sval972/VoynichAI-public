"""Share latent y-probability ranks across exactly matched continuation rows."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product
from math import comb, fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1922 as laws

previous = laws.previous
base,page,encode = laws.base,laws.page,laws.encode
context,markers = laws.context,laws.markers
SOURCE = laws.SOURCE
OUT = 'results/E2006'
REG = 'data/metadata/E2006_registration.json'
PROTOCOL = 'experiments/E2006_COHERENT_Y_CONTEXT_PROTOCOL.md'
CODE = 'tools/E2006.py'
HARD_SECONDS = 600
K = M = previous.STRENGTH
TARGET = 'y'
VIEWS = ('ZL_EVA','IT_EVA')
MARGIN = .0025


def masses(a,b,audit,m=M):
    den=prod(a+b+k for k in range(m))
    if audit:
        left=list(accumulate((a+k for k in range(m)),prod2,initial=F(1)))
        right=list(accumulate((b+k for k in range(m)),prod2,initial=F(1)))
        weights=[comb(m,s)*left[s]*right[m-s]/den for s in range(m+1)]
    else:
        weights=[prod(b+k for k in range(m))/den]
        for s in range(m):
            weights.append(weights[-1]*F(m-s,s+1)*(a+s)/(b+m-s-1))
    assert sum(weights)==1 and all(w>0 for w in weights)
    return weights


def prod2(a,b):
    return a*b


def exact_log(ratio):
    value=float(ratio)
    if 0.<value<float('inf'):
        return log2(value)
    return log2(ratio.numerator)-log2(ratio.denominator)


def log_integral(widths,terms):
    terms=[exact_log(w)+s for w,s in zip(widths,terms,strict=True)]
    peak=max(terms)
    return peak+log2(fsum(2**(s-peak) for s in terms))


def sweep(factors):
    changes=defaultdict(list)
    active=[r[0] for _,r in factors]
    for row,(cuts,scores) in enumerate(factors):
        for j,cut in enumerate(cuts):
            changes[cut].append((row,scores[j+1]))
    widths,terms=[],[]
    low=F(0)
    total=fsum(active)
    for i,high in enumerate(sorted(changes)):
        widths.append(high-low)
        terms.append(total)
        diff=[]
        for row,new in changes[high]:
            diff.append(new-active[row])
            active[row]=new
        total=fsum(active) if i%256==255 else fsum([total,*diff])
        low=high
    widths.append(1-low)
    terms.append(total)
    return log_integral(widths,terms),len(widths)


def interval_array(factors):
    cuts=sorted({F(0),F(1),*(x for row,_ in factors for x in row)})
    rank={x:i for i,x in enumerate(cuts)}
    totals=np.zeros(len(cuts)-1)
    for boundaries,logs in factors:
        sizes=np.diff([0,*(rank[q] for q in boundaries),len(totals)])
        totals+=np.repeat(logs,sizes)
    widths=[b-a for a,b in zip(cuts,cuts[1:])]
    return log_integral(widths,totals),len(widths)


def coherent(rows,audit,prior_cache,m=M):
    factors=[]
    digest=[]
    for ctx,p,n,y in rows:
        a,b=K*p,K*(1-p)
        key=(a,b,m)
        if key not in prior_cache:
            w=masses(a,b,audit,m)
            prior_cache[key]=(w,tuple(accumulate(w))[:-1])
        before,cuts=prior_cache[key]
        after=masses(a+y,b+n-y,audit,m)
        ratios=[exact_log(v/u) for u,v in zip(before,after,strict=True)]
        factors.append((cuts,ratios))
        # q comes from exact modest off-fold counts, never from product of row masses.
        digest.append((ctx,p.numerator,p.denominator,n,y))
    run=interval_array if audit else sweep
    gain,knots=run(factors)
    return gain,knots,sha256(encode(digest)).hexdigest()


def page_scores(fit,lines,alphabet,target,audit,cache,m=M):
    assert target in alphabet
    f=previous.counts(lines,audit)
    rows=[(ctx,previous.base_probability(fit,ctx+target,len(alphabet),True),n,f.triples[ctx+target])
          for ctx,n in sorted(f.context.items())]
    lines_per_context=Counter(k for s in lines for k in {s[i:i+2] for i in range(len(s)-2)})
    repeated=sum(lines_per_context[c]>=2 and 0<y<n for c,_,n,y in rows)
    scores=laws.page_scores(fit,lines,alphabet,audit)
    gain,knots,digest=coherent(rows,audit,cache,m)
    if len(rows)<=1:
        assert abs(gain)<1e-10
    return dict(n=sum(map(len,lines)),lines=len(lines),contexts=len(rows),events=f.n,
                target_hits=sum(y for _,_,_,y in rows),repeated_mixed_contexts=repeated,
                intervals=knots,row_summary_sha=digest,gain=gain,
                scores=dict(COHERENT=scores['PAGE_ROW']+gain,INDEPENDENT=scores['PAGE_ROW'],
                            LINE=scores['LINE_ROW'],STATIC=scores['STATIC_TWO']))


def compare(groups,a,b,seed,audit,margin):
    def total(rows):
        values=[r['gain'] if (a,b)==('COHERENT','INDEPENDENT') else r['scores'][a]-r['scores'][b] for r in rows]
        return fsum(values)/sum(r['n'] for r in rows)
    d={g:total(rows) for g,rows in groups.items()}
    e=context.partition.effects.effect(d,seed,audit)[0]
    return e|dict(positive=min(e['mean'],e['deletion'][0])>margin and e['range'][0]>0,
                  negative=max(e['mean'],e['deletion'][1])<-margin and e['range'][1]<0,
                  equivalent=max(map(abs,(e['mean'],*e['deletion'],*e['range'])))<margin)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        src=entries[view]
        texts=previous.projection(src)
        assert all(len(s)>=3 and set(s)<=set(previous.ALPHABET) for s in texts.values())
        books=defaultdict(lambda:defaultdict(list))
        for loc,r in sorted(src.items()):
            books[r['group']][r['page']].append(loc)
        if not owned:
            expected={'ZL_EVA':(682,87,43),'IT_EVA':(1575,96,45)}
            assert (len(src),sum(len(b) for b in books.values()),len(books))==expected[view]
        by_fold={g:folds[g] for g in books}
        groups,fits={},{}
        for fold in sorted(set(by_fold.values())):
            train=[l for l,r in src.items() if r['fold']!=fold]
            excluded={src[l]['group'] for l in train}
            fit=previous.counts([texts[l] for l in train],audit)
            cache={}
            for g in sorted(g for g,f in by_fold.items() if f==fold):
                assert g not in excluded
                rows=[]
                for p,ls in sorted(books[g].items()):
                    assert all((src[l]['fold'],src[l]['group'])==(fold,g) for l in ls)
                    row=page_scores(fit,[texts[l] for l in ls],previous.ALPHABET,TARGET,audit,cache)
                    rows.append(row|dict(page=p,fold=fold,locus_sha=sha256(encode(ls)).hexdigest()))
                    budget()
                groups[g]=rows
                checkpoint(dict(view=view,stage='HELD_PAGES',group=g,fold=fold,pages=len(rows)))
            info=dict(training_groups=len(excluded),training_events=fit.n)
            fits[str(fold)]=info
            checkpoint(dict(view=view,stage='FOLD_DONE',fold=fold,**info))
        usable=[sum(r['repeated_mixed_contexts']>=2 for r in rs) for rs in groups.values()]
        support=dict(pages=sum(len(rs) for rs in groups.values()),groups=len(groups),lines=len(src),
                     informative_pages=sum(usable),informative_groups=sum(n>0 for n in usable))
        support['passes']=support['informative_pages']>=40 and support['informative_groups']>=20
        views[view]=dict(ledger=groups,support=support,fits=fits)
    status='UNASSESSABLE'
    if all(d['support']['passes'] for d in views.values()):
        for j,view in enumerate(VIEWS):
            d=views[view]
            seed=2006000+100*j
            d['primary']=compare(d['ledger'],'COHERENT','INDEPENDENT',seed,audit,MARGIN)
            d['diagnostics']={a+'-'+b:compare(d['ledger'],a,b,seed+k,audit,.01)
                              for k,(a,b) in enumerate((('INDEPENDENT','LINE'),('INDEPENDENT','STATIC')),1)}
        status='OPEN'
        for flag,label in (('positive','COHERENT_ADVANTAGE'),('negative','INDEPENDENT_ADVANTAGE'),
                           ('equivalent','PRACTICAL_EQUIVALENCE')):
            if all(d['primary'][flag] for d in views.values()):
                status=label
    return dict(outcome=status,views=views,source_policy_counts=policy,protected_access=False)


def direct(rows,m):
    prior=[]
    posterior=[]
    for _,p,n,y in rows:
        a,b=K*p,K*(1-p)
        prior.append(masses(a,b,True,m))
        posterior.append(masses(a+y,b+n-y,True,m))
    cuts=[list(accumulate(w)) for w in prior]
    grid=sorted({F(0),F(1),*(q for xs in cuts for q in xs)})
    total=F(0)
    for l,r in zip(grid,grid[1:]):
        u=(l+r)/2
        k=[next(i for i,q in enumerate(xs) if q>u) for xs in cuts]
        total+=(r-l)*prod(posterior[j][s]/prior[j][s] for j,s in enumerate(k))
    return exact_log(total)


def qualify():
    # Contrast equally high probe observations with opposed observations.
    high=[('aa',F(1,3),20,16),('bb',F(1,2),24,21)]
    conflict=[high[0],('bb',F(1,2),24,1)]
    tiny=[('aa',F(1,10**32),200,0),('bb',F(1,10**35),100,1),('xy',F(9,10),75,30)]
    for audit in (False,True):
        assert coherent(high,audit,{})[0]>.2 and coherent(conflict,audit,{})[0]<-.2
        for rows in (high,conflict,high[:1],tiny,[]):
            x,_,_=coherent(rows,audit,{},5)
            assert abs(x-direct(rows,5))<1e-9
        for a,b in [(F(3,5),F(7,5)),(F(1,10**16),F(2000)),(F(100),F(203,5))]:
            assert masses(a,b,audit)==masses(a,b,not audit)
    for audit in (False,True):
        alphabet='ay'
        fit=previous.counts(['aayyaay','ayaayaa','aaaa'],audit)
        texts=[''.join(w) for w in product(alphabet,repeat=3)]
        cache={}
        single=page_scores(fit,['aaa','aay'],alphabet,'y',audit,cache)
        assert single['contexts']==1 and abs(single['gain'])<1e-10
        scores=[page_scores(fit,lines,alphabet,'y',audit,cache,5)['scores'] for lines in product(texts,repeat=2)]
        for k in scores[0]:
            assert abs(fsum(2**s[k] for s in scores)-1.)<1e-10
    medium=[(str(i),F(i+1,230+i),80+i,(i*i)%31) for i in range(190)]
    a=coherent(medium,False,{})
    b=coherent(medium,True,{})
    assert abs(a[0]-b[0])<1e-9 and a[1:]==b[1:]


def fixture():
    _,templates,_,_=markers.edits.fixture(groups=1)
    c=[x for x in previous.ALPHABET if x!=TARGET]
    all_codes={x:'123456789abcdefghijklmnopq'[i] for i,x in enumerate(previous.ALPHABET)}
    groups=[f'f{i}' for i in range(700,724)]
    split={g:dict(split='train',pages=[g+'r',g+'v']) for g in groups}
    folds={g:i%5 for i,g in enumerate(groups)}
    for proto in (r for r in templates if r['view'].endswith('|strict-v1')):
        for i,g in enumerate(groups):
            for face,p in enumerate(split[g]['pages']):
                for n in range(1,6):
                    pairs=(c[(i+n)%4]+c[4],c[5]+c[(i+n)%4],c[0]+c[1],c[2]+c[3])
                    words=[ctx+t for ctx in pairs for t in (TARGET,c[6])]
                    words+=list(words[face:face+2])*2
                    units=[['A'+all_codes[t] for t in w] for w in words]
                    spans=[[dict(start=k,end=k+1,code=u,rule_line=1) for k,u in enumerate(a)] for a in units]
                    yield proto|dict(locus_id=f'{p}.{n}',folio_group=g,fold=folds[g],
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
        assert len(result['views'])==2 and all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact beta-binomial masses', 'direct rational finite oracle', 'opposed and coherent known cases',
                'one-row and complete normalization', 'tiny intervals and 190-context stress',
                'both complete supported invented phases']))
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
