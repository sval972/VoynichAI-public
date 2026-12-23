"""Fine boundary conditional order using frozen exploratory tables, no refit."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
import json,subprocess,sys,time
from math import fsum,log
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1480 as profile
from tools import E1509_math as core
base,archive,encode=profile.base,profile.archive,profile.encode
OUT='results/E1509';REG='data/metadata/E1509_registration.json';PROTOCOL='experiments/E1509_FINE_ORDER_SWAP_PROTOCOL.md'
MODEL={'producer':'86bd5b83f5c6830a3061e4a1f06636913efcd7ac515e96e9c87252e7732f244a','auditor':'f521ec24d7c5d4f9fd747ca9fefc68aab953b35945b12de9d35a9da2e297cfbc'}
FRAMES={'ZL_EVA':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','IT_EVA':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
def sources(ph):return {f'results/E1165/v1/{v}/frame.json.gz':h for v,h in FRAMES.items()}|{f'results/E1485/{ph}.json.gz':MODEL[ph]}


def prepare(frame,saved,split,folds,audit):
    base.validate_frame(frame,split,folds,base.ALPHABET);keys=('source_index','locus','page','group','fold');old={r['source_index']:r for r in saved['rows']}
    assert len(old)==len(saved['rows'])==len(frame) and set(old)=={r['source_index'] for r in frame}
    for r in frame:assert all(r[k]==old[r['source_index']][k] for k in keys) and sha256(encode(r['line'].split()[1:])).hexdigest()==old[r['source_index']]['word_digest']
    letters=sorted(base.ALPHABET);models={}
    for f in range(5):
        fit=saved['fits'][str(f)];train=[r for r in frame if r['fold']!=f];counts=Counter(w for r in train for w in r['line'].split()[1:]);assert sha256(encode(counts)).hexdigest()==fit['count_digest']
        assert not set(fit['groups']['A'])&set(fit['groups']['B']);components=[];Fs=[]
        for z,certificate in zip(('A','B'),fit['profiles'],strict=True):
            gs=set(fit['groups'][z]);assert certificate['label']==z and gs<={r['group'] for r in train}
            selected=[r for r in train if r['group'] in gs];classes=Counter(w for r in selected for w in r['line'].split()[1:])
            assert len(gs)>=5 and len({r['fold'] for r in selected})>=3 and classes.total()>=100
            assert sha256(encode(classes)).hexdigest()==fit['class_count_digests'][z]
            b=profile.ProfileLaw(counts,classes,letters,audit);initial=certificate['initial'];table=certificate['tables']['full']
            assert len(initial)==len(table)==len(letters) and all(len(row)==len(letters) for row in table)
            assert max(abs(float(b.initial[c])-x) for c,x in zip(letters,initial,strict=True))<1e-10
            assert all(x>0 for x in initial) and all(x>0 for row in table for x in row)
            Fs.append([[x/initial[j] for j,x in enumerate(row)] for row in table]);components.append(b)
        p=Fraction(len(fit['groups']['A'])+1,sum(len(x) for x in fit['groups'].values())+2);assert str(p)==fit['prior_A_exact']
        models[f]=dict(components=components,Fs=Fs,logpriors=[log(float(p)),log(float(1-p))])
    selected=sum(len(core.pairs(r['line'].split()[1:])) for r in frame);selected_groups={r['group'] for r in frame if core.pairs(r['line'].split()[1:])}
    return dict(frame=frame,models=models,index={c:i for i,c in enumerate(letters)},support=dict(lines=len(frame),words=sum(r['K']-1 for r in frame),groups=len({r['group'] for r in frame}),selected_pairs=selected,selected_groups=len(selected_groups),passes=selected>=100 and len(selected_groups)>=20))


def summarize(groups,audit,seed):
    sampler=base.reference_bootstrap if audit else base.bootstrap;out={}
    for j,key in enumerate(('directed_coarse','reversible_coarse','directed_reversible')):
        records=[dict(group=g,glyphs=d[0],gain_bits=d[j+1]) for g,d in sorted(groups.items())];s=sampler(records,seed)['summary'];s['negative_groups']=sum(r['gain_bits']/r['glyphs'] < -1e-8 for r in records);s['zero_groups']=sum(abs(r['gain_bits']/r['glyphs'])<=1e-8 for r in records);out[key]=s
    return out


def view(d,audit,seed,budget,checkpoint):
    groups=defaultdict(lambda:[0,0.,0.,0.]);rows=[];nond=variable=0
    for row in sorted(d['frame'],key=lambda r:r['source_index']):
        budget();words=row['line'].split()[1:];model=d['models'][row['fold']];W=[p+fsum(c.word_log(w) for w in words) for p,c in zip(model['logpriors'],model['components'],strict=True)]
        original={law:core.full(words,model['Fs'],d['index'],law) for law in ('D','R')};pairs=[]
        for i,j in core.pairs(words):
            s=core.score(words,i,j,model['Fs'],W,d['index'],audit,original);nond+=not s['degenerate'];variable+=((words[i][0],words[i][-1])!=(words[j][0],words[j][-1]));pairs.append(dict(positions=[i,j],word_digests=[sha256(words[k].encode()).hexdigest() for k in (i,j)],**s))
        scores=[fsum(p['contrasts'][j] for p in pairs) for j in range(3)];g=groups[row['group']];g[0]+=len(words)
        for j in range(3):g[j+1]+=scores[j]
        result={k:row[k] for k in ('source_index','locus','page','group','fold')};result.update(tail_words=len(words),word_digest=sha256(encode(words)).hexdigest(),pairs=pairs,contrasts=scores)
        rows.append(result);checkpoint(dict(source_index=row['source_index'],group=row['group'],selected_pairs=len(pairs),contrasts=scores))
    return dict(rows=rows,support=d['support']|dict(nondegenerate_pairs=nond,fine_variable_pairs=variable),groups=dict(groups),summaries=summarize(groups,audit,seed))


def evaluate(read,audit,budget,checkpoint):
    ph='auditor' if audit else 'producer';saved=read(f'results/E1485/{ph}.json.gz');split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:ready[v]=prepare(read(f'results/E1165/v1/{v}/frame.json.gz'),saved['views'][v],split,folds,audit)
    assert sum(d['support']['lines'] for d in ready.values())==2257 and sum(d['support']['words'] for d in ready.values())==17676
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:d['support'] for v,d in ready.items()})
    views={v:view(d,audit,1509000+10000*i,budget,lambda r:checkpoint(dict(view=v,**r))) for i,(v,d) in enumerate(ready.items())}
    def win(key,sign=1):return all(sign*d['summaries'][key]['mean']>.01 and sign*d['summaries'][key]['low' if sign==1 else 'high']>0 for d in views.values())
    primary=win('directed_coarse') and win('reversible_coarse');direction='DIRECTED_FINE' if win('directed_reversible') else 'REVERSIBLE_FINE' if win('directed_reversible',-1) else 'DIRECTION_UNRESOLVED'
    return dict(outcome='FINE_BOUNDARY_CONDITIONAL_GAIN' if primary else 'UNRESOLVED',direction=direction,views=views)


def compare(a,b,path='root'):
    if isinstance(a,float) or isinstance(b,float):
        error=abs(a-b);assert error<=1e-8,(path,a,b);return error,path
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        return max((compare(a[k],b[k],path+'.'+k) for k in a),default=(0.,path))
    if isinstance(a,list):
        assert len(a)==len(b),path
        return max((compare(x,y,f'{path}.{i}') for i,(x,y) in enumerate(zip(a,b,strict=True))),default=(0.,path))
    assert a==b,(path,a,b);return 0.,path


def selfcheck(audit):
    checks=core.selfcheck();frame=[dict(source_index=i,locus=f'f{i+8}r.1',page=f'f{i+8}r',group=f'owned{i}',fold=i%5,line='o '+' '.join(['aa','ab','bb']*12),K=37,glyphs=73) for i in range(25)]
    split={r['group']:dict(split='train',pages=[r['page']]) for r in frame};folds={r['group']:r['fold'] for r in frame};letters=sorted(base.ALPHABET)
    saved=dict(rows=[{k:r[k] for k in ('source_index','locus','page','group','fold')}|dict(word_digest=sha256(encode(r['line'].split()[1:])).hexdigest()) for r in frame],fits={})
    for f in range(5):
        train=[r for r in frame if r['fold']!=f];common=Counter(w for r in train for w in r['line'].split()[1:]);groups={z:sorted(r['group'] for r in train if r['source_index']%2==i) for i,z in enumerate(('A','B'))};profiles=[];digests={}
        for z in ('A','B'):
            cs=Counter(w for r in train if r['group'] in groups[z] for w in r['line'].split()[1:]);b=profile.ProfileLaw(common,cs,letters,audit);initial=[float(b.initial[c]) for c in letters];profiles.append(dict(label=z,initial=initial,tables=dict(full=[initial for c in letters])));digests[z]=sha256(encode(cs)).hexdigest()
        p=Fraction(len(groups['A'])+1,sum(len(gs) for gs in groups.values())+2);saved['fits'][str(f)]=dict(groups=groups,prior_A_exact=str(p),profiles=profiles,count_digest=sha256(encode(common)).hexdigest(),class_count_digests=digests)
    d=prepare(frame,saved,split,folds,audit);result=view(d,audit,1509000,lambda:None,lambda r:None);assert all(abs(s['mean'])<1e-12 for s in result['summaries'].values())
    poisoned=json.loads(json.dumps(saved));poisoned['fits']['0']['count_digest']='poison'
    try:prepare(frame,poisoned,split,folds,audit)
    except AssertionError:pass
    else:raise AssertionError('wrong source fit count accepted')
    try:prepare([frame[0]|dict(analysis_role='val')]+frame[1:],saved,split,folds,audit)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    return checks|dict(owned_full_pipeline=True,independence_composite_zero=True,count_digest_refused=True,protected_role_refused=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);allowed=sources(ph);assert reg['sources'][ph]==allowed and reg['scientific_checks']==checks and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1509.py','tools/E1509_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<120,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();budget();return json.loads(archive.read_once(path,allowed[path],cap=(8 if '/E1485/' in path else 4)*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};maximum=compare(result,base.readgz(OUT+'/producer.json.gz'))
        assert len(encode(result))<32*1024**2;path=OUT+f'/{ph}.json.gz';base.write(path,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={path:base.sha(path)},seconds=time.monotonic()-start,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
