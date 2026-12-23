"""Check whether complete recorded alternatives restore familiar pieces."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1857 as fusion, E1640 as gaps

base,page,edits,aligned,encode = fusion.base,fusion.page,fusion.edits,fusion.aligned,fusion.encode
SOURCE = fusion.SOURCE
OUT = 'results/E1858'
REG = 'data/metadata/E1858_registration.json'
PROTOCOL = 'experiments/E1858_RECORDED_FUSION_REALIZATION_PROTOCOL.md'
CODE = 'tools/E1858.py'
SOURCES = ('CROSS_STRICT','ZL_JOIN','ZL_SPLIT')


def indexed(words):
    cuts = {0:0}
    end = 0
    for i,w in enumerate(words,1):
        end += len(w)
        cuts[end] = i
    return len(words[0]),''.join(words[1:]),tuple(words),cuts


def compatible(a,b):
    return a[:2]==b[:2]


def restore(target,alternative,start,end,stock,audit):
    if not compatible(target,alternative):
        return False
    _,_,words,positions = alternative
    if audit:
        bounds = [i for i in sorted(positions) if start<=i<=end]
        if not bounds or bounds[0]!=start or bounds[-1]!=end or len(bounds) not in (3,4):
            return False
        pieces = [alternative[1][a-target[0]:b-target[0]] for a,b in zip(bounds,bounds[1:])]
    else:
        if start not in positions or end not in positions:
            return False
        a,b = positions[start],positions[end]
        if b-a not in (2,3):
            return False
        pieces = words[a:b]
    assert ''.join(pieces)==target[1][start-target[0]:end-target[0]]
    return all(p in stock for p in pieces)


def choices(target,other,joined,split_records,allowed):
    result = {}
    for label,records in zip(SOURCES,(other,joined,split_records),strict=True):
        for l,(identity,words) in records.items():
            if l not in target or (label!='CROSS_STRICT' and l not in allowed):
                continue
            a = target[l]
            assert (a['group'],a['fold'],a['page'])==identity
            result.setdefault(l,{})[label] = indexed(words)
    return result


def matched_summary(strata,seed,audit):
    groups = defaultdict(list)
    successes = [0,0]
    for (g,widths),a in sorted(strata.items()):
        n = [c.total() for c in a]
        w = min(n)
        if not w:
            continue
        hits = [c[1] for c in a]
        successes = [i+j for i,j in zip(successes,hits,strict=True)]
        effect = F(hits[1],n[1])-F(hits[0],n[0])
        groups[g].append((w,effect,widths,n,hits))
    m = sum(w for z in groups.values() for w,*_ in z)
    support = len(groups)>=15 and m>=80 and min(successes)>=10
    out = dict(groups=len(groups),weight=m,realized_body_final=successes,support=support,status='UNASSESSABLE')
    if len(groups)<2:
        return out
    rates = {g:sum(w*v for w,v,*_ in z)/sum(w for w,*_ in z) for g,z in groups.items()}
    stats = fusion.earlier.statistics(rates,seed,audit)
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(stats['mean'],*stats['deletion'])>.05 and stats['range'][0]>0:
            status = 'POSITIVE'
        elif max(stats['mean'],*stats['deletion'])<-.05 and stats['range'][1]<0:
            status = 'NEGATIVE'
    return out|stats|dict(status=status)


def summarize(groups,seed,audit):
    counts = sum(groups.values(),Counter())
    n = counts['all']
    support = len(groups)>=20 and n>=150
    out = dict(groups=len(groups),novel_finals=n,support=support,counts=dict(counts),
               narrow=False,ledger={g:dict(z) for g,z in groups.items()})
    if len(groups)<2:
        return out
    p = F(counts['realized'],n)
    rates = {g:F(z['realized'],z['all']) for g,z in groups.items()}
    stats = fusion.earlier.statistics(rates,seed,audit)
    narrow = support and max(float(p),stats['mean'],*stats['deletion'],*stats['range'])<.2
    q = float(F(counts['realized'],counts['available_and_arbitrary'])) if counts['available_and_arbitrary'] else None
    return out|stats|dict(occurrence=float(p),conditional=q,narrow=narrow)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (joined,separated),other_policy = gaps.parse(raw,split,folds,budget,owned)
    assert policy==other_policy
    verified,_ = gaps.project(joined,separated,audit,budget)
    allowed = {r['locus'] for r in verified if r['status']=='VARIABLE_TAIL' and not r['first_boundaries_differ']}
    def uncertain(records):
        return {l:((r['folio_group'],r['fold'],l.rsplit('.',1)[0]),w) for l,(r,w) in records.items()}
    views = {}
    for vi,(v,rows) in enumerate(entries.items()):
        other = next(r for k,r in entries.items() if k!=v)
        cross = {l:((r['group'],r['fold'],r['page']),r['tokens']) for l,r in other.items()}
        alternatives = choices(rows,cross,uncertain(joined),uncertain(separated),allowed)
        groups = defaultdict(Counter)
        match = defaultdict(lambda:[Counter(),Counter()])
        coverage = {}
        for held in sorted({r['fold'] for r in rows.values()}):
            budget()
            stock = {w for r in rows.values() if r['fold']!=held for w in r['tokens']}
            tokens_seen = Counter()
            arbitrary = {}
            for l,r in sorted(rows.items()):
                if r['fold']!=held:
                    continue
                group = r['group']
                words = r['tokens']
                target = indexed(words)
                available = {k:z for k,z in alternatives.get(l,{}).items() if compatible(target,z)}
                start = len(words[0])
                for i,w in enumerate(words[1:],1):
                    a,b = start,start+len(w)
                    start = b
                    if w in stock:
                        continue
                    if w not in arbitrary:
                        arbitrary[w] = any(fusion.partitions(w,stock,audit))
                    ok = arbitrary[w]
                    final = int(i==len(words)-1)
                    restored = [k for k,z in available.items() if ok and restore(target,z,a,b,stock,audit)]
                    if final:
                        z = groups[group]
                        z['all'] += 1
                        z['arbitrary'] += int(ok)
                        z['available'] += int(bool(available))
                        z['available_and_arbitrary'] += int(bool(available) and ok)
                        z['realized'] += int(bool(restored))
                        for label in available:
                            z[label+'_available'] += 1
                        for label in restored:
                            z[label+'_realized'] += 1
                    if ok and available:
                        width = len(w),len(r['units'][i])
                        match[group,width][final][int(bool(restored))] += 1
                    tokens_seen['novel'] += 1
                    tokens_seen['final'] += final
            coverage[str(held)] = dict(tokens_seen)
            checkpoint(dict(view=v,fold=held,**tokens_seen))
        seed = 1858000+2*vi
        views[v] = dict(capacity=summarize(groups,seed,audit),placement=matched_summary(match,seed+1,audit),
                        coverage=coverage)
    state = 'DOCUMENTED_FUSION_NARROW' if all(z['capacity']['narrow'] for z in views.values()) else 'DOCUMENTED_FUSION_OPEN'
    return dict(outcome=state,decision=dict(status=state),views=views,eligible_uncertain_loci=len(allowed),
                source_policy_counts=policy)


def qualify():
    target = indexed(('xyz','re','dalo'))
    alt = indexed(('abc','re','d','al','o'))
    shifted = indexed(('abc','red','al','o'))
    different = indexed(('abc','re','d','el','o'))
    for audit in (False,True):
        stock = {'d','al','o'}
        assert restore(target,alt,5,9,stock,audit)
        assert not restore(target,shifted,5,9,stock,audit)
        assert not restore(target,different,5,9,stock,audit)
        assert not restore(target,alt,5,9,stock-{'o'},audit)
        for q,status in ((1,'POSITIVE'),(-1,'NEGATIVE')):
            a = [Counter({0:8,1:2}),Counter({0:2,1:8})][::q]
            assert matched_summary({(str(i),(4,4)):a for i in range(16)},1858000,audit)['status']==status


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in fusion.fixture():
        yield row,split,folds
        if row['view']!='ZL|strict-v1':
            continue
        words = list(row['tokens'])
        yield row|dict(view=gaps.POLICIES[0]),split,folds
        words[-1:] = [words[-1][:-1],words[-1][-1:]]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(view=gaps.POLICIES[1],tokens=words,units=units,spans=spans),split,folds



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
        assert len(r['views'])==2 and any(p['capacity']['counts'].get('realized',0) for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['outer and inner tail cut checks','literal alternative refusal and stock membership','signed matched controls','both complete invented phases']))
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
