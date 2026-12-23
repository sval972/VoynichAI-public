"""Test a necessary distance invariant of reversible positional recoding."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1824 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,aligned_scope,bound = earlier.matched,earlier.aligned_scope,earlier.bound
SOURCE,MODES = earlier.SOURCE,earlier.MODES
OUT = 'results/E1827'
REG = 'data/metadata/E1827_registration.json'
PROTOCOL = 'experiments/E1827_POSITIONAL_BIJECTION_PROTOCOL.md'
CODE = 'tools/E1827.py'
MARGIN = F(1,50)


def partition(a,b):
    assert len(a)==len(b)>0
    rest = sum(x!=y for x,y in zip(a[:-1],b[:-1],strict=True))
    return rest,int(a[-1]!=b[-1])


def interior(a,b,audit):
    n = a.total()*b.total()
    length = len(next(iter(a)))
    if audit:
        equal = sum(i*b.get(x,0) for x,i in a.items())
        margins = []
        for j in range(length):
            left,right = Counter(),Counter()
            for w,k in a.items():
                left[w[j]] += k
            for w,k in b.items():
                right[w[j]] += k
            margins.append(n-sum(k*right[c] for c,k in left.items()))
        other,last,unequal = sum(margins[:-1]),margins[-1],n-equal
    else:
        other=last=unequal=0
        for (x,i),(y,j) in product(a.items(),b.items()):
            u,v = partition(x,y)
            mass = i*j
            other += u*mass
            last += v*mass
            unequal += int(u+v>0)*mass
    return n,other,last,unequal


def collect(lines,audit):
    eligible=final_unequal=body_unequal=body_pairs=0
    totals = [F(0)]*4
    widths = Counter()
    geometry = sha256()
    endings = sorted((l,q['LAST']) for l,q in lines.items() if 'LAST' in q)
    for (l,(w,a)),(r,(z,b)) in combinations(endings,2):
        if w!=z:
            continue
        m,n = lines[l]['INTERIOR'].get(w),lines[r]['INTERIOR'].get(w)
        if not m or not n:
            continue
        s,t = partition(a,b)
        k,u,v,x = interior(m,n,audit)
        length = len(a)
        parts = F(s,length),F(t,length),F(u,k*length),F(v,k*length)
        for j,h in enumerate(parts):
            totals[j] += h
        final_unequal += int(s+t>0)
        body_unequal += x
        body_pairs += k
        eligible += 1
        widths[w] += 1
        geometry.update(encode([l,r,w,k]))
    return dict(eligible=eligible,final_unequal=final_unequal,body_unequal=body_unequal,body_pairs=body_pairs,
                totals=list(map(str,totals)),widths=sorted(widths.items()),geometry_sha=geometry.hexdigest())


def project(rows,entries,sites,mode,audit,budget):
    pages = defaultdict(dict)
    groups = {}
    for r in rows:
        l,i,p,w,role = (r[k] for k in ('locus','i','page','word','role'))
        if role not in ('LAST','INTERIOR') or i==1 or (sites is not None and (l,i) not in sites):
            continue
        raw = entries[l]
        assert raw['tokens'][i]==w
        assert (i==len(raw['tokens'])-1)==(role=='LAST')
        grouped = tuple(raw['units'][i])
        widths = len(w),len(grouped)
        assert min(widths)>0
        units = w if mode=='EVA' else grouped
        assert groups.setdefault(p,r['group'])==r['group']
        bag = pages[p].setdefault(l,{'INTERIOR':defaultdict(Counter)})
        if role=='LAST':
            assert 'LAST' not in bag
            bag['LAST'] = widths,units
        else:
            bag['INTERIOR'][widths][units] += 1
    summary = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        summary[groups[p]].append(dict(page=p,lines=len(lines),**collect(lines,audit)))
    return dict(summary)


def summarize(groups,seed,audit):
    rates = {}
    pairs=last_different=body_different=body_pairs=0
    for g,z in sorted(groups.items()):
        n,x,y,k = (sum(r[c] for r in z) for c in ('eligible','final_unequal','body_unequal','body_pairs'))
        pairs += n
        last_different += x
        body_different += y
        body_pairs += k
        if n:
            rates[g] = [sum(F(r['totals'][j]) for r in z)/n for j in range(4)]
    n = len(rates)
    support = n>=20 and pairs>=250 and min(last_different,body_different)>=50
    out = dict(status='UNASSESSABLE',support=support,groups=n,all_groups=len(groups),line_pairs=pairs,
               nonidentical=[last_different,body_different],interior_pairs=body_pairs,ledger=groups)
    if not support:
        return out
    effects = {g:s+t-u-v for g,(s,t,u,v) in rates.items()}
    total = sum(effects.values())
    mean = total/n
    leave = [(total-x)/(n-1) for x in effects.values()]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    bounds = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in effects.items()],seed)['summary']
    status = 'OPEN'
    if min(mean,*leave)>MARGIN and bounds['low']>0:
        status = 'FINAL_MORE'
    elif max(mean,*leave)<-MARGIN and bounds['high']<0:
        status = 'FINAL_FEWER'
    return out|dict(status=status,gap=float(mean),deletion=[float(min(leave)),float(max(leave))],
                    range=[bounds['low'],bounds['high']],parts=[float(sum(z)/n) for z in zip(*rates.values(),strict=True)])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    sites,identity = aligned_scope.match_slots(rows,lineage)
    views = {}
    for i,(v,rs) in enumerate(rows.items()):
        panels = {}
        for j,(c,s) in enumerate((('AGREED',sites[v]),('STRICT',None))):
            panels[c] = {m:summarize(project(rs,entries[v],s,m,audit,budget),1827000+4*i+2*j+k,audit)
                         for k,m in enumerate(MODES)}
        views[v] = panels
        checkpoint(dict(view=v,support={c:{m:q['support'] for m,q in z.items()} for c,z in panels.items()}))
    statuses = {p['status'] for q in views.values() for z in q.values() for p in z.values()}
    out = 'UNRESOLVED_POSITIONAL_BIJECTION'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_POSITIONAL_BIJECTION'
    elif statuses in ({'FINAL_MORE'},{'FINAL_FEWER'}):
        out = next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identity)))


def qualify():
    w,z = (2,2),(2,1)
    left = Counter(aa=2,ab=1)
    right = Counter(aa=1,ba=2)
    lines = {'a':{'LAST':(w,'aa'),'INTERIOR':{w:left}},'b':{'LAST':(w,'ab'),'INTERIOR':{w:right}},
             'c':{'LAST':(z,'ab'),'INTERIOR':{w:right}},'d':{'LAST':(w,'ab'),'INTERIOR':{z:right}}}
    def mapped(word):
        return ''.join(('xy' if i==0 else 'yx')['ab'.index(x)] for i,x in enumerate(word))
    assert partition('aa','ab')==partition(mapped('aa'),mapped('ab'))==(0,1)
    for audit in (False,True):
        assert interior(left,right,audit)==(9,6,3,7)
        assert interior(Counter({mapped(s):n for s,n in left.items()}),
                        Counter({mapped(s):n for s,n in right.items()}),audit)==(9,6,3,7)
        row = collect(lines,audit)
        assert row['eligible']==1 and row['totals']==['0','1/2','1/3','1/6']
        positive = dict(eligible=15,final_unequal=15,body_unequal=15,body_pairs=15,totals=['8','0','3','0'])
        negative = positive|dict(totals=['3','0','8','0'])
        for item,outcome in ((positive,'FINAL_MORE'),(negative,'FINAL_FEWER')):
            groups = {f'G{i:02}':[item] for i in range(24)}
            assert summarize(groups,1827000,audit)['status']==outcome


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        word = ('dalo','delo','dolo')[((row['source_line_start']-1)//45)%3]
        original = row['tokens']
        words = [original[0]]+[word]*(len(original)-2)+['dalo']
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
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
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['views'])==2 and r['alignment']['agreed_roles']>0
    assert all(p['line_pairs']>0 for q in r['views'].values() for z in q.values() for p in z.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['per-index bijection invariance','exact Hamming counts and width refusal','strict aligned and separate cohorts',
                'both support-qualified directions','both full invented phases and finalizers']))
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
