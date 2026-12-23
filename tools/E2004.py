"""Forecast audited three-line spans under adjacent and exchangeable sharing."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1917 as roster, E1922 as laws

base, page, encode = roster.base, roster.page, roster.encode
context, markers, previous = roster.context, roster.markers, roster.previous
SOURCE, LINKS = roster.SOURCE, roster.LINKS
OUT = 'results/E2004'
REG = 'data/metadata/E2004_registration.json'
PROTOCOL = 'experiments/E2004_ADJACENT_PAIR_SIGN_SHARING_PROTOCOL.md'
CODE = 'tools/E2004.py'
PAIRS = tuple(combinations(range(3), 2))
VIEWS = ('ZL_EVA', 'IT_EVA')
PRIMARY = ('ADJACENT', 'EXCHANGEABLE')
SECONDARY = (('PAGE','INDEPENDENT'), ('PAGE','ADJACENT'), ('PAGE','EXCHANGEABLE'),
             ('ADJACENT','INDEPENDENT'), ('EXCHANGEABLE','INDEPENDENT'))
MODELS = ('INDEPENDENT', 'PAGE', *PRIMARY)


def avg_log(values):
    pivot = max(values)
    return pivot + log2(fsum(2.**(x-pivot) for x in values)/len(values))


def mixture(gains):
    middle = [avg_log([value for pair,value in zip(PAIRS,gains,strict=True) if i in pair])
              for i in range(3)]
    uniform = avg_log(gains)
    assert abs(avg_log(middle)-uniform)<1e-10
    return middle,uniform


def forecast(fit,lines,alphabet,audit):
    total = laws.page_scores(fit, lines, alphabet, audit)
    independent = total['LINE_ROW']
    gain = []
    for i,j in PAIRS:
        pair = laws.page_scores(fit, [lines[i],lines[j]], alphabet, audit)
        if audit:
            singleton = laws.page_scores(fit, [lines[3-i-j]], alphabet, True)
            gain.append(fsum((pair['PAGE_ROW'], singleton['LINE_ROW'], -independent)))
        else:
            gain.append(pair['PAGE_ROW']-pair['LINE_ROW'])
    centers,uniform = mixture(gain)
    scores=dict(INDEPENDENT=independent,PAGE=total['PAGE_ROW'],
                ADJACENT=independent+centers[1],EXCHANGEABLE=independent+uniform)
    return dict(lengths=list(map(len,lines)),pair_gains=gain,center_gains=centers,
                uniform_gain=uniform,scores=scores)


def contrast(groups,pair,per_sign,margin,seed,audit):
    a,b=pair
    def one(row):
        value=(row['scores'][a]-row['scores'][b]) if per_sign else row['center_gains'][1]-row['uniform_gain']
        return value/sum(row['lengths']) if per_sign else value
    d={g:fsum(map(one,rows))/len(rows) for g,rows in groups.items()}
    e=context.partition.effects.effect(d,seed,audit)[0]
    return e|dict(positive=min(e['mean'],e['deletion'][0])>margin and e['range'][0]>0,
                  negative=max(e['mean'],e['deletion'][1])<-margin and e['range'][1]<0,
                  equivalent=max(map(abs,(e['mean'],*e['deletion'],*e['range'])))<margin)


def evaluate(raw, links, split, folds, audit, budget, checkpoint, owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for j,view in enumerate(VIEWS):
        src=entries[view]
        texts=previous.projection(src)
        assert all(len(s)>=3 and set(s)<=set(previous.ALPHABET) for s in texts.values())
        chains=roster.triplets(src,links[view],owned,view,audit)
        if not owned:
            expected={'ZL_EVA':(75,25),'IT_EVA':(903,42)}
            assert (len(chains),len({src[b]['group'] for _,b,_ in chains}))==expected[view]
        groups,fits=defaultdict(list),{}
        for fold in sorted({r['fold'] for r in src.values()}):
            train=[l for l,r in src.items() if r['fold']!=fold]
            fit=previous.counts([texts[l] for l in train],audit)
            excluded={src[l]['group'] for l in train}
            query=[row for row in chains if src[row[1]]['fold']==fold]
            for chain in query:
                budget()
                g=src[chain[1]]['group']
                assert g not in excluded
                row=forecast(fit,[texts[l] for l in chain],previous.ALPHABET,audit)
                groups[g].append(row|dict(loci=list(chain),fold=fold,page=src[chain[1]]['page']))
            info=dict(triples=len(query),training_groups=len(excluded),training_events=fit.n,
                      query_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)]=info
            checkpoint(dict(view=view,stage='HELD_TRIPLE_SCORES',fold=fold,**info))
        counts={g:sum(max(r['center_gains'])-min(r['center_gains'])>1e-10 for r in rows)
                for g,rows in groups.items()}
        support=dict(triples=len(chains),groups=len(groups),variable_triples=sum(counts.values()),
                     variable_groups=sum(c>0 for c in counts.values()))
        support['passes']=support['variable_triples']>=55 and support['variable_groups']>=20
        views[view]=dict(ledger=groups,fits=fits,support=support)
    status='UNASSESSABLE'
    if all(r['support']['passes'] for r in views.values()):
        for j,v in enumerate(VIEWS):
            d=views[v]
            seed=2004000+100*j
            d['primary']=contrast(d['ledger'],PRIMARY,False,.05,seed,audit)
            d['secondary']={'-'.join(p):contrast(d['ledger'],p,True,.01,seed+k,audit)
                            for k,p in enumerate(SECONDARY,1)}
        status='OPEN'
        for flag,label in (('positive','ADJACENT_ADVANTAGE'),('negative','EXCHANGEABLE_ADVANTAGE'),
                           ('equivalent','PRACTICAL_EQUIVALENCE')):
            if all(v['primary'][flag] for v in views.values()):
                status=label
    return dict(outcome=status,views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    alphabet='ab'
    pf,af=(previous.counts(['abababaab','bbaaaaa'],audit) for audit in (False,True))
    one='a'*28
    two='aab'*9+'a'
    for audit,fit in ((False,pf),(True,af)):
        close=forecast(fit,[one,one,two],alphabet,audit)
        far=forecast(fit,[one,two,one],alphabet,audit)
        reverse=forecast(fit,[two,one,one],alphabet,audit)
        whole=forecast(fit,[one]*3,alphabet,audit)
        assert close['scores']['ADJACENT']>close['scores']['EXCHANGEABLE']
        assert far['scores']['ADJACENT']<far['scores']['EXCHANGEABLE']
        assert close['scores']==reverse['scores'] or all(abs(close['scores'][k]-reverse['scores'][k])<1e-10 for k in MODELS)
        assert whole['scores']['PAGE']>whole['scores']['ADJACENT']+1.
        origins=[close,far,reverse]
        assert max(o['scores']['EXCHANGEABLE'] for o in origins)-min(o['scores']['EXCHANGEABLE'] for o in origins)<1e-10
        assert abs(fsum(2**(o['scores']['ADJACENT']-o['scores']['EXCHANGEABLE']) for o in origins)-3.)<1e-10
        unequal=['abaaab','abaaababa','bba']
        original=forecast(fit,unequal,alphabet,audit)
        flipped=forecast(fit,unequal[::-1],alphabet,audit)
        assert all(abs(original['scores'][k]-flipped['scores'][k])<1e-10 for k in MODELS)
        texts=[''.join(t) for t in product(alphabet,repeat=3)]
        outcomes=[forecast(fit,list(ls),alphabet,audit)['scores'] for ls in product(texts,repeat=3)]
        assert all(abs(fsum(2.**s[k] for s in outcomes)-1)<1e-10 for k in MODELS)
    q=forecast(pf,[one,one,two],alphabet,False)
    r=forecast(af,[one,one,two],alphabet,True)
    assert all(abs(q['scores'][k]-r['scores'][k])<1e-10 for k in MODELS)
    assert max(mixture([1000.,-1000.,-2000.])[0])<1000.


def triplet_fixture():
    yield from roster.triplet_fixture()


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            names = ('E008_TRAIN_DERIVED',*LINKS)
            inputs = []
            for i,(name,(path,digest)) in enumerate(zip(names,sources.items(),strict=True)):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,role=name)))
                journal.flush()
                consumed.append(path)
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else context.metadata(path,digest))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            result = evaluate(inputs[0],dict(zip(LINKS,inputs[1:],strict=True)),split,folds,
                              audit,budget,checkpoint,owned)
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
        native = out+'/invented.jsonl.gz'
        geometry = {view:{} for view in LINKS}
        with gzip.open(ROOT/native,'xb') as stream:
            for row,split,folds in triplet_fixture():
                stream.write(encode(row))
                if row['view'].endswith('|strict-v1'):
                    geometry[row['source']+'_EVA'][row['locus_id']] = row['folio_group']
        sources = {native:base.sha(native)}
        for view,lines in geometry.items():
            synthetic = []
            for loc,g in lines.items():
                p,n = loc.rsplit('.',1)
                next_id = p+'.'+str(int(n)+1)
                synthetic.append(dict(locus=loc,group=g,page=p,next_locus=next_id,eligible=next_id in lines))
            path = out+'/invented_'+view+'.json.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                stream.write(encode(synthetic))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
        assert result['protected_access'] is False
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['four normalized complete sequence laws', 'known adjacent and outer pair signals',
                'whole-span dependence control', 'reversal and unequal lengths',
                'all three centre probabilities', 'stabilized extreme mixtures',
                'direct and collapsed full invented pipelines']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and reg['source_order']==list(SOURCE)
    assert not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
