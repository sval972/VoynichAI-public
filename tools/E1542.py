"""Held-design-out signed pair moments under arbitrary conditional word profiles."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations,product
from math import comb,lcm
from pathlib import Path
import copy,json,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools.E1519_cost import working_set
base,archive,encode=prior.base,prior.archive,prior.encode
LETTERS=tuple(base.ALPHABET)
OUT='results/E1542';PROTOCOL='experiments/E1542_CONDITIONAL_PAIR_MOMENT_PROTOCOL.md';REG='data/metadata/E1542_registration.json'
SOURCES={f'results/E1165/v1/{v}/frame.json.gz':h for v,h in zip(base.VIEWS,('5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'),strict=True)}


def cell(w):return f'{len(w)}:{w[0]}:{w[-1]}'


def feature(w,audit):
    if len(w)<=2:return (F(),)*len(LETTERS)
    if audit:return tuple(F(sum(x==c for x in w[1:-1]),len(w)-2) for c in LETTERS)
    counts=Counter(w[1:-1]);return tuple(F(counts[c],len(w)-2) for c in LETTERS)


def prepare(frame,split,folds,audit):
    base.validate_frame(frame,split,folds,LETTERS);rows=[];features={};support={s:dict(informative_pairs=0,groups=set()) for s in ('DESIGN','SCORE')}
    for raw in sorted(frame,key=lambda r:r['source_index']):
        ws=raw['line'].split(' ')[1:];cells=defaultdict(list)
        for i in range(1,len(ws)-1):
            w=ws[i]
            if w not in features:features[w]=feature(w,audit)
            cells[cell(w)].append(i)
        informative=sum(features[ws[i]]!=features[ws[j]] for positions in cells.values() for i,j in combinations(positions,2))
        stage='DESIGN' if raw['fold']==0 else 'SCORE';s=support[stage];s['informative_pairs']+=informative
        if informative:s['groups'].add(raw['group'])
        r={k:raw[k] for k in ('source_index','locus','page','group','fold')}
        r.update(stage=stage,tail_words=len(ws),original_pairs=comb(len(ws),2),tail_digest=sha256(encode(ws)).hexdigest(),body_cells=dict(cells),informative_pairs=informative,ws=ws)
        rows.append(r)
    for s in support.values():s['groups']=sorted(s['groups']);s['group_count']=len(s['groups'])
    passes=support['DESIGN']['informative_pairs']>=50 and support['DESIGN']['group_count']>=5 and support['SCORE']['informative_pairs']>=100 and support['SCORE']['group_count']>=20
    return dict(rows=rows,features=features,support=support|dict(passes=passes,lines=len(rows),tail_words=sum(r['tail_words'] for r in rows),groups=len({r['group'] for r in rows})))


def fit(d,audit,budget):
    rows=[r for r in d['rows'] if r['stage']=='DESIGN'];pools=defaultdict(list)
    for r in rows:
        for c,positions in r['body_cells'].items():pools[c].extend(d['features'][r['ws'][i]] for i in positions)
    means={c:tuple(sum((v[k] for v in vs),F())/len(vs) for k in range(len(LETTERS))) for c,vs in sorted(pools.items())}
    gs=sorted({r['group'] for r in rows});matrices={g:np.zeros((len(LETTERS),len(LETTERS))) for g in gs};denominators=Counter()
    for r in rows:
        budget();g=r['group'];denominators[g]+=r['original_pairs']
        for c,positions in sorted(r['body_cells'].items()):
            xs=[np.array([float(x-m) for x,m in zip(d['features'][r['ws'][i]],means[c],strict=True)]) for i in positions]
            if audit:
                total=np.sum(xs,axis=0);matrices[g]+=(np.outer(total,total)-sum((np.outer(x,x) for x in xs),np.zeros_like(matrices[g])))/2
            else:
                for x,y in combinations(xs,2):matrices[g]+=(np.outer(x,y)+np.outer(y,x))/2
    M=sum((matrices[g]/denominators[g] for g in gs),np.zeros_like(next(iter(matrices.values()))))/len(gs);M=(M+M.T)/2
    vals,vecs=np.linalg.eigh(M);gap=float(vals[1]-vals[0]);out=dict(means={c:[str(x) for x in v] for c,v in means.items()},design_groups=gs,design_group_original_pairs=dict(denominators),matrix=M.tolist(),eigenvalues=vals.tolist(),eigen_gap=gap,passes=gap>1e-9)
    if out['passes']:
        v=vecs[:,0];pivot=int(np.argmax(np.abs(v)));v=v/abs(v[pivot])*(1 if v[pivot]>=0 else -1);weights=np.rint(1024*v).astype(int).tolist();assert max(map(abs,weights))==1024
        out.update(weights=weights,unrounded_direction=v.tolist(),rayleigh=float(v@M@v/(v@v)))
    return out


def bootstrap(groups,seed,audit):
    names=sorted(groups);vs=[F(groups[g]['moment_exact']) for g in names];D=lcm(*(v.denominator for v in vs));units=[int(v*D) for v in vs];n=len(vs);rng=np.random.Generator(np.random.PCG64(seed))
    indices=[rng.integers(0,n,size=n).tolist() for _ in range(2000)] if audit else rng.integers(0,n,size=(2000,n)).tolist()
    sums=[sum(units[i]*k for i,k in Counter(ix).items()) if audit else sum(units[i] for i in ix) for ix in indices];ordered=sorted(sums);h=sha256()
    for value in sums:h.update((str(value)+'\n').encode())
    def quantile(q):
        x=q*1999;i=x.numerator//x.denominator;j=min(i+1,1999);return (F(ordered[i])+(x-i)*(ordered[j]-ordered[i]))/(D*n)
    mean=F(sum(units),D*n);lo=quantile(F(1,40));hi=quantile(F(39,40))
    return dict(groups=names,indices=indices,unit_denominator=str(D),draw_sum_sha256=h.hexdigest(),summary=dict(mean=float(mean),low=float(lo),high=float(hi),mean_exact=str(mean),low_exact=str(lo),high_exact=str(hi),negative_groups=sum(v<0 for v in vs)))


def score(d,fitted,audit,seed,budget):
    means={c:tuple(map(F,v)) for c,v in fitted['means'].items()};weights=fitted['weights'];values={}
    for w,phi in d['features'].items():
        mu=means.get(cell(w),(F(),)*len(LETTERS) if len(w)<=2 else (F(1,len(LETTERS)),)*len(LETTERS));v=sum((k*(x-m) for k,x,m in zip(weights,phi,mu,strict=True)),F())/2048;assert abs(v)<=1;values[w]=v
    rows=[];groups={}
    for r in d['rows']:
        budget();out={k:v for k,v in r.items() if k!='ws'}
        if r['stage']=='SCORE':
            total=F();pairs=0
            for positions in r['body_cells'].values():
                vs=[values[r['ws'][i]] for i in positions];pairs+=comb(len(vs),2)
                total+=(sum(vs,F())**2-sum((v*v for v in vs),F()))/2 if audit else sum((x*y for x,y in combinations(vs,2)),F())
            out.update(pair_product_sum_exact=str(total),same_cell_pairs=pairs,body_feature_values=[str(values[r['ws'][i]]) for i in range(1,r['tail_words']-1)])
            g=groups.setdefault(r['group'],dict(lines=0,original_pairs=0,same_cell_pairs=0,sum=F()));g['lines']+=1;g['original_pairs']+=r['original_pairs'];g['same_cell_pairs']+=pairs;g['sum']+=total
        rows.append(out)
    for g in groups.values():g['pair_product_sum_exact']=str(g.pop('sum'));g['moment_exact']=str(1000*F(g['pair_product_sum_exact'])/g['original_pairs'])
    return dict(rows=rows,support=d['support'],fit=fitted,groups=groups,bootstrap=bootstrap(groups,seed,audit))


def evaluate(frames,split,folds,audit,budget,checkpoint):
    ready={v:prepare(frames[v],split,folds,audit) for v in base.VIEWS}
    def projected(d):return dict(support=d['support'],rows=[{k:x for k,x in r.items() if k!='ws'} for r in d['rows']])
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',views={v:projected(d) for v,d in ready.items()})
    fits={v:fit(d,audit,budget) for v,d in ready.items()}
    if not all(f['passes'] for f in fits.values()):return dict(outcome='UNASSESSABLE_DIRECTION',views={v:projected(d)|dict(fit=fits[v]) for v,d in ready.items()})
    views={}
    for i,(v,d) in enumerate(ready.items()):views[v]=score(d,fits[v],audit,1542000+i*10000,budget);checkpoint(dict(view=v,stage='SCORED',support=d['support'],summary=views[v]['bootstrap']['summary']))
    negative=all(F(d['bootstrap']['summary']['mean_exact'])<F(-1,2) and F(d['bootstrap']['summary']['high_exact'])<0 for d in views.values())
    return dict(outcome='NEGATIVE_CONDITIONAL_PAIR_MOMENT' if negative else 'UNRESOLVED',views=views)


def compare(a,b,path='root'):
    if isinstance(a,float):assert isinstance(b,(float,int)) and abs(a-b)<=1e-10,(path,a,b);return abs(a-b)
    if isinstance(a,dict):assert a.keys()==b.keys(),path;return max((compare(a[k],b[k],path+'.'+k) for k in a),default=0.)
    if isinstance(a,list):assert len(a)==len(b),path;return max((compare(x,y,path+'.'+str(i)) for i,(x,y) in enumerate(zip(a,b,strict=True))),default=0.)
    assert a==b,(path,a,b);return 0.


def fixture():
    frames={};split={};folds={}
    for vi,(view,n,ng) in enumerate((('ZL_EVA',682,43),('IT_EVA',1575,45))):
        gs=[f'owned{vi}g{k}' for k in range(ng)]
        for k,g in enumerate(gs):split[g]=dict(split='train',pages=[g+'r']);folds[g]=k%5
        rows=[]
        for i in range(n):
            g=gs[i%ng];N=2+i%62;body=['abba' if (i+j)%2 else 'acca' for j in range(N-2)];ws=['o','aa',*body,'aa'];rows.append(dict(source_index=i,locus=f'{g}r.{i}',page=g+'r',group=g,fold=folds[g],K=len(ws),glyphs=sum(map(len,ws)),line=' '.join(ws)))
        frames[view]=rows
    return frames,split,folds


def qualify():
    # Exact mixture-square identity, with a negative without-replacement rival.
    cases=0
    for values in product((F(-1),F(),F(1)),repeat=3):
        for weights in ((F(1,3),)*3,(F(1,2),F(1,4),F(1,4))):
            pair=sum(weights[i]*weights[j]*values[i]*values[j] for i,j in product(range(3),repeat=2));assert pair==sum(w*v for w,v in zip(weights,values))**2>=0;cases+=1
    assert F(-1)*F(1)<0
    assert feature('abba',False)==feature('abba',True) and feature('aa',False)==(F(),)*25
    frames,split,folds=fixture();bad=copy.deepcopy(frames['ZL_EVA']);bad[0]['analysis_role']='val'
    try:prepare(bad,split,folds,False)
    except AssertionError:pass
    else:raise AssertionError('protected role')
    receipts=[];results=[]
    for audit in (False,True):
        start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<90,'OWNED_TIME_CAP';peak=max(peak,working_set());assert peak<256*1024**2,'OWNED_MEMORY_CAP'
        result=evaluate(frames,split,folds,audit,budget,lambda x:None);assert result['outcome']=='NEGATIVE_CONDITIONAL_PAIR_MOMENT'
        for v,d in result['views'].items():
            assert set(d['fit']['design_groups']).isdisjoint(d['groups'])
            assert len(d['rows'])==len(frames[v]) and all(r['stage']=='DESIGN' or len(r['body_feature_values'])==r['tail_words']-2 for r in d['rows'])
        size=len(encode(result));assert size<=16*1024**2;budget();receipts.append(dict(auditor=audit,seconds=time.monotonic()-start,result_bytes=size,peak_working_set_bytes=peak));results.append(json.loads(encode(result)))
    delta=compare(*results)
    # Changing SCORE spelling may change its score, never its learned direction.
    prepared=prepare(frames['ZL_EVA'],split,folds,False);fit0=fit(prepared,False,lambda:None);changed=copy.deepcopy(frames['ZL_EVA'])
    for r in changed:
        if r['fold']!=0:r['line']=r['line'].replace('abba','adda')
    fit1=fit(prepare(changed,split,folds,False),False,lambda:None);assert fit0==fit1
    short=prepare(frames['ZL_EVA'][:1],split,folds,False);assert not short['support']['passes']
    return dict(status='PASS',source_payload_reads=0,exact_mixture_cases=cases,without_replacement_negative=True,fullsize_receipts=receipts,maximum_audit_delta=delta,design_score_isolation=True,protected_role_refused=True,empty_body_support_refused=True,exact_pair_scores_and_bootstrap=True)


def main(audit,owned):
    ph='auditor' if audit else 'producer';start=time.monotonic();peak=0
    if owned:
        base.write(OUT+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1542.py')))
        try:receipt=qualify();base.write(OUT+'/owned_qualification.json',receipt);print(json.dumps(receipt));return
        except BaseException as e:base.write(OUT+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1542.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES));consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            frames={}
            for v in base.VIEWS:
                path=f'results/E1165/v1/{v}/frame.json.gz';budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=SOURCES[path]))+'\n');journal.flush();frames[v]=json.loads(archive.read_once(path,SOURCES[path],cap=4*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<8*1024**2
            result=evaluate(frames,base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
            assert [(d['support']['lines'],d['support']['tail_words'],d['support']['groups']) for d in result['views'].values()]==[(682,5000,43),(1575,12676,45)]
        budget();assert len(encode(result))<=16*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,seconds=time.monotonic()-start,peak_working_set_bytes=peak,sources_consumed=consumed,outputs={p:base.sha(p)},maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv)
