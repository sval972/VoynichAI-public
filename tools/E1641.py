"""Test same-line count agreement conditional on an exact page palette."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import gzip
import json
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1633 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.working_set, prior.finalize
SOURCE, SIGNS = prior.SOURCE, prior.prior.SIGNS
OUT = 'results/E1641'
REG = 'data/metadata/E1641_registration.json'
PROTOCOL = 'experiments/E1641_RUN_COUNT_LINE_RETENTION_PROTOCOL.md'


def choose_two(n):
    return n*(n-1)//2


def agreement(values,lines,audit):
    if audit:
        return sum(sum(values[a]==values[b] for a,b in combinations(line,2)) for line in lines)
    return sum(choose_two(n) for line in lines for n in Counter(values[j] for j in line).values())


def cell_stats(key,rows,audit):
    raw = [r['raw_count'] for r in rows]
    n = len(raw)
    palette = Counter(raw)
    lines = defaultdict(list)
    for i,r in enumerate(rows):
        lines[r['locus']].append(i)
    assert all(len({rows[i]['position'] for i in members})==len(members) for members in lines.values())
    pairs = sum(choose_two(len(m)) for m in lines.values())
    matched = agreement(raw,lines.values(),audit)
    p = Fraction(sum(choose_two(v) for v in palette.values()),choose_two(n)) if n>1 else None
    mobile = pairs>0 and p is not None and 0<p<1
    return dict(page=key[0],shape=key[1],shell_sha256=edits.word_hash(key[2]),group=rows[0]['group'],
                event_slots=[[r['locus'],r['position'],r['offset']] for r in rows],palette=dict(sorted(palette.items())),
                raw_counts=raw,lines=list(lines.values()),pairs=pairs,observed=matched,
                probability=str(p) if p is not None else None,mobile=mobile)


def prepare(rows,audit):
    cells = defaultdict(list)
    for r in rows:
        cells[r['page'],r['shape'],r['shell']].append(r)
    output = []
    for key,items in sorted(cells.items()):
        assert len({r['group'] for r in items})==1
        output.append(cell_stats(key,items,audit))
    return output


def shuffled(raw,rng,audit):
    values = raw.copy()
    if audit:
        for i in range(len(values)-1,0,-1):
            j = rng.randrange(i+1)
            values[i],values[j] = values[j],values[i]
    else:
        rng.shuffle(values)
    return values


def analyze(cells,seed,audit,budget,draws):
    active = [c for c in cells if c['mobile']]
    groups = defaultdict(lambda:[0,0,Fraction()])
    for c in active:
        n = groups[c['group']]
        n[0] += c['pairs']
        n[1] += c['observed']
        n[2] += Fraction(c['probability'])*c['pairs']
    facts = []
    for g,(n,obs,exp) in sorted(groups.items()):
        facts.append(dict(group=g,pairs=n,observed=obs,expected=str(exp),residual_exact=str((obs-exp)/n)))
    fn = base.reference_bootstrap if audit else base.bootstrap
    boot = fn([dict(group=f['group'],glyphs=1,gain_bits=float(Fraction(f['residual_exact']))) for f in facts],seed+100)
    boot['summary']['negative_groups'] = sum(Fraction(f['residual_exact'])<0 for f in facts)
    exact = sum(Fraction(obs,n) for n,obs,_ in groups.values())/len(groups)
    rng = random.Random(seed)
    references = []
    for _ in range(draws):
        budget()
        matches = Counter()
        digest = sha256()
        for c in active:
            values = shuffled(c['raw_counts'],rng,audit)
            digest.update(encode((c['page'],c['shell_sha256'],c['shape'],values)))
            matches[c['group']] += agreement(values,c['lines'],audit)
        rate = sum(Fraction(matches[g],n) for g,(n,_,_) in groups.items())/len(groups)
        references.append(dict(rate_exact=str(rate),sha256=digest.hexdigest()))
    return dict(groups=facts,bootstrap=boot,observed_exact=str(exact),references=references,
                upper=sum(Fraction(r['rate_exact'])>=exact for r in references),
                lower=sum(Fraction(r['rate_exact'])<=exact for r in references))


def decision(outcomes):
    summaries = [a['bootstrap']['summary'] for a in outcomes]
    if all(s['mean']>.05 and s['low']>1e-10 and a['upper']==0 for s,a in zip(summaries,outcomes,strict=True)):
        return 'SAME_LINE_COUNT_RETENTION'
    if all(s['mean']<-.05 and s['high']<-1e-10 and a['lower']==0 for s,a in zip(summaries,outcomes,strict=True)):
        return 'SAME_LINE_COUNT_ALTERNATION'
    if all(s['low']>-.05 and s['high']<.05 for s in summaries):
        return 'SMALL_SAME_LINE_COUNT_EFFECT'
    return 'UNRESOLVED_SAME_LINE_COUNT_EFFECT'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(40,12,10),draws=199):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for v in edits.VIEWS:
        rows,identities = prior.project(entries[v],audit,budget)
        views[v] = dict(lines=identities,signs={})
        for s in SIGNS:
            budget()
            cells = prepare(rows[s],audit)
            mobile = [c for c in cells if c['mobile']]
            n,m,g = sum(c['pairs'] for c in mobile),len(mobile),len({c['group'] for c in mobile})
            support = dict(events=len(rows[s]),pairs=sum(c['pairs'] for c in cells),cells=len(cells),
                           mobile_pairs=n,mobile_cells=m,mobile_groups=g,
                           passes=n>=limits[0] and m>=limits[1] and g>=limits[2])
            views[v]['signs'][s] = dict(support=support,cells=cells)
    checkpoint(dict(stage='RUN_COUNT_LINE_SUPPORT',
                    support={v:{s:d['support'] for s,d in view['signs'].items()} for v,view in views.items()}))
    decisions = {}
    for j,s in enumerate(SIGNS):
        records = [view['signs'][s] for view in views.values()]
        if not all(d['support']['passes'] for d in records):
            decisions[s] = 'UNASSESSABLE_LINE_COUNT_SUPPORT'
            continue
        for i,d in enumerate(records):
            d['analysis'] = analyze(d['cells'],1641000+10*i+j,audit,budget,draws)
        decisions[s] = decision([d['analysis'] for d in records])
    return dict(outcome='LINE_COUNT_PALETTE_DECISIONS',decisions=decisions,views=views,source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.prior.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        n = 1 if r['locus_id'].endswith('.1') else 2
        i,e = 'a'+'i'*n+'a','a'+'e'*n+'a'
        words = ['z','z',i,i,e,e,'z']
        codes = {c:'A'+str(k) for k,c in enumerate('zaie',1)}
        units = [[codes[c] for c in w] for w in words]
        spans = [[dict(start=k,end=k+1,code=u,rule_line=1) for k,u in enumerate(us)] for us in units]
        rows.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        raw_counts = [1,1,2,2,2]
        lines = [[0,1],[2,3],[4]]
        variants = set(permutations(raw_counts))
        reference = [agreement(v,lines,True) for v in variants]
        assert Fraction(sum(reference),len(reference))==Fraction(4,5)
        assert agreement(raw_counts,lines,False)==agreement(raw_counts,lines,True)==2
        assert agreement(range(5),lines,False)==0
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1,1),19)
            for v in r['views'].values():
                for a in v['signs'].values():
                    assert a['support']['passes'] and a['analysis']['observed_exact']=='1'
                    assert a['analysis']['bootstrap']['summary']['mean']>0
                    assert a['analysis']['lower']==19
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert set(refused['decisions'].values())=={'UNASSESSABLE_LINE_COUNT_SUPPORT'}
        checks = dict(status='PASS',source_payload_reads=0,exhaustive_palette_exact_mean=True,
                      independent_pair_count_and_shuffles=True,exact_tie_and_immobility=True,
                      support_refusal=True,gzip_json_lines=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1641.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
