"""Test proper-fragment orientation on a known missing-space intervention."""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1860 as known, E1874 as orientation

base,page,encode = known.base,known.page,known.encode
fusion,historical = known.fusion,known.historical
SOURCE = known.SOURCE
OUT = 'results/E1896'
REG = 'data/metadata/E1896_registration.json'
PROTOCOL = 'experiments/E1896_KNOWN_SPACE_ORIENTATION_PROTOCOL.md'
CODE = 'tools/E1896.py'
FORMS = known.FORMS

LAWS = ('DIR','NORMAL','SWAP','FUSE','FUSE_PLUS_DIR')
fixture = known.fixture
CONTRASTS = (('DIR',None,.025),('NORMAL','SWAP',.005),
             ('FUSE_PLUS_DIR','FUSE',.005),('FUSE',None,.025))


def spelling_scores(word,model,cuts,audit):
    base_mass,normal,swap,_ = model.probabilities(word)
    n,s = log2((base_mass+normal)/2),log2((base_mass+swap)/2)
    shared = log2(base_mass)
    fuse = known.scores(word,model.law,cuts,audit)[0][0]
    return n-s,n-shared,s-shared,fuse,fuse+n-s


def score_pairs(pairs,model,cuts,audit,budget):
    groups,cache=defaultdict(list),{}
    identity=sha256()
    for i,(page,positive,negative) in enumerate(pairs):
        if i%100==0:
            budget()
        for w in (positive[0],negative[0]):
            if w not in cache:
                cache[w]=spelling_scores(w,model,cuts,audit)
        p,n=cache[positive[0]],cache[negative[0]]
        odds=[a-b for a,b in zip(p,n,strict=True)]
        assignment=[known.log_assignment(q) for q in odds]
        guesses=[1. if q>1e-12 else 0. if q< -1e-12 else .5 for q in odds]
        groups[page].append((assignment,guesses,p[0],n[0]))
        identity.update(encode([page,positive[2],positive[3],positive[1],negative[2],negative[3],len(positive[0])]))
    return groups,identity.hexdigest()


def summarize(groups,seed,audit):
    ledger={}
    for page,rows in groups.items():
        n=len(rows)
        ledger[page]=dict(pairs=n,assignment=[fsum(z[0][i] for z in rows)/n for i in range(len(LAWS))],
            accuracy=[fsum(z[1][i] for z in rows)/n for i in range(len(LAWS))],
            dir_positive=fsum(z[2] for z in rows)/n,dir_intact=fsum(z[3] for z in rows)/n)
    n=len(ledger)
    pairs=sum(z['pairs'] for z in ledger.values())
    support=n>=25 and pairs>=200
    if n<2:
        return dict(pages=n,pairs=pairs,support=False,contrasts={},detectors={},ledger=ledger)
    detectors={name:dict(log_probability=fsum(z['assignment'][i] for z in ledger.values())/n,
                         accuracy=fsum(z['accuracy'][i] for z in ledger.values())/n)
               for i,name in enumerate(LAWS)}
    contrasts={}
    for j,(a,b,margin) in enumerate(CONTRASTS):
        left=LAWS.index(a)
        right=LAWS.index(b) if b else None
        gain={g:z['assignment'][left]-(z['assignment'][right] if b else -1.) for g,z in ledger.items()}
        effect=fusion.effects.effect(gain,seed+j,audit)[0]
        effect['passes']=support and min(effect['mean'],*effect['deletion'])>margin and effect['range'][0]>0.
        contrasts[a+'_minus_'+(b or 'BLIND')]=effect
    observations={}
    for j,key in enumerate(('dir_positive','dir_intact','positive_minus_intact')):
        data={g:(z[key] if key in z else z['dir_positive']-z['dir_intact']) for g,z in ledger.items()}
        observations[key]=fusion.effects.effect(data,seed+20+j,audit)[0]
    return dict(pages=n,pairs=pairs,support=support,contrasts=contrasts,detectors=detectors,
                observations=observations,ledger=ledger)


