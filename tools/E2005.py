"""Compare equal-size face and ordinal sign-sharing partitions."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, pairwise, product
from math import fsum
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1296 as leaves, E1922 as laws, E2004 as paired

previous = laws.previous
base,page,encode = laws.base,laws.page,laws.encode
context,markers = laws.context,laws.markers
SOURCE = laws.SOURCE
OUT = 'results/E2005'
REG = 'data/metadata/E2005_registration.json'
PROTOCOL = 'experiments/E2005_FACE_VS_POSITION_SIGN_SHARING_PROTOCOL.md'
CODE = 'tools/E2005.py'
HARD_SECONDS = 300
PARTITIONS = dict(FACE=((0,1),(2,3)),POSITION=((0,2),(1,3)),CROSSED=((0,3),(1,2)))
PAIRED = tuple(PARTITIONS)
MODELS = ('INDEPENDENT','LEAF',*PAIRED)
KEYS = tuple(combinations(PAIRED,2))
SECONDARY = (*((v,'INDEPENDENT') for v in PAIRED), *(('LEAF',v) for v in (*PAIRED,'INDEPENDENT')))


def rectangles(src,split,audit):
    faces=defaultdict(dict)
    for loc,row in src.items():
        p,g=row['page'],row['group']
        # Format identifies an ordinary recto/verso pair within the split manifest.
        other=leaves.counterpart(p,g,split)
        if other is None:
            continue
        number=loc.rsplit('.',1)[1]
        if re.fullmatch(r'[0-9]+',number):
            n=int(number)
            assert n not in faces[p], (p,n)
            faces[p][n]=loc
    out=[]
    cover={}
    for p,rows in sorted(faces.items()):
        if not p.endswith('r'):
            continue
        g=src[next(iter(rows.values()))]['group']
        other=leaves.counterpart(p,g,split)
        if other not in faces:
            continue
        there=faces[other]
        assert all(src[l]['group']==g for l in (*rows.values(),*there.values()))
        ordinals=sorted(set(rows)&set(there))
        if audit:
            assert ordinals==[n for n in sorted(rows) if n in there]
        members=[(rows[i],rows[j],there[i],there[j]) for i,j in pairwise(ordinals)]
        assert all(len({src[l]['fold'] for l in line})==1 for line in members)
        out.extend(members)
        cover[p]=dict(opposite=other,group=g,fold=src[next(iter(rows.values()))]['fold'],
                      recto=len(rows),verso=len(there),shared=len(ordinals),rectangles=len(members))
    return out,cover


def forecast(fit,lines,alphabet,audit):
    whole=laws.page_scores(fit,lines,alphabet,audit)
    scores=dict(INDEPENDENT=whole['LINE_ROW'],LEAF=whole['PAGE_ROW'])
    for name,blocks in PARTITIONS.items():
        estimates=[laws.page_scores(fit,[lines[i],lines[j]],alphabet,audit) for i,j in blocks]
        if audit:
            scores[name]=fsum(e['PAGE_ROW'] for e in estimates)
        else:
            gains=[e['PAGE_ROW']-e['LINE_ROW'] for e in estimates]
            scores[name]=whole['LINE_ROW']+fsum(gains)
    return dict(lengths=list(map(len,lines)),scores=scores)


def decide(views):
    for name in PAIRED:
        checks=[]
        for i,j in KEYS:
            if name in (i,j):
                checks.append((i+'-'+j,'positive' if name==i else 'negative'))
        if all(v['primary'][key][flag] for v in views.values() for key,flag in checks):
            return name+'_WINS'
    if all(e['equivalent'] for v in views.values() for e in v['primary'].values()):
        return 'PRACTICAL_EQUIVALENCE'
    return 'OPEN'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in paired.VIEWS:
        src=entries[view]
        texts=previous.projection(src)
        assert all(len(s)>=3 and set(s)<=set(previous.ALPHABET) for s in texts.values())
        cohort,cover=rectangles(src,split,audit)
        groups,fits=defaultdict(list),{}
        for fold in sorted({r['fold'] for r in src.values()}):
            train=[l for l,r in src.items() if r['fold']!=fold]
            fit=previous.counts([texts[l] for l in train],audit)
            excluded={src[l]['group'] for l in train}
            query=[rect for rect in cohort if src[rect[0]]['fold']==fold]
            for rect in query:
                budget()
                g=src[rect[0]]['group']
                assert g not in excluded
                row=forecast(fit,[texts[l] for l in rect],previous.ALPHABET,audit)
                groups[g].append(row|dict(loci=list(rect),fold=fold))
            info=dict(rectangles=len(query),training_groups=len(excluded),training_events=fit.n,
                      query_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)]=info
            checkpoint(dict(view=view,stage='HELD_FACE_SCORES',fold=fold,**info))
        def variable(r):
            choices=[r['scores'][name] for name in PAIRED]
            return max(choices)-min(choices)>1e-10
        counts=[sum(map(variable,rs)) for rs in groups.values()]
        support=dict(rectangles=len(cohort),groups=len(groups),leaves=len(cover),
                     variable_rectangles=sum(counts),variable_groups=sum(n>0 for n in counts))
        support['passes']=support['variable_rectangles']>=40 and support['variable_groups']>=15
        views[view]=dict(ledger=groups,coverage=cover,support=support,fits=fits)
    status='UNASSESSABLE'
    if all(v['support']['passes'] for v in views.values()):
        for j,name in enumerate(paired.VIEWS):
            d=views[name]
            seed=2005000+100*j
            for key,pairs,offset in (('primary',KEYS,0),('secondary',SECONDARY,10)):
                d[key]={'-'.join(p):paired.contrast(d['ledger'],p,True,.01,seed+offset+k,audit)
                        for k,p in enumerate(pairs)}
        status=decide(views)
    return dict(outcome=status,views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    alphabet='ab'
    first='a'*24
    other='aab'*7+'aa'
    x=[first,first,other,other]
    for audit in (False,True):
        fit=previous.counts(['abababaab','bbaaaaa'],audit)
        face=forecast(fit,x,alphabet,audit)['scores']
        position=forecast(fit,[first,other,first,other],alphabet,audit)['scores']
        crossed=forecast(fit,[first,other,other,first],alphabet,audit)['scores']
        for name,scores in zip(PAIRED,(face,position,crossed),strict=True):
            assert scores[name]>max(scores[k] for k in PAIRED if k!=name)+1
            assert scores[name]>scores['LEAF']
        swapped=forecast(fit,x[2:]+x[:2],alphabet,audit)['scores']
        assert max(abs(face[k]-swapped[k]) for k in MODELS)<1e-10
        uniform=forecast(fit,[first]*4,alphabet,audit)['scores']
        assert uniform['LEAF']>uniform['FACE']>uniform['INDEPENDENT']
        small=[''.join(t) for t in product(alphabet,repeat=3)]
        table=[forecast(fit,ls,alphabet,audit)['scores'] for ls in product(small,repeat=4)]
        assert max(abs(fsum(2**s[k] for s in table)-1.) for k in MODELS)<1e-10
        unbalanced=['ababaab','bba','ab','abaab']
        original=forecast(fit,unbalanced,alphabet,audit)['scores']
        reordered=forecast(fit,[unbalanced[i] for i in (1,0,3,2)],alphabet,audit)['scores']
        assert max(abs(original[k]-reordered[k]) for k in MODELS)<1e-10
    g='f700'
    split={g:dict(split='train',pages=[g+'r',g+'v',g+'r2'])}
    pages=[('r',(2,4,5)),('v',(1,2,5)),('r2',(2,5))]
    src={f'{g}{s}.{n}':dict(group=g,page=g+s,fold=0) for s,nums in pages for n in nums}
    for audit in (False,True):
        rows,coverage=rectangles(src,split,audit)
        assert rows==[(g+'r.2',g+'r.5',g+'v.2',g+'v.5')]
        assert coverage[g+'r']['shared']==2 and g+'r2' not in coverage
        assert not rectangles(src,{g:dict(split='test',pages=split[g]['pages'])},audit)[0]


def fixture():
    _,templates,_,_=markers.edits.fixture(groups=1)
    samples={row['source']:row for row in templates if row['view'].endswith('|strict-v1')}
    alphabet=previous.ALPHABET
    codes={c:'123456789abcdefghijklmnopq'[i] for i,c in enumerate(alphabet)}
    groups=[f'f{i}' for i in range(700,724)]
    split={g:dict(split='train',pages=[g+'r',g+'v']) for g in groups}
    folds={g:i%5 for i,g in enumerate(groups)}
    for proto in samples.values():
        for i,g in enumerate(groups):
            for j,p in enumerate(split[g]['pages']):
                for n in (1,2,4,5,6,8):
                    common,continuation=alphabet[0],alphabet[1+j]
                    motif=common+common+continuation
                    words=[motif*(5+(n+k)%3) for k in range(4)]
                    units=[['A'+codes[t] for t in w] for w in words]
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
        assert result['outcome']=='FACE_WINS' and not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['five full probability normalizations', 'distinct face, ordinal and crossed controls',
                'all-four shared fixture', 'face swap and unequal lengths',
                'exact ordinal, foldout and split barriers', 'both complete supported invented phases']))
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
