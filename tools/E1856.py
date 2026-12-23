"""Test actual final-to-opening novelty coupling at fixed page stocks."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1851 as marked, E1855 as coupling

base,encode,edges = marked.base,marked.encode,marked.edges
SOURCE,CATEGORIES = marked.SOURCE,marked.CATEGORIES
OUT = 'results/E1856'
REG = 'data/metadata/E1856_registration.json'
PROTOCOL = 'experiments/E1856_CROSS_LINE_OPENING_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1856.py'
OPENINGS = ('FIRST','SECOND')


def endpoint(row,index,probability):
    w,u = row['tokens'][index],row['units'][index]
    return (len(w),len(u)),probability(w,row['fold'])


def page_cells(p,records,probability,which,category,audit):
    left = defaultdict(list)
    retained = []
    for a,b,c in p['edges']:
        if c!=category:
            continue
        x,q = endpoint(records[a],-1,probability)
        y,r = endpoint(records[b],which,probability)
        left[x].append(q)
        retained.append((x,q,y,r))
    center = {w:fsum(z)/len(z) for w,z in left.items()}
    cells = defaultdict(list)
    for x,q,y,r in retained:
        cells[y].append((q-center[x],r))
    tally = Counter(links=len(retained),cells=len(cells))
    out = []
    for width,z in sorted(cells.items()):
        left_values,right_values = zip(*z,strict=True)
        if len(z)<2:
            tally['singleton'] += 1
            continue
        if min(max(left_values)-min(left_values),max(right_values)-min(right_values))<=1e-12:
            tally['constant'] += 1
            continue
        c,l,r = coupling.covariance(z,audit)
        out.append(dict(n=len(z),width=width,score=c,final=l,body=r))
    return out,tally


def summarize(groups,category,seed,audit):
    z = coupling.summarize(groups,seed,audit)
    n,c,k = (z[x] for x in ('groups','informative_cells','informative_lines'))
    support = (n>=15 and c>=35 and k>=90) if category=='ORDINARY' else (n>=8 and c>=12 and k>=25)
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(z['mean'],*z['deletion'])>.005 and z['range'][0]>0:
            status = 'POSITIVE'
        elif max(z['mean'],*z['deletion'])<-.005 and z['range'][1]<0:
            status = 'NEGATIVE'
    return z|dict(support=support,status=status)


def evaluate(raw,zl,it,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edges.convert.parse_records(raw,split,folds,audit,budget,owned)
    result = {}
    for wi,(v,roster) in enumerate(zip(edges.convert.VIEWS,(zl,it),strict=True)):
        assert owned or sum(r['eligible'] for r in roster)==edges.links.EDGE_COUNTS[v]
        rows = entries[v]
        pages,identity,table = edges.prepare(rows,roster,split,budget)
        probability,sizes = marked.fit(rows,8 if owned else 3000,audit)
        for ci,category in enumerate(CATEGORIES):
            for oi,kind in enumerate(OPENINGS):
                groups = defaultdict(list)
                tally = Counter()
                for page,p in sorted(pages.items()):
                    budget()
                    a,b = page_cells(p,rows,probability,oi,category,audit)
                    tally.update(b)
                    if a:
                        groups[p['group']].extend(z|dict(page=page) for z in a)
                value = summarize(groups,category,1856000+4*wi+2*ci+oi,audit)
                label = v+'_'+category+'_'+kind
                result[label] = value|dict(coverage=dict(tally),fitting_words=sizes,
                    identity_sha=sha256(encode(identity)).hexdigest(),
                    edge_dispositions=dict(Counter(x['disposition'] for x in table.values())))
                checkpoint(dict(view=label,groups=value['groups'],support=value['support']))
    states = {z['status'] for v,z in result.items() if v.endswith('ORDINARY_FIRST')}
    status = 'UNASSESSABLE' if 'UNASSESSABLE' in states else 'OPEN'
    if len(states)==1:
        status = next(iter(states))
    outcome = 'CROSS_LINE_OPENING_NOVELTY_'+status
    return dict(outcome=outcome,decision=dict(status=outcome),views=result,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        def line(x,y):
            return dict(tokens=[x,'body',y],units=[x,'body',y],fold=0)
        rows = dict(a=line('aaaa','aaaa'),b=line('aaaa','bbbb'),c=line('bbbb','aaaa'),d=line('aaaa','bbbb'))
        p = dict(edges=[('a','b','ORDINARY'),('b','c','ORDINARY'),('c','d','MARKED')])
        q = lambda w,_:dict(aaaa=.25,bbbb=.75,body=.5)[w]
        z,coverage = page_cells(p,rows,q,0,'ORDINARY',audit)
        assert len(z)==1 and z[0]['score']==.0625 and coverage['links']==2
        z,_ = page_cells(p,rows,q,1,'ORDINARY',audit)
        assert not z
        for sign,want in ((1,'POSITIVE'),(-1,'NEGATIVE')):
            x = dict(n=3,score=sign*.03,final=.02,body=.2)
            groups = {str(j):[x]*3 for j in range(16)}
            assert summarize(groups,'ORDINARY',1856000,audit)['status']==want


def fixture():
    inputs,split,folds = marked.fixture()
    originals = [json.loads(line) for line in inputs[0].splitlines()]
    rows = []
    rosters = {v:[] for v in edges.convert.VIEWS}
    for r in originals:
        if not r['locus_id'].endswith('.1'):
            continue
        group,view = r['folio_group'],r['source']+'_EVA'
        page = group+'r'
        pairs = [('aaaa','aaaa'),('aaaa','bbbb'),('bbbb','aaaa'),('aaaa','aaaa'),
                 ('cccc','bbbb'),('bbbb','cccc'),('aaaa','aaaa')]
        for i,(first,last) in enumerate(pairs,1):
            words = [first,'dddd',last]
            units = [['A'+str('abcd'.index(c)+1) for c in w] for w in words]
            spans = [[dict(start=j,end=j+1,code=c,rule_line=1) for j,c in enumerate(w)] for w in units]
            locus = f'{page}.{i}'
            rows.append(r|dict(locus_id=locus,tokens=words,units=units,spans=spans))
            reason = None if i in (1,2,4,5) else 'paragraph_boundary' if i<7 else 'no_eligible_consecutive_next'
            rosters[view].append(dict(locus=locus,next_locus=f'{page}.{i+1}' if i<7 else None,
                page=page,group=group,eligible=reason is None,reason=reason))
    return (b''.join(map(encode,rows)),*(encode(rosters[v]) for v in edges.convert.VIEWS)),split,folds



def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,edges.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for j,(path,h) in enumerate(sources.items()):
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='DERIVED_TRAIN')))
                journal.flush()
                consumed.append(path)
                inputs.append(edges.links.read_archive(path,h,j==0))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,split,folds,audit,budget,checkpoint,owned)
        budget()
        return edges.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    inputs,split,folds = fixture()
    sources = {}
    for j,raw in enumerate(inputs):
        path = f'{out}/invented_{j}.json.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
        sources[path] = base.sha(path)
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['views'])==8 and all(z['coverage']['links'] for z in r['views'].values())
    assert any(z['groups'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['opening indexing and category preservation','exact covariance reference',
                'held support and opposing controls','both full invented phases']))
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
    role = edges.frame.prior.previous
    print(json.dumps(run_once(SOURCE,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],OUT,audit,freeze)))


if __name__=='__main__':
    main()
