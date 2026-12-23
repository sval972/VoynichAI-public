"""Initial internal spelling versus feature/page association; no new fit."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json,subprocess,sys,time
from math import fsum,log
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1500 as old
from tools import E1511_math as core
base,archive,encode=old.base,old.archive,old.encode
OUT='results/E1511';REG='data/metadata/E1511_registration.json';PROTOCOL='experiments/E1511_ACTUAL_INITIAL_CUE_PROTOCOL.md'
FRAME={'ZL_EVA':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','IT_EVA':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
MODEL={'producer':'a6d3bae5d696e4af0a452af20b722a38388c431310a6f2f898b7cd6ebf174897','auditor':'4345c7f1b8b7a60c727cadb251f9e5fcc1e10b99996587bcb45665108b4b96dc'}
def sources(ph):return {f'results/E1165/v1/{v}/frame.json.gz':h for v,h in FRAME.items()}|{f'results/E1500/{ph}.json.gz':MODEL[ph]}


def prepare(frame,saved,split,folds):
    base.validate_frame(frame,split,folds,base.ALPHABET);keys=('source_index','locus','page','group','fold');oldrows={r['source_index']:r for r in saved['rows']};pages=defaultdict(list)
    assert len(frame)==len(oldrows)==len(saved['rows'])
    rows=[]
    for r in sorted(frame,key=lambda r:r['source_index']):
        assert all(r[k]==oldrows[r['source_index']][k] for k in keys);words=r['line'].split();assert sha256(encode(words[1:])).hexdigest()==oldrows[r['source_index']]['word_digest']
        rows.append(r);pages[r['page']].append(r)
    count=0;groups=set()
    for rs in pages.values():
        assert len({(r['group'],r['fold']) for r in rs})==1
        n=sum(a['line'].split()[0]!=b['line'].split()[0] for a,b in combinations(rs,2));count+=n
        if n:groups.add(rs[0]['group'])
    support=dict(lines=len(rows),tail_words=sum(r['K']-1 for r in rows),groups=len({r['group'] for r in rows}),nondegenerate_pairs=count,pair_groups=len(groups),passes=count>=100 and len(groups)>=20)
    return dict(frame=rows,pages=dict(pages),saved=saved,support=support)


def build(d,audit,budget,checkpoint):
    frame=d['frame'];models={};letters=sorted(base.ALPHABET);certs={}
    for f in range(5):
        budget();fit=d['saved']['fits'][str(f)];train=[r for r in frame if r['fold']!=f];counts=Counter(w for r in train for w in r['line'].split()[1:]);assert sha256(encode(counts)).hexdigest()==fit['count_digest'];gs=fit['fitting_groups'];assert not set(gs['A'])&set(gs['B']);components=[]
        for z in ('A','B'):
            assert set(gs[z])<={r['group'] for r in train};selected=[r for r in train if r['group'] in gs[z]];cs=Counter(w for r in selected for w in r['line'].split()[1:]);assert len(gs[z])>=5 and len({r['fold'] for r in selected})>=3 and cs.total()>=100;assert sha256(encode(cs)).hexdigest()==fit['class_digests'][z]
            components.append(old.prior.prior.ProfileLaw(counts,cs,letters,audit))
        p=Fraction(len(gs['A'])+1,sum(map(len,gs.values()))+2);assert str(p)==fit['prior_exact'];priors=[log(float(p)),log(float(1-p))];targets=[r for r in frame if r['fold']==f];headers=[r['line'].split()[0] for r in targets];queries=set(map(core.feature,headers));masses=[core.feature_masses(b,queries,audit,budget) for b in components]
        models[f]=dict(components=components,logpriors=priors,masses=masses);certs[str(f)]={k:fit[k] for k in ('count_digest','class_digests','prior_exact','fitting_groups')};checkpoint(dict(status='FEATURE_MASSES_READY',fold=f,query_features=len(queries)))
    return models,certs


def view(d,audit,seed,budget,checkpoint):
    models,certs=build(d,audit,budget,checkpoint);prepared={};rows=[];groupwords=Counter()
    for r in d['frame']:
        budget();words=r['line'].split();header,tail=words[0],words[1:];m=models[r['fold']];logs=[b.word_log(header) for b in m['components']];featurelogs=[log(ms[core.feature(header)]) for ms in m['masses']];assert min(a-b for a,b in zip(featurelogs,logs,strict=True))>=-1e-10
        posterior=core.posteriors(m['logpriors'],logs,featurelogs);tailweights=[fsum(b.word_log(w) for w in tail) for b in m['components']];prepared[r['source_index']]=(posterior,tailweights,header)
        record={k:r[k] for k in ('source_index','locus','page','group','fold')};record.update(header_digest=sha256(header.encode()).hexdigest(),header_feature=list(core.feature(header)),header_log_probabilities=logs,feature_log_masses=featurelogs,posteriors=posterior,tail_words=len(tail),tail_digest=sha256(encode(tail)).hexdigest(),tail_class_log_densities=tailweights);rows.append(record);groupwords[r['group']]+=len(tail)
    aggregates={g:[] for g in groupwords};pairs=[]
    for page,rs in sorted(d['pages'].items()):
        for a,b in combinations(rs,2):
            pa,ta,ha=prepared[a['source_index']];pb,tb,hb=prepared[b['source_index']];s=core.pairing(pa,pb,ta,tb,ha==hb,audit);aggregates[a['group']].append(s['contrasts']);pairs.append(dict(page=page,group=a['group'],source_indices=[a['source_index'],b['source_index']],**s))
        checkpoint(dict(status='PAGE_PAIRS_COMPLETE',page=page,lines=len(rs),pairs=len(rs)*(len(rs)-1)//2))
    groups={g:[groupwords[g],*[fsum(xs[j] for xs in scores) for j in range(3)]] for g,scores in aggregates.items()};summaries={}
    for j,key in enumerate(('full_feature','full_independent','feature_independent')):
        records=[dict(group=g,glyphs=r[0],gain_bits=r[j+1]) for g,r in sorted(groups.items())];s=(base.reference_bootstrap if audit else base.bootstrap)(records,seed)['summary'];s['negative_groups']=sum(r['gain_bits']/r['glyphs'] < -1e-9 for r in records);s['zero_groups']=sum(abs(r['gain_bits']/r['glyphs'])<=1e-9 for r in records);summaries[key]=s
    return dict(rows=rows,pairs=pairs,groups=groups,support=d['support'],summaries=summaries,fitting_identity_certificates=certs)


def evaluate(read,audit,budget,checkpoint):
    ph='auditor' if audit else 'producer';saved=read(f'results/E1500/{ph}.json.gz');split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={v:prepare(read(f'results/E1165/v1/{v}/frame.json.gz'),saved['views'][v],split,folds) for v in base.VIEWS}
    assert sum(d['support']['lines'] for d in ready.values())==2257 and sum(d['support']['tail_words'] for d in ready.values())==17676
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',views={v:dict(support=d['support'],identities=[{k:r[k] for k in ('source_index','locus','page','group','fold')}|dict(header_digest=sha256(r['line'].split()[0].encode()).hexdigest(),tail_digest=sha256(encode(r['line'].split()[1:])).hexdigest()) for r in d['frame']]) for v,d in ready.items()})
    views={v:view(d,audit,1511000+10000*i,budget,lambda r:checkpoint(dict(view=v,**r))) for i,(v,d) in enumerate(ready.items())}
    def win(key,sign=1):return all(sign*d['summaries'][key]['mean']>.01 and sign*d['summaries'][key]['low' if sign==1 else 'high']>0 for d in views.values())
    outcome='INTERNAL_INITIAL_ASSOCIATION' if win('full_feature') and win('full_independent') else 'FEATURE_INITIAL_ASSOCIATION' if win('full_feature',-1) and win('feature_independent') else 'INDEPENDENT_INITIAL_PREFERRED' if win('full_independent',-1) and win('feature_independent',-1) else 'UNRESOLVED'
    return dict(outcome=outcome,views=views)


def compare(a,b,path='root'):
    if isinstance(a,float) or isinstance(b,float):e=abs(a-b);assert e<=1e-9,(path,a,b);return e,path
    if isinstance(a,dict):
        assert a.keys()==b.keys();return max((compare(a[k],b[k],path+'.'+k) for k in a),default=(0.,path))
    if isinstance(a,list):
        assert len(a)==len(b);return max((compare(x,y,f'{path}.{i}') for i,(x,y) in enumerate(zip(a,b,strict=True))),default=(0.,path))
    assert a==b,(path,a,b);return 0.,path


def selfcheck(audit):
    checks=core.selfcheck(audit)
    frame=[dict(source_index=i,locus=f'f{i//2+8}r.{i%2+1}',page=f'f{i//2+8}r',group=f'owned{i//2}',fold=(i//2)%5,line=('aaba' if i%2 else 'abba')+' '+' '.join(['aa','ab','bb']*12),K=37,glyphs=76) for i in range(50)];split={r['group']:dict(split='train',pages=[r['page']]) for r in frame};folds={r['group']:r['fold'] for r in frame};saved=dict(rows=[],fits={})
    for r in frame:saved['rows'].append({k:r[k] for k in ('source_index','locus','page','group','fold')}|dict(word_digest=sha256(encode(r['line'].split()[1:])).hexdigest()))
    for f in range(5):
        train=[r for r in frame if r['fold']!=f];common=Counter(w for r in train for w in r['line'].split()[1:]);groups={z:sorted({r['group'] for r in train if (r['source_index']//2)%2==i}) for i,z in enumerate(('A','B'))};cs={z:Counter(w for r in train if r['group'] in gs for w in r['line'].split()[1:]) for z,gs in groups.items()};p=Fraction(len(groups['A'])+1,sum(map(len,groups.values()))+2);saved['fits'][str(f)]=dict(count_digest=sha256(encode(common)).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in cs.items()},fitting_groups=groups,prior_exact=str(p))
    d=prepare(frame,saved,split,folds);result=view(d,audit,1511000,lambda:None,lambda r:None);assert all(abs(s['mean'])<1e-12 for s in result['summaries'].values());compare(result,json.loads(encode(result)))
    bad=json.loads(json.dumps(saved));bad['fits']['0']['count_digest']='poison'
    try:build(prepare(frame,bad,split,folds),audit,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('count corruption accepted')
    try:prepare([frame[0]|dict(analysis_role='val')]+frame[1:],saved,split,folds)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    return checks|dict(owned_full_pipeline=True,identical_tail_zero_composite=True,archive_roundtrip=True,count_digest_refused=True,protected_role_refused=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);allowed=sources(ph);assert reg['sources'][ph]==allowed and checks==reg['scientific_checks'] and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1511.py','tools/E1511_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<180,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();budget();return json.loads(archive.read_once(path,allowed[path],cap=(64 if '/E1500/' in path else 4)*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};maximum=compare(result,base.readgz(OUT+'/producer.json.gz'))
        assert len(encode(result))<32*1024**2;path=OUT+f'/{ph}.json.gz';base.write(path,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={path:base.sha(path)},seconds=time.monotonic()-start,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
