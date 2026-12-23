"""Matched first/second observed cue roles on the same future suffix."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations,product
import json,subprocess,sys,time
from math import exp,fsum,log
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1500 as old
from tools import E1511 as previous
base,archive,encode=old.base,old.archive,old.encode
logsum=previous.core.logsum
OUT='results/E1512';REG='data/metadata/E1512_registration.json';PROTOCOL='experiments/E1512_MATCHED_CUE_ROLE_PROTOCOL.md'
LAWS=('SECOND','FIRST','INDEPENDENT')
sources=previous.sources


def posterior(priors,values):
    xs=[p+v for p,v in zip(priors,values,strict=True)];norm=logsum(xs);return [x-norm for x in xs]


def pairing(A,B,ta,tb,identical,audit):
    if identical:return dict(log_probabilities=[0.,0.,0.],contrasts=[0.,0.,0.],degenerate=True)
    result=[]
    for law in LAWS:
        if audit:
            actual=logsum(A[law][i]+ta[i]+B[law][j]+tb[j] for i,j in product(range(2),repeat=2));swapped=logsum(B[law][i]+ta[i]+A[law][j]+tb[j] for i,j in product(range(2),repeat=2))
        else:
            actual=logsum(p+t for p,t in zip(A[law],ta,strict=True))+logsum(p+t for p,t in zip(B[law],tb,strict=True));swapped=logsum(p+t for p,t in zip(B[law],ta,strict=True))+logsum(p+t for p,t in zip(A[law],tb,strict=True))
        result.append(actual-logsum([actual,swapped]))
    second,first,independent=result;assert abs(independent+log(2))<1e-10
    return dict(log_probabilities=result,contrasts=[(second-first)/log(2),(second-independent)/log(2),(first-independent)/log(2)],degenerate=False)


def prepare(frame,saved,split,folds):
    base.validate_frame(frame,split,folds,base.ALPHABET);source={r['source_index']:r for r in saved['rows']};assert len(frame)==len(source)==len(saved['rows']);pages=defaultdict(list);rows=sorted(frame,key=lambda r:r['source_index'])
    for r in rows:
        assert all(r[k]==source[r['source_index']][k] for k in ('source_index','locus','page','group','fold')) and sha256(encode(r['line'].split()[1:])).hexdigest()==source[r['source_index']]['word_digest'];pages[r['page']].append(r)
    n=0;groups=set()
    for rs in pages.values():
        assert len({(r['group'],r['fold']) for r in rs})==1;c=sum(a['line'].split()[:2]!=b['line'].split()[:2] for a,b in combinations(rs,2));n+=c
        if c:groups.add(rs[0]['group'])
    support=dict(lines=len(rows),future_words=sum(r['K']-2 for r in rows),groups=len({r['group'] for r in rows}),nondegenerate_pairs=n,pair_groups=len(groups),passes=n>=100 and len(groups)>=20)
    return dict(frame=rows,pages=dict(pages),saved=saved,support=support)


def build(d,audit,budget,checkpoint):
    models={};certs={};letters=sorted(base.ALPHABET)
    for f in range(5):
        budget();fit=d['saved']['fits'][str(f)];train=[r for r in d['frame'] if r['fold']!=f];counts=Counter(w for r in train for w in r['line'].split()[1:]);assert sha256(encode(counts)).hexdigest()==fit['count_digest'];gs=fit['fitting_groups'];assert not set(gs['A'])&set(gs['B']);components=[]
        for z in ('A','B'):
            assert set(gs[z])<={r['group'] for r in train};selected=[r for r in train if r['group'] in gs[z]];cs=Counter(w for r in selected for w in r['line'].split()[1:]);assert len(gs[z])>=5 and len({r['fold'] for r in selected})>=3 and cs.total()>=100;assert sha256(encode(cs)).hexdigest()==fit['class_digests'][z];components.append(old.prior.prior.ProfileLaw(counts,cs,letters,audit))
        p=Fraction(len(gs['A'])+1,sum(map(len,gs.values()))+2);assert str(p)==fit['prior_exact'];models[f]=dict(components=components,logpriors=[log(float(p)),log(float(1-p))]);certs[str(f)]={k:fit[k] for k in ('count_digest','class_digests','prior_exact','fitting_groups')};checkpoint(dict(status='FROZEN_LAWS_REBUILT',fold=f))
    return models,certs


def view(d,audit,seed,budget,checkpoint):
    models,certs=build(d,audit,budget,checkpoint);prepared={};rows=[];wordcounts=Counter()
    for r in d['frame']:
        budget();ws=r['line'].split();cues=ws[:2];future=ws[2:];assert future;m=models[r['fold']];cue_logs=[[b.word_log(w) for b in m['components']] for w in cues];post=dict(FIRST=posterior(m['logpriors'],cue_logs[0]),SECOND=posterior(m['logpriors'],cue_logs[1]),INDEPENDENT=m['logpriors']);tail=[fsum(b.word_log(w) for w in future) for b in m['components']];prepared[r['source_index']]=(post,tail,cues)
        record={k:r[k] for k in ('source_index','locus','page','group','fold')};record.update(cue_digests=[sha256(w.encode()).hexdigest() for w in cues],cue_class_log_densities=cue_logs,posteriors=post,future_words=len(future),future_digest=sha256(encode(future)).hexdigest(),future_class_log_densities=tail);rows.append(record);wordcounts[r['group']]+=len(future)
    aggregates={g:[] for g in wordcounts};pairs=[]
    for page,rs in sorted(d['pages'].items()):
        for a,b in combinations(rs,2):
            A,ta,ca=prepared[a['source_index']];B,tb,cb=prepared[b['source_index']];s=pairing(A,B,ta,tb,ca==cb,audit);aggregates[a['group']].append(s['contrasts']);pairs.append(dict(page=page,group=a['group'],source_indices=[a['source_index'],b['source_index']],**s))
        checkpoint(dict(status='PAGE_COMPLETE',page=page,pairs=len(rs)*(len(rs)-1)//2))
    groups={g:[wordcounts[g],*[fsum(x[j] for x in xs) for j in range(3)]] for g,xs in aggregates.items()};summaries={}
    for j,key in enumerate(('second_first','second_independent','first_independent')):
        rs=[dict(group=g,glyphs=r[0],gain_bits=r[j+1]) for g,r in sorted(groups.items())];s=(base.reference_bootstrap if audit else base.bootstrap)(rs,seed)['summary'];s['negative_groups']=sum(r['gain_bits']/r['glyphs'] < -1e-9 for r in rs);s['zero_groups']=sum(abs(r['gain_bits']/r['glyphs'])<=1e-9 for r in rs);summaries[key]=s
    return dict(rows=rows,pairs=pairs,groups=groups,support=d['support'],summaries=summaries,fitting_identity_certificates=certs)


def evaluate(read,audit,budget,checkpoint):
    ph='auditor' if audit else 'producer';saved=read(f'results/E1500/{ph}.json.gz');split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={v:prepare(read(f'results/E1165/v1/{v}/frame.json.gz'),saved['views'][v],split,folds) for v in base.VIEWS};assert sum(d['support']['lines'] for d in ready.values())==2257 and sum(d['support']['future_words'] for d in ready.values())==15419
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',views={v:dict(support=d['support'],identities=[{k:r[k] for k in ('source_index','locus','page','group','fold')} for r in d['frame']]) for v,d in ready.items()})
    views={v:view(d,audit,1512000+10000*i,budget,lambda r:checkpoint(dict(view=v,**r))) for i,(v,d) in enumerate(ready.items())}
    def win(key,sign=1):return all(sign*d['summaries'][key]['mean']>.01 and sign*d['summaries'][key]['low' if sign==1 else 'high']>0 for d in views.values())
    outcome='NONINITIAL_CUE_TRANSFER' if win('second_first') and win('second_independent') else 'INITIAL_CUE_TRANSFER_COMMON_TARGET' if win('second_first',-1) and win('first_independent') else 'INDEPENDENT_COMMON_TARGET_PREFERRED' if win('second_independent',-1) and win('first_independent',-1) else 'UNRESOLVED'
    return dict(outcome=outcome,law_order=list(LAWS),views=views)


def selfcheck(audit):
    laws=[{'a':.9,'b':.1},{'a':.1,'b':.9}];priors=[.5,.5];Q={w:fsum(p*d[w] for p,d in zip(priors,laws,strict=True)) for w in ('a','b')}
    totals={key:0. for key in LAWS}
    for a,b in product(('a','b'),repeat=2):
        marginal={key:0. for key in LAWS}
        for t in ('a','b'):
            values=dict(FIRST=Q[b]*fsum(p*d[a]*d[t] for p,d in zip(priors,laws,strict=True)),SECOND=Q[a]*fsum(p*d[b]*d[t] for p,d in zip(priors,laws,strict=True)),INDEPENDENT=Q[a]*Q[b]*Q[t])
            for key,x in values.items():totals[key]+=x;marginal[key]+=x
        assert all(abs(x-Q[a]*Q[b])<1e-12 for x in marginal.values())
    assert all(abs(x-1)<1e-12 for x in totals.values())
    def cue(a,b):return dict(FIRST=posterior(list(map(log,priors)),[log(d[a]) for d in laws]),SECOND=posterior(list(map(log,priors)),[log(d[b]) for d in laws]),INDEPENDENT=list(map(log,priors)))
    ta=[log(d['a']) for d in laws];tb=[log(d['b']) for d in laws];A=cue('a','a');B=cue('a','b');x=pairing(A,B,ta,tb,False,audit);y=pairing(B,A,ta,tb,False,not audit);assert x['contrasts'][0]>0 and x['contrasts'][1]>0
    assert max(abs(exp(a)+exp(b)-1) for a,b in zip(x['log_probabilities'],y['log_probabilities'],strict=True))<1e-12 and max(map(abs,pairing(A,B,ta,ta,False,audit)['contrasts']))<1e-12
    assert pairing(A,A,ta,tb,True,audit)['log_probabilities']==[0.,0.,0.]
    first_control=pairing(cue('a','b'),cue('b','b'),ta,tb,False,audit);assert first_control['contrasts'][0]<0 and first_control['contrasts'][2]>0
    frame=[dict(source_index=i,locus=f'f{i//2+8}r.{i%2+1}',page=f'f{i//2+8}r',group=f'owned{i//2}',fold=(i//2)%5,line=('aaba aa' if i%2 else 'abba ab')+' '+' '.join(['aa','ab','bb']*12),K=38,glyphs=78) for i in range(50)];split={r['group']:dict(split='train',pages=[r['page']]) for r in frame};folds={r['group']:r['fold'] for r in frame};saved=dict(rows=[{k:r[k] for k in ('source_index','locus','page','group','fold')}|dict(word_digest=sha256(encode(r['line'].split()[1:])).hexdigest()) for r in frame],fits={})
    for f in range(5):
        train=[r for r in frame if r['fold']!=f];common=Counter(w for r in train for w in r['line'].split()[1:]);groups={z:sorted({r['group'] for r in train if (r['source_index']//2)%2==i}) for i,z in enumerate(('A','B'))};cs={z:Counter(w for r in train if r['group'] in gs for w in r['line'].split()[1:]) for z,gs in groups.items()};p=Fraction(len(groups['A'])+1,sum(map(len,groups.values()))+2);saved['fits'][str(f)]=dict(count_digest=sha256(encode(common)).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in cs.items()},fitting_groups=groups,prior_exact=str(p))
    d=prepare(frame,saved,split,folds);result=view(d,audit,1512000,lambda:None,lambda r:None);assert all(abs(s['mean'])<1e-12 for s in result['summaries'].values());previous.compare(result,json.loads(encode(result)))
    bad=json.loads(json.dumps(saved));bad['fits']['0']['count_digest']='poison'
    try:build(prepare(frame,bad,split,folds),audit,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('count corruption accepted')
    try:prepare([frame[0]|dict(analysis_role='val')]+frame[1:],saved,split,folds)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    return dict(common_joint_cue_marginal=True,joint_density_normalization=True,known_second_role_positive=True,
                independent_class_pair_sum=True,swap_complementarity=True,duplicate_one_state=True,identical_future_zero=True,
                owned_full_pipeline=True,archive_roundtrip=True,count_digest_refused=True,protected_role_refused=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);allowed=sources(ph);assert reg['sources'][ph]==allowed and checks==reg['scientific_checks'] and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1512.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<120,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();budget();return json.loads(archive.read_once(path,allowed[path],cap=(64 if '/E1500/' in path else 4)*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};maximum=previous.compare(result,base.readgz(OUT+'/producer.json.gz'))
        assert len(encode(result))<32*1024**2;path=OUT+f'/{ph}.json.gz';base.write(path,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={path:base.sha(path)},seconds=time.monotonic()-start,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
