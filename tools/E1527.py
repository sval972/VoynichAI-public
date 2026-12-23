"""Matched line marginal, different cross-line profile scales; owned input only."""
from collections import Counter,defaultdict
from fractions import Fraction as Fr
from hashlib import sha256
from itertools import product
from math import exp,fsum,log,log1p,isfinite
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1520 import base,archive,encode,compare
from tools.E1519_cost import working_set
OUT='results/E1527';REG='data/metadata/E1527_registration.json';PROTOCOL='experiments/E1527_CROSS_LINE_PROFILE_SCALE_PROTOCOL.md'
SOURCE='results/E1505/producer.json.gz';SOURCE_SHA='6c90e4254171e4a5e674878bf21326eecfec304ca65958431e924328c3a4294d';LN2=log(2);SCALES=('line','page','group');CONTRASTS=('page_line','group_page','group_line')


def lse(xs,audit=False):
    a,b=xs
    if audit:return max(a,b)+log1p(exp(-abs(a-b)))
    m=max(xs);return m+log(fsum(exp(x-m) for x in xs))


def density(rows,lp,scale,audit):
    cells=defaultdict(list)
    for r in rows:cells[r['source_index'] if scale=='line' else r[scale]].append(r)
    if not audit:return fsum(lse([lp[z]+fsum(r['component_log_density'][z] for r in rs) for z in (0,1)]) for rs in cells.values())
    total=[]
    for rs in cells.values():
        posterior=list(lp)
        for r in rs:
            weights=[p+x for p,x in zip(posterior,r['component_log_density'],strict=True)];increment=lse(weights,True);total.append(increment);posterior=[x-increment for x in weights]
    return fsum(total)


