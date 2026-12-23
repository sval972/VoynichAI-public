"""Numeric leave-entire-line-out productive versus lexical page evidence."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import exp,fsum,log,log1p,isfinite
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1520 import base,archive,encode,compare
from tools.E1519_cost import working_set
OUT='results/E1536';REG='data/metadata/E1536_registration.json';PROTOCOL='experiments/E1536_CROSS_LINE_PRODUCTIVE_LEXICAL_PROTOCOL.md';LN2=log(2)
HASHES={'producer':['f4838aebabd043cf5d78c6cb1a416a0ec4fd92ffc0ffb55204e2b96e00a527dd','a53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4','28976836c49ea4792e9c78048042d50eb4c54a01efc3c3d7ac2c758afe5378fc'],'auditor':['be40453f921a91e0b88b296a877140d9694106b23d662913f98a365cd35cd815','35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e','8a402a8348b4ed962901752f359c8f7664d64949f43d2bdf5a6d70a4226412b4']}
SOURCES={ph:dict(zip([f'results/E{n}/{ph}.json.gz' for n in (1533,1504,1491)],hs,strict=True)) for ph,hs in HASHES.items()}
METRICS=('glyph_lexical','glyph_iid','lexical_iid')

def lse(xs,audit=False):
    a,b=xs
    if audit:return max(a,b)+log1p(exp(-abs(a-b)))
    m=max(xs);return m+log(fsum(exp(x-m) for x in xs))

def sigmoidlog(x):return -log1p(exp(-x)) if x>=0 else x-log1p(exp(x))

def legacy(B,C,lp,audit):
    n=len(B[0]);Q=[lse([lp[z]+B[z][j] for z in (0,1)],audit) for j in range(n)];out=[];previous=[0.,0.]
    for j in range(n):
        vals=[lse([lp[z]+fsum(W[z][:j+1]) for z in (0,1)],audit)-fsum(Q[:j+1]) for W in (B,C)]
        inc=[a-b for a,b in zip(vals,previous,strict=True)];out.append([(inc[0]-inc[1])/LN2,inc[0]/LN2,inc[1]/LN2]);previous=vals
    return out

def project(num,geo,old,split,folds,audit,budget,checkpoint):
    rr=geo['rows'];by={r['source_index']:r for r in rr};assert len(by)==len(rr) and len({r['locus'] for r in rr})==len(rr)
    for r in rr:
        g=r['group'];assert split[g]['split']=='train' and r['page'] in split[g]['pages'] and r['fold']==folds[g] and r.get('analysis_role','train')=='train'
    features=geo['features'];assert len({x['word_digest'] for x in features})==len(features);assert all(len(x['word_digest'])==64 for x in features)
    source_rows={r['source_index']:r for r in num['rows']};oldrows={r['source_index']:r for r in old['rows']};assert len(source_rows)==len(num['rows']) and len(oldrows)==len(old['rows']) and by.keys()==source_rows.keys()==oldrows.keys()
    all_counts=Counter(w for r in rr for w in r['states']);fits={};pooled={};classes={};maximum=0.
    for f,fit in num['fits'].items():
        f=int(f);other=old['fits'][str(f)]
        assert all(fit[k]==other[k] for k in ('prior_exact','fitting_groups','count_digest','class_digests'))
        membership=fit['fitting_groups'];assert set(membership)=={'A','B'} and not(set(membership['A'])&set(membership['B']))
        for gs in membership.values():assert len(gs)==len(set(gs)) and all(split[g]['split']=='train' and folds[g]!=f for g in gs)
        p=Fraction(fit['prior_exact']);assert p==Fraction(len(membership['A'])+1,len(membership['A'])+len(membership['B'])+2) and 0<p<1
        certificate=other['lexical'];assert abs(certificate['prior']-float(p))<1e-12 and abs(certificate['gate_mean']-float(p))<1e-12 and all(abs(x-1)<1e-12 for x in certificate['normalizers']) and isfinite(certificate['bias'])
        if audit:
            pooled[f]=all_counts-Counter(w for r in rr if r['fold']==f for w in r['states'])
            classes[f]={z:Counter(w for r in rr if r['group'] in set(gs) for w in r['states']) for z,gs in membership.items()}
        else:
            pooled[f]=Counter(w for r in rr if r['fold']!=f for w in r['states']);classes[f]={z:Counter(w for r in rr if r['group'] in gs for w in r['states']) for z,gs in membership.items()}
        assert len(set(classes[f]['A'])|set(classes[f]['B']))==certificate['vocabulary'];fits[f]=dict(prior_exact=str(p),log_priors=[log(float(p)),log(1-float(p))],lexical=certificate,fit=fit)
    result=[];word_probs={}
    for i,r in sorted(by.items()):
        budget();n=source_rows[i];o=oldrows[i];f=r['fold'];fit=fits[f];lp=fit['log_priors']
        assert all(r[k]==n[k]==o[k] for k in ('source_index','locus','page','group','fold')) and r['tail_digest']==n['tail_digest']==o['word_digest'] and n.get('analysis_role','train')=='train' and o.get('analysis_role','train')=='train'
        ids=r['states'];N=len(ids);assert 2<=N<=63 and n['words']==N and len(r['lengths'])==N and all(type(w)is int and 0<=w<len(features) for w in ids) and r['lengths']==[features[w]['length'] for w in ids]
        novel=[pooled[f][w]==0 for w in ids];assert novel==n['novel']==o['novel'];prefix=n['component_prefixes']['profile'];assert len(prefix)==2 and all(len(xs)==N+1 and xs[0]==0 and all(isfinite(x) for x in xs) for xs in prefix)
        B=[[xs[j+1]-xs[j] for j in range(N)] for xs in prefix];C=[[],[]]
        for j,w in enumerate(ids):
            bs=[B[z][j] for z in (0,1)];assert max(bs)<=1e-8
            key=(f,w)
            if key in word_probs:assert max(abs(x-y) for x,y in zip(bs,word_probs[key],strict=True))<=1e-8
            else:word_probs[key]=bs
            q=lse([lp[z]+bs[z] for z in (0,1)],audit);a,b=classes[f]['A'][w],classes[f]['B'][w]
            odds=log(float(Fraction(2*a+1,2*b+1))) if audit else log((a+.5)/(b+.5));x=odds+fit['lexical']['bias']
            if novel[j]:assert a==b==0 and odds==0
            for z in (0,1):C[z].append(q+sigmoidlog(x if z==0 else -x)-lp[z])
            assert abs(lse([lp[z]+C[z][-1] for z in (0,1)],audit)-q)<=1e-10
        recreated=legacy(B,C,lp,audit);assert len(o['scores'])==N
        error=max(abs(x-y) for a,b in zip(recreated,o['scores'],strict=True) for x,y in zip(a,b,strict=True));maximum=max(maximum,error);assert error<=1e-8,(i,error)
        row={k:r[k] for k in ('source_index','locus','page','group','fold','tail_digest')};row.update(words=N,first_word_id=ids[0],novel_first=novel[0],novel_words=sum(novel),component_first=dict(glyph=[xs[0] for xs in B],lexical=[xs[0] for xs in C]),component_full=dict(glyph=[fsum(xs) for xs in B],lexical=[fsum(xs) for xs in C]),prior_exact=fit['prior_exact']);result.append(row);checkpoint(dict(stage='NUMERIC_ROW_PROJECTED',row=row))
    pages=defaultdict(list)
    for r in result:pages[r['page']].append(r)
    supported=[r for rs in pages.values() if len(rs)>1 for r in rs];nov=[r for r in supported if r['novel_first']];support=dict(lines=len(result),tailwords=sum(r['words'] for r in result),novel_words=sum(r['novel_words'] for r in result),groups=len({r['group'] for r in result}),pages=len(pages),conditioned_targets=len(supported),conditioned_groups=len({r['group'] for r in supported}),novel_conditioned_targets=len(nov),novel_conditioned_groups=len({r['group'] for r in nov}),singleton_targets=sum(len(rs)==1 for rs in pages.values()),passes=len(supported)>=100 and len({r['group'] for r in supported})>=15 and len(nov)>=40 and len({r['group'] for r in nov})>=10)
    return dict(rows=result,support=support,fits={str(f):v for f,v in fits.items()},maximum_original_ratio_error=maximum)

def forecasts(rows,audit):
    pages=defaultdict(list)
    for r in rows:pages[r['page']].append(r)
    output=[]
    for page,rs in sorted(pages.items()):
        assert len({(r['group'],r['fold'],r['prior_exact']) for r in rs})==1;p=float(Fraction(rs[0]['prior_exact']));lp=[log(p),log(1-p)]
        totals={law:[fsum(r['component_full'][law][z] for r in rs) for z in (0,1)] for law in ('glyph','lexical')}
        for i,r in enumerate(rs):
            scores={}
            for law in ('glyph','lexical'):
                rest=[fsum(s['component_full'][law][z] for j,s in enumerate(rs) if i!=j) for z in (0,1)] if audit else [totals[law][z]-r['component_full'][law][z] for z in (0,1)]
                if len(rs)==1:rest=[0.,0.]
                weights=[lp[z]+rest[z] for z in (0,1)];den=lse(weights,audit);scores[law]=lse([weights[z]+r['component_first'][law][z] for z in (0,1)],audit)-den
            scores['iid']=lse([lp[z]+r['component_first']['glyph'][z] for z in (0,1)],audit)
            gains=[(scores[a]-scores[b])/LN2 for a,b in (('glyph','lexical'),('glyph','iid'),('lexical','iid'))]
            if len(rs)==1:assert max(map(abs,gains))<1e-9;gains=[0.,0.,0.]
            output.append(r|dict(other_lines=len(rs)-1,forecast_log_density=scores,gain_bits=gains))
    return sorted(output,key=lambda r:r['source_index'])

def analyze(d,audit,seed):
    rows=forecasts(d['rows'],audit);boot={};groups={}
    for stratum in ('all','novel'):
        cells=defaultdict(list)
        for r in rows:
            if stratum=='all' or r['novel_first']:cells[r['group']].append(r)
        groups[stratum]={g:dict(targets=len(rs),gain_bits=[fsum(r['gain_bits'][j] for r in rs) for j in range(3)]) for g,rs in sorted(cells.items())};boot[stratum]={}
        for j,k in enumerate(METRICS):
            inputs=[dict(group=g,glyphs=x['targets'],gain_bits=x['gain_bits'][j]) for g,x in groups[stratum].items()];b=(base.reference_bootstrap if audit else base.bootstrap)(inputs,seed+(stratum=='novel'));b['summary']['negative_groups']=sum(x['gain_bits']/x['glyphs'] < -1e-10 for x in inputs);boot[stratum][k]=b
    return d|dict(rows=rows,group_contributions=groups,bootstrap=boot,novel_unscored_groups=sorted({r['group'] for r in rows}-{r['group'] for r in rows if r['novel_first']}))

def decision(views):
    def win(k,sign=1):return all(sign*d['bootstrap'][s][k]['summary']['mean']>.01 and sign*d['bootstrap'][s][k]['summary']['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    if win('glyph_lexical') and win('glyph_iid'):return 'PRODUCTIVE_BETWEEN_LINE_FORECAST_GAIN'
    if win('glyph_lexical',-1) and win('lexical_iid'):return 'LEXICAL_BETWEEN_LINE_FORECAST_GAIN'
    return 'UNRESOLVED'

def evaluate(containers,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];views={}
    for v in base.VIEWS:views[v]=project(*(c['views'][v] for c in containers),split,folds,audit,budget,lambda r:checkpoint(r|dict(view=v)))
    assert [(v['support']['lines'],v['support']['tailwords'],v['support']['groups']) for v in views.values()]==[(682,5000,43),(1575,12676,45)] and sum(v['support']['novel_words'] for v in views.values())==3857
    if not all(v['support']['passes'] for v in views.values()):return dict(outcome='UNASSESSABLE_CROSS_LINE_TARGET_SUPPORT',views=views)
    views={v:analyze(d,audit,1536000+10000*i) for i,(v,d) in enumerate(views.items())};return dict(outcome=decision(views),views=views)

def selfcheck():
    F=Fraction;pi=[F(1,2)]*2;B=[[F(x,10) for x in (4,3,2,1)],[F(x,10) for x in (1,2,3,4)]];Q=[sum(pi[z]*B[z][w] for z in (0,1)) for w in range(4)];gate=[F(3,4),F(1,4),F(1,2),F(1,2)];C=[[Q[w]*(gate[w] if z==0 else 1-gate[w])/pi[z] for w in range(4)] for z in (0,1)];assert all(sum(x)==1 for x in B+C) and all(sum(pi[z]*C[z][w] for z in (0,1))==Q[w] for w in range(4))
    cases=0;expected={}
    for true,W in [('glyph',B),('lexical',C)]:
        gains=[0.,0.];mass=F()
        for a,b,w in product(range(4),repeat=3):
            joint=sum(pi[z]*W[z][a]*W[z][b]*W[z][w] for z in (0,1));mass+=joint;prob={}
            for law,L in [('glyph',B),('lexical',C)]:
                den=sum(pi[z]*L[z][a]*L[z][b] for z in (0,1));ps=[sum(pi[z]*L[z][a]*L[z][b]*L[z][x] for z in (0,1))/den for x in range(4)];assert sum(ps)==1;prob[law]=ps[w]
            gains[0]+=float(joint)*log(float(prob[true]/prob['lexical' if true=='glyph' else 'glyph']))/LN2;gains[1]+=float(joint)*log(float(prob[true]/Q[w]))/LN2;cases+=1
        assert mass==1 and min(gains)>0;expected[true]=gains
    rows=[]
    for i,states in enumerate(([0,2],[1,3],[2,0])):
        rows.append(dict(source_index=i,locus='owned'+str(i),group='g',page='p',fold=0,prior_exact='1/2',words=2,novel_first=states[0]>=2,component_first={k:[log(float(L[z][states[0]])) for z in (0,1)] for k,L in [('glyph',B),('lexical',C)]},component_full={k:[sum(log(float(L[z][w])) for w in states) for z in (0,1)] for k,L in [('glyph',B),('lexical',C)]}))
    a,b=forecasts(rows,False),forecasts(rows,True);compare(a,b);compare(a,json.loads(encode(a)));compare(a,forecasts(rows[::-1],True));changed=copy.deepcopy(rows);changed[0]['component_full']={k:[x-7 for x in xs] for k,xs in changed[0]['component_full'].items()};compare(a[0]['gain_bits'],forecasts(changed,True)[0]['gain_bits']);single=forecasts(rows[:1],True);assert single[0]['gain_bits']==[0.,0.,0.]
    swapped=copy.deepcopy(rows)
    for r in swapped:
        for k in ('component_first','component_full'):
            for law in r[k]:r[k][law].reverse()
    compare([x['gain_bits'] for x in a],[x['gain_bits'] for x in forecasts(swapped,True)])
    return dict(finite_normalized_conditionals=cases,common_Q_and_prior=True,novel_lexical_gate_constant=True,productive_lexical_positive_controls=expected,independent_leave_line_out=True,entire_target_line_excluded=True,line_order_and_class_relabel_invariant=True,singletons_zero=True,JSON_roundtrip=True,source_reads=0)

def main(audit,qualify):
    if qualify:
        checks=selfcheck();base.write(OUT+'/owned_math_qualification.json',checks);print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1536.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            containers=[]
            for path,h in SOURCES[ph].items():
                budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();containers.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(containers,audit,budget,checkpoint)
        budget();result=json.loads(encode(result));maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<32*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise

if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv)
