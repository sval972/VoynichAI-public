"""Test recovery of deliberately removed editorial spaces in manuscript TRAIN."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1889 as endpoints, E1898 as intervention

line = endpoints.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1899'
REG = 'data/metadata/E1899_registration.json'
PROTOCOL = 'experiments/E1899_EDITORIAL_SPACE_CONTROL_PROTOCOL.md'
CODE = 'tools/E1899.py'






LAWS=intervention.LAWS


def runs(rows,view):
    slots=defaultdict(list)
    for r in rows:
        slots[r['locus']].append(r)
    out=[]
    for name,z in slots.items():
        z.sort(key=lambda r:r['i'])
        first=z[0]
        assert all(r['i']==first['i']+i and all(r[k]==first[k] for k in ('page','group','fold'))
                   for i,r in enumerate(z))
        out.append(dict(run=name,page=first['page'],group=first['group'],fold=first['fold'],
                        forms={view:[r['word'] for r in z]}))
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,(view,source) in enumerate(entries.items()):
        rows=spelling.project(source,audit,budget)
        geometry=[dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                       width=len(r['word']),index=r['i']) for r in rows]
        query_runs=runs(rows,view)
        owner={r['page']:r['group'] for r in query_runs}
        assert all(owner[r['page']]==r['group'] for r in query_runs)
        groups,coverage,matched_pages=defaultdict(list),{},set()
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train=[r for r in rows if r['fold']!=held]
            query=[r for r in query_runs if r['fold']==held]
            assert not ({r['group'] for r in train}&{r['group'] for r in query})
            fit=[dict(word=r['word'],role=r['role'],locus=r['locus'],i=r['i']) for r in train]
            stock={r['word'] for r in fit}
            law=intervention.fusion.Law(fit,audit)
            pairs,counts=intervention.match_cases(query,view,stock,law.fusion.lengths,law.shared.alphabet,budget)
            scores,identity=intervention.score_pairs(pairs,law,audit,budget)
            assert not matched_pages.intersection(scores)
            matched_pages.update(scores)
            for p,z in scores.items():
                groups[owner[p]].extend(z)
            coverage[str(held)]=counts|dict(match_identity=identity,matched_pages=len(scores))
            checkpoint(dict(view=view,fold=held,groups=len({owner[p] for p in scores}),**counts))
        z=intervention.summarize(groups,1899000+100*i,audit)
        z['groups']=z.pop('pages')
        views[view]=z|dict(pages=len(matched_pages),fitted_slots=len(rows),coverage=coverage,
                           geometry_sha=sha256(encode(geometry)).hexdigest())
    support=all(z['support'] for z in views.values())
    detects=[]
    for name in ('SPELL','MIX'):
        if support and all(z['contrasts'][name+'_minus_BLIND']['passes'] and
                z['contrasts'][name+'_minus_FUSE']['passes'] and z['detectors'][name]['accuracy']>.55
                for z in views.values()):
            detects.append(name)
    localizes=[m for m in detects if all(z['detectors'][m]['inverse'] for z in views.values())]
    status=('UNASSESSABLE' if not support else 'DETECTS_AND_LOCATES' if localizes else
            'DETECTS_ONLY' if detects else 'OPEN')
    return dict(outcome='EDITORIAL_SPACE_'+status,
                decision=dict(status=status,detects=detects,detects_and_locates=localizes),
                views=views,source_policy_counts=policy)


def fixture():
    alphabet=aligned.edit.ALPHABET
    codes='123456789abcdefghijklmnopq'
    common=[c*2 for c in alphabet[:16]]
    for row,split,folds in endpoints.fixture():
        phase=int.from_bytes(sha256(encode(row['locus_id'])).digest()[:2],'big')
        f=alphabet[row['fold']]
        x=alphabet[5+phase%11]
        a=common[(phase//11)%16]
        absent=f+x
        intact=x+f+common[(3*phase//11)%16]
        words=[alphabet[0],alphabet[0],alphabet[1]*3,a,absent,alphabet[1]*3,
               intact,alphabet[0],common[(phase+5)%16],common[(phase+1)%16]]
        units=[['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def qualify():
    intervention.qualify()
    raw=[dict(locus='p.1',page='p',group='g',fold=0,i=j,word=w) for j,w in enumerate(('aa','bb'),1)]
    expected=[dict(run='p.1',page='p',group='g',fold=0,forms={'v':['aa','bb']})]
    assert runs(raw[::-1],'v')==expected


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert p['fitted_slots']>=(5000 if name.startswith('ZL') else 12676)
            assert p['support'] and p['pairs']>=200
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['consecutive noninitial projection','hidden assignment and cut scoring','both full-size invented phases']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