def project(d,split,folds,audit,budget,checkpoint):
    flags=[r['flags'] for r in d['features']];rows=[];maxerror=0.;seen=set();loci=set();groupfold={}
    for row in d['rows']:
        budget();g=row['group'];f=row['fold'];assert split[g]['split']=='train' and row['page'] in split[g]['pages'] and f==folds[g] and row.get('analysis_role','train')=='train'
        assert g not in groupfold or groupfold[g]==f;groupfold[g]=f
        assert row['source_index'] not in seen and row['locus'] not in loci;seen.add(row['source_index']);loci.add(row['locus'])
        fit=d['fits'][str(f)];p=Fr(fit['prior_exact']);members=[h for xs in fit['fitting_groups'].values() for h in xs];assert 0<p<1 and g not in members and all(split[h]['split']=='train' and folds[h]!=f for h in members);lp=[log(float(p)),log(1-float(p))];states=row['states'];n=len(states);assert 2<=n<=63 and len(row['lengths'])==n
        assert all(d['features'][s]['length']==length for s,length in zip(states,row['lengths'],strict=True));cs=[];counts=Counter((flags[a]>>1,flags[b]&1) for a,b in zip(states,states[1:]));assert sum(counts.values())==n-1
        for z,label in enumerate(('A','B')):
            F=fit['F'][label];assert len(F)==2 and all(len(x)==2 and all(isfinite(v) and v>0 for v in x) for x in F)
            edge=fsum(m*log(F[y][q]) for (y,q),m in counts.items()) if audit else fsum(log(F[flags[a]>>1][flags[b]&1]) for a,b in zip(states,states[1:]))
            cs.append(row['log_word_class_weights'][z]-lp[z]+edge)
        current=lse([p+x for p,x in zip(lp,cs,strict=True)],audit);original=row['scores']['full'][1]*LN2;error=abs(current-original);assert error<=1e-9,(row['source_index'],error);maxerror=max(error,maxerror)
        r={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')};r.update(words=n,component_log_density=cs,original_line_log_density=original,prior_exact=str(p));rows.append(r);checkpoint(dict(stage='LINE_RECONSTRUCTED',row=r))
    pages=defaultdict(list)
    for r in rows:pages[r['page']].append(r)
    informative=[p for p,rs in pages.items() if len(rs)>=2 and sum(abs(r['component_log_density'][0]-r['component_log_density'][1])>1e-9 for r in rs)>=2];groups=sorted({r['group'] for p in informative for r in pages[p]})
    support=dict(lines=len(rows),tail_words=sum(r['words'] for r in rows),groups=len(groupfold),pages=len(pages),informative_pages=informative,informative_groups=groups,passes=len(informative)>=20 and len(groups)>=15)
    return dict(rows=rows,support=support,maximum_original_line_error=maxerror,fits=d['fits'])


def analyze(projected,audit,seed,budget,checkpoint):
    groups=defaultdict(list)
    for r in projected['rows']:groups[r['group']].append(r)
    output={};bs={k:[] for k in CONTRASTS}
    for g,rs in sorted(groups.items()):
        budget();assert len({r['prior_exact'] for r in rs})==1;p=float(Fr(rs[0]['prior_exact']));lp=[log(p),log(1-p)];scores={k:density(rs,lp,k,audit) for k in SCALES};words=sum(r['words'] for r in rs);gains={k:(scores[a]-scores[b])/LN2 for k,(a,b) in zip(CONTRASTS,(('page','line'),('group','page'),('group','line')),strict=True)};assert abs(gains['group_line']-gains['page_line']-gains['group_page'])<1e-8
        for k in bs:bs[k].append(dict(group=g,glyphs=words,gain_bits=gains[k]))
        output[g]=dict(words=words,lines=len(rs),pages=len({r['page'] for r in rs}),log_densities=scores,gain_bits=gains);checkpoint(dict(stage='GROUP_SCORED',group=g,values=output[g]))
    sampler=base.reference_bootstrap if audit else base.bootstrap;boot={}
    for k,gs in bs.items():
        boot[k]=sampler(gs,seed);boot[k]['summary']['negative_groups']=sum(x['gain_bits']/x['glyphs'] < -1e-10 for x in gs)
    return projected|dict(groups=output,bootstrap=boot)


def decision(views):
    ss=[r['bootstrap']['page_line']['summary'] for r in views.values()]
    if all(s['mean']>.01 and s['low']>0 for s in ss):return 'PAGE_SHARED_DIRECTED_PROFILE_PREFERRED'
    if all(s['mean']<-.01 and s['high']<0 for s in ss):return 'LINE_RESET_DIRECTED_PROFILE_PREFERRED'
    if all(s['low']>=-.01 and s['high']<=.01 for s in ss):return 'SMALL_PAGE_LINE_PROFILE_GAP'
    return 'UNRESOLVED'


def selfcheck():
    # Two exact four-state word laws, with endpoint-balanced positive facing F.
    laws=[[Fr(x,10) for x in (4,1,2,3)],[Fr(x,10) for x in (1,4,3,2)]];p=Fr(2,5);ps=[p,1-p];Fs=[]
    for bs in laws:
        y=sum(bs[i] for i in range(4) if i>>1);q=sum(bs[i] for i in range(4) if i&1);table=[[1+Fr(1,2)*(i-y)*(j-q) for j in range(2)] for i in range(2)];assert all(sum(bs[w]*table[i][w&1] for w in range(4))==1 for i in range(2));Fs.append(table)
    def line(words,z):
        x=Fr(1)
        for w in words:x*=laws[z][w]
        for a,b in zip(words,words[1:]):x*=Fs[z][a>>1][b&1]
        return x
    sums={k:Fr() for k in SCALES};marginals={k:defaultdict(Fr) for k in SCALES};maxerror=0.
    for words in product(range(4),repeat=5):
        chunks=[words[:2],words[2:4],words[4:]];likelihoods=[[line(ws,z) for z in (0,1)] for ws in chunks];rows=[dict(source_index=i,page=str(i//2),group='g',component_log_density=[log(float(x)) for x in ls]) for i,ls in enumerate(likelihoods)];lp=list(map(lambda x:log(float(x)),ps))
        for k in SCALES:
            cells=[[0],[1],[2]] if k=='line' else [[0,1],[2]] if k=='page' else [[0,1,2]];exact=Fr(1)
            for cell in cells:
                total=Fr()
                for z in (0,1):
                    v=ps[z]
                    for i in cell:v*=likelihoods[i][z]
                    total+=v
                exact*=total
            sums[k]+=exact;marginals[k][words[:2]]+=exact
            for audit in (False,True):maxerror=max(maxerror,abs(density(rows,lp,k,audit)-log(float(exact))))
            assert abs(density(list(reversed(rows)),lp,k,False)-density(rows,lp,k,True))<1e-12
            swapped=[r|dict(component_log_density=list(reversed(r['component_log_density']))) for r in rows];assert abs(density(swapped,list(reversed(lp)),k,False)-density(rows,lp,k,True))<1e-12
    assert all(v==1 for v in sums.values()) and marginals['line']==marginals['page']==marginals['group'] and maxerror<1e-12
    # Strong invented profile evidence makes identical and opposed lines discriminate.
    lp=[log(.5)]*2
    for same in (True,False):
        rows=[dict(source_index=0,page='p',group='g',component_log_density=[log(.9),log(.1)]),dict(source_index=1,page='p',group='g',component_log_density=list(map(log,(.9,.1) if same else (.1,.9))))];gap=density(rows,lp,'page',False)-density(rows,lp,'line',True);assert (gap>0)==same
        assert density(rows,lp,'page',False)==density(rows,lp,'group',False)
        for r in rows:assert density([r],lp,'page',False)==density([r],lp,'line',False)
    fixture=dict(cells=[dict(key=['p',2,0,'BODY'],slots=[[0,1]])],rows=rows);compare(fixture,json.loads(encode(fixture)))
    return dict(exhaustive_joint_sequences=1024,exact_normalization=True,identical_line_marginals=True,balanced_facing_laws=True,positive_and_opposed_controls=True,line_permutation_and_class_relabeling=True,independent_prequential_audit=True,full_JSON_roundtrip=True,maximum_owned_log_delta=maxerror)


def evaluate(container,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={v:project(container['views'][v],split,folds,audit,budget,lambda r:checkpoint(r|dict(view=v))) for v in base.VIEWS}
    assert [(r['support']['lines'],r['support']['tail_words'],r['support']['groups']) for r in ready.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(r['support']['passes'] for r in ready.values()):return dict(outcome='UNASSESSABLE_PAGE_PROFILE_SUPPORT',views=ready)
    views={v:analyze(r,audit,1527000+10000000*i,budget,lambda row:checkpoint(row|dict(view=v))) for i,(v,r) in enumerate(ready.items())};return dict(outcome=decision(views),views=views)


def main(audit,qualify):
    if qualify:
        start=time.monotonic();checks=selfcheck();assert time.monotonic()-start<120 and working_set()<1024**3;base.write(OUT+'/owned_qualification.json',checks|dict(source_reads=0,seconds=time.monotonic()-start));print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']=={SOURCE:SOURCE_SHA} and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1527.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources={SOURCE:SOURCE_SHA}));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<120,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            budget();consumed.append(SOURCE);journal.write(json.dumps(dict(path=SOURCE,sha256=SOURCE_SHA))+'\n');journal.flush();container=json.loads(archive.read_once(SOURCE,SOURCE_SHA,cap=8*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<8*1024**2
            result=evaluate(container,audit,budget,checkpoint)
        budget();maximum=None
        # Native output must survive the same JSON representation as the saved producer.
        result=json.loads(encode(result))
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        assert len(encode(result))<16*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--qualify' in sys.argv)