def evaluate(aligned,runs,audit,budget,checkpoint,owned):
    rows,policy=historical.historical.paired_runs(BytesIO(aligned),BytesIO(runs),audit,budget,not owned)
    views={}
    for i,form in enumerate(FORMS):
        groups,coverage={},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train=[r for r in rows if r['fold']!=held]
            query=[r for r in rows if r['fold']==held]
            assert not ({r['page'] for r in train}&{r['page'] for r in query})
            stock={w for r in train for w in r['forms'][form]}
            fit=[dict(word=w,role=0,locus=r['run'],i=j) for r in train for j,w in enumerate(r['forms'][form])]
            model=orientation.OrientationLaw(fit,audit)
            table=known.table([dict(words=r['forms'][form]) for r in train],model.law)
            widths={n for k,n in model.parts.sequence_total if k==2 and model.parts.convolution[2][n]}
            pairs,counts=known.candidates(query,stock,widths,form,budget)
            result,identity=score_pairs(pairs,model,table,audit,budget)
            assert not groups.keys()&result.keys()
            groups.update(result)
            coverage[str(held)]=counts|dict(match_identity=identity)
            checkpoint(dict(form=form,fold=held,groups=len(result),pairs=len(pairs)))
        result=summarize(groups,1896000+100*i,audit)
        assert owned or result['pairs']==(2928 if form=='facs' else 2801)
        views[form]=result|dict(coverage=coverage)
    support=all(z['support'] for z in views.values())
    detects=support and all(z['contrasts']['DIR_minus_BLIND']['passes'] and
                            z['detectors']['DIR']['accuracy']>.55 for z in views.values())
    adds=support and all(z['contrasts']['FUSE_PLUS_DIR_minus_FUSE']['passes'] for z in views.values())
    benchmark=support and all(z['contrasts']['FUSE_minus_BLIND']['passes'] and
                              z['detectors']['FUSE']['accuracy']>.55 for z in views.values())
    status=('UNASSESSABLE' if not support or not benchmark else 'DIRECTION_AND_ADDED_VALUE' if detects and adds
            else 'DIRECTION_ONLY' if detects else 'ADDED_VALUE_ONLY' if adds else 'ORIENTATION_OPEN')
    return dict(outcome='KNOWN_SPACE_'+status,
                decision=dict(status=status,direction_detects=detects,adds_to_fuse=adds,benchmark=benchmark),
                views=views,source_policy_counts=policy['statuses'])


def qualify():
    known.qualify()
    lines=[('aba','abb','abaab'),('aaa','bba','bbaa'),('abb','baa','babb')]
    fit=[dict(word=w,role=0,locus=i,i=j) for i,line in enumerate(lines) for j,w in enumerate(line)]
    for audit in (False,True):
        model=orientation.OrientationLaw(fit,audit)
        tab=known.table([dict(words=w) for w in lines],model.law)
        p=spelling_scores('abaabb',model,tab,audit)
        r=spelling_scores('aabbaa',model,tab,audit)
        assert abs(p[0]-(p[1]-p[2]))<1e-12 and abs(p[4]-(p[3]+p[0]))<1e-12
        assert abs(p[0]-r[0])>1e-6
        assert p[3]==known.scores('abaabb',model.law,tab,audit)[0][0]
        x,y=known.log_assignment(p[0]-r[0]),known.log_assignment(r[0]-p[0])
        assert abs(2**x+2**y-1.)<1e-12


def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,historical.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,h in sources.items():
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='HISTORICAL_E013_DERIVED')))
                journal.flush()
                consumed.append(path)
                inputs.append(historical.read(path,h))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        sources = {}
        for i,z in enumerate(fixture()):
            p = out+f'/invented_{i}.jsonl.gz'
            with gzip.open(ROOT/p,'xb') as stream:
                stream.write(z)
            sources[p] = base.sha(p)
        for audit in (False,True):
            receipt = run_once(sources,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert r['source_policy_counts']['accepted']>=59158
        assert all(z['support'] and len(z['detectors'])==len(LAWS) for z in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['fixed normal and swapped odds','two-option normalization and FUSE reproduction','held known-space matches and support',
                'both complete invented phases']))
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
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
