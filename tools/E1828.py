"""Compare within-word separated sign repeats at equal widths on one line."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, groupby
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1827 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,aligned_scope,bound = earlier.matched,earlier.aligned_scope,earlier.bound
SOURCE,MODES,MARGIN = earlier.SOURCE,earlier.MODES,earlier.MARGIN
OUT = 'results/E1828'
REG = 'data/metadata/E1828_registration.json'
PROTOCOL = 'experiments/E1828_ROLE_SEPARATED_SIGN_REPEAT_PROTOCOL.md'
CODE = 'tools/E1828.py'


def repeats(word,audit):
    if audit:
        return sum(word[i]==word[j] and any(x!=word[i] for x in word[i+1:j])
                   for i,j in combinations(range(len(word)),2) if j-i>=2)
    return sum(comb(n,2) for n in Counter(word).values())-sum(comb(sum(1 for _ in run),2) for _,run in groupby(word))


def paired(final,interior,audit):
    widths = tuple(map(len,final))
    if min(widths)<3:
        return None
    allowed = [z for z in interior if tuple(map(len,z))==widths]
    if not allowed:
        return None
    scores = []
    for j,n in enumerate(widths):
        opportunities = comb(n-1,2)
        x = repeats(final[j],audit)
        y = sum(repeats(z[j],audit) for z in allowed)
        assert 0<=x<=opportunities and 0<=y<=opportunities*len(allowed)
        scores.append((x,y,opportunities))
    return widths,len(allowed),scores


def project(rows,entries,sites,audit,budget):
    lines = {}
    for r in rows:
        l,i,w,role = (r[k] for k in ('locus','i','word','role'))
        if role not in ('LAST','INTERIOR') or i==1 or (sites is not None and (l,i) not in sites):
            continue
        raw = entries[l]
        assert raw['tokens'][i]==w and (i==len(raw['tokens'])-1)==(role=='LAST')
        g,p,end,body = lines.setdefault(l,[r['group'],r['page'],[],[]])
        assert g==r['group'] and p==r['page']
        z = end if role=='LAST' else body
        z.append((i,(w,tuple(raw['units'][i]))))
    pages = {}
    for l,(g,p,end,body) in sorted(lines.items()):
        budget()
        q = pages.setdefault((g,p),dict(lines=0,eligible=0,interior=0,info=[0,0],
             opportunities=[0,0],counts=[[0,0],[0,0]],scores=[[F(0),F(0)],[F(0),F(0)]],geometry=sha256()))
        q['lines'] += 1
        assert len(end)<=1
        if not end:
            continue
        result = paired(end[0][1],[z for _,z in body],audit)
        if result is None:
            continue
        width,n,scores = result
        q['eligible'] += 1
        q['interior'] += n
        q['geometry'].update(encode([l,end[0][0],[i for i,z in body if tuple(map(len,z))==width],width]))
        for j,(x,y,denom) in enumerate(scores):
            q['info'][j] += int(x+y>0)
            q['opportunities'][j] += denom
            q['counts'][j][0] += x
            q['counts'][j][1] += y
            q['scores'][j][0] += F(x,denom)
            q['scores'][j][1] += F(y,n*denom)
    groups = defaultdict(list)
    for (g,p),q in sorted(pages.items()):
        z = q|dict(page=p,geometry=q['geometry'].hexdigest(),scores=[[str(x) for x in s] for s in q['scores']])
        groups[g].append(z)
    return dict(groups)


def summarize(groups,j,seed,audit):
    rates = {}
    eligible=informative=interior=opps=0
    counts = [0,0]
    for g,z in sorted(groups.items()):
        n = sum(q['eligible'] for q in z)
        eligible += n
        informative += sum(q['info'][j] for q in z)
        interior += sum(q['interior'] for q in z)
        opps += sum(q['opportunities'][j] for q in z)
        for k in range(2):
            counts[k] += sum(q['counts'][j][k] for q in z)
        if n:
            rates[g] = [sum(F(q['scores'][j][k]) for q in z)/n for k in range(2)]
    n = len(rates)
    support = n>=20 and eligible>=120 and informative>=50
    out = dict(status='UNASSESSABLE',support=support,groups=n,all_groups=len(groups),lines=eligible,
               informative=informative,interior=interior,final_opportunities=opps,counts=counts)
    if not support:
        return out
    effects = {g:a-b for g,(a,b) in rates.items()}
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
                    range=[bounds['low'],bounds['high']],rates=[float(sum(z)/n) for z in zip(*rates.values(),strict=True)])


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
            groups = project(rs,entries[v],s,audit,budget)
            panels[c] = {m:summarize(groups,k,1828000+4*i+2*j+k,audit) for k,m in enumerate(MODES)}|{'ledger':groups}
        views[v] = panels
        checkpoint(dict(view=v,support={c:{m:z[m]['support'] for m in MODES} for c,z in panels.items()}))
    statuses = {q['STRICT'][m]['status'] for q in views.values() for m in MODES}
    out = 'UNRESOLVED_ROLE_SIGN_REPEAT'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_ROLE_SIGN_REPEAT'
    elif statuses in ({'FINAL_MORE'},{'FINAL_FEWER'}):
        status = next(iter(statuses))
        opposite = 'FINAL_FEWER' if status=='FINAL_MORE' else 'FINAL_MORE'
        conflict = any(q['AGREED'][m]['status']==opposite for q in views.values() for m in MODES)
        out = 'AGREED_ROLE_SIGN_REPEAT_CONFLICT' if conflict else status
    return dict(outcome=out,decision=dict(status=out),views=views,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identity)))


def qualify():
    a,b = ('ababa',('a','b','a','b','a')),('aaaaa',('a','a','a','a','a'))
    c,d = ('xxyxx',('x','y','z','x','x')),('ababa',('a','b','a','b'))
    for audit in (False,True):
        assert repeats(a[0],audit)==4 and repeats(b[0],audit)==0
        assert repeats('xyxyx',audit)==repeats(a[0],audit)
        assert repeats('aabaaa',audit)==6 and repeats('aaaaaa',audit)==0
        assert paired(a,[b,c,d],audit)==((5,5),2,[(4,4,6),(4,2,6)])
        assert paired(a,[d],audit) is None
        assert not summarize({},0,1828000,audit)['support']
        pos = dict(eligible=7,info=[6,6],interior=7,opportunities=[21,21],counts=[[8,3],[8,3]],scores=[['2','1'],['2','1']])
        neg = pos|dict(scores=[['1','2'],['1','2']])
        for item,status in ((pos,'FINAL_MORE'),(neg,'FINAL_FEWER')):
            z = {f'G{i:02}':[item] for i in range(24)}
            assert summarize(z,0,1828000,audit)['status']==status


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        original = row['tokens']
        words = [original[0]]+['dalo']*(len(original)-2)+['dada']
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
    assert len(r['views'])==2 and r['alignment']['agreed_roles']>0 and r['outcome']=='FINAL_MORE'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['contiguous versus separated equality','bijection invariance','strict paired widths',
                'positive and negative directions and support refusal','both full invented phases and finalizers']))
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
