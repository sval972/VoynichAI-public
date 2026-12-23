"""Compare moving whole word bundles versus their constituent piece columns."""

from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import line_bundle_exchange as model
from tools import E1622 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,edits = prior.base,prior.encode,prior.edits
OUT = 'results/E1626'
REG = 'data/metadata/E1626_registration.json'
PROTOCOL = 'experiments/E1626_LINE_BUNDLE_EXCHANGE_PROTOCOL.md'
SOURCE = prior.SOURCE
CHANNELS = ('ALL','ADJACENT')
EVENTS = ('REPEAT','SUBSTITUTION')


def project(rows,audit,budget):
    ledger = []
    for locus,r in sorted(rows.items()):
        budget()
        pieces = []
        for word,ss in zip(r['tokens'],r['spans'],strict=True):
            if audit:
                chunks = tuple(''.join(word[i] for i in range(s['start'],s['end'])) for s in ss)
            else:
                chunks = tuple(word[s['start']:s['end']] for s in ss)
            assert ''.join(chunks)==word
            pieces.append(chunks)
        values = model.measure(pieces,audit)
        for cell in values.values():
            for law in ('bundle','split'):
                cell[law] = list(map(str,cell[law]))
        ledger.append({k:r[k] for k in ('group','page','fold','identity')} |
                      dict(locus=locus,words=len(pieces),tail_sha256=edits.sha256(encode(r['tokens'])).hexdigest(),
                           spans_sha256=edits.sha256(encode(r['spans'])).hexdigest(),metrics=values))
    return ledger


def score(ledger,channel,event,seed,limits,audit):
    per_group = defaultdict(list)
    j = EVENTS.index(event)
    for r in ledger:
        m = r['metrics'][channel]
        if m['pairs']:
            per_group[r['group']].append((m['pairs'],m['observed'][j],Fraction(m['bundle'][j]),
                                           Fraction(m['split'][j]),m['mobile'][j]))
    summary = {}
    for g,rs in sorted(per_group.items()):
        n,obs,b,s,m = map(sum,zip(*rs,strict=True))
        summary[g] = dict(pairs=n,native=obs,bundle=str(b),split=str(s),mobile=m)
    total = sum(r['mobile'] for r in summary.values())
    breadth = sum(r['mobile']>0 for r in summary.values())
    support = dict(pairs=sum(r['pairs'] for r in summary.values()),groups=len(summary),mobile=total,
                   mobile_groups=breadth,passes=total>=limits[0] and breadth>=limits[1])
    result = dict(support=support,groups=summary)
    if not support['passes']:
        return result
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for a,b in (('bundle','split'),('native','bundle')):
        rows = [dict(group=g,glyphs=r['pairs'],gain_bits=float(1000*(Fraction(r[a])-Fraction(r[b]))))
                for g,r in summary.items()]
        c = boot(rows,seed)
        c['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in rows)
        comparisons[a+'_'+b] = c
    return result | dict(comparisons=comparisons)


def classify(views,channel,event):
    cells = [d['analysis'][channel][event] for d in views.values()]
    if not all(c['support']['passes'] for c in cells):
        return 'UNASSESSABLE_BUNDLE_SUPPORT'
    stats = [c['comparisons']['bundle_split']['summary'] for c in cells]
    if all(s['mean']>2 and s['low']>1e-10 for s in stats):
        return 'BUNDLING_INCREASES_EVENT'
    if all(s['mean']<-2 and s['high']<-1e-10 for s in stats):
        return 'BUNDLING_DECREASES_EVENT'
    return 'UNRESOLVED_BUNDLE_CONTRAST'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=((100,15),(60,12))):
    entries,policy = prior.read_records(raw,split,folds,audit,budget,owned)
    views = {}
    for v,rows in entries.items():
        ledger = project(rows,audit,budget)
        views[v] = dict(lines=ledger,analysis={})
    for index,(v,d) in enumerate(views.items()):
        for i,ch in enumerate(CHANNELS):
            d['analysis'][ch] = {}
            for j,event in enumerate(EVENTS):
                d['analysis'][ch][event] = score(d['lines'],ch,event,1626000+100*index+10*i+j,limits[i],audit)
            checkpoint(dict(stage='LINE_BUNDLE_CHANNEL',view=v,channel=ch,
                            support={e:r['support'] for e,r in d['analysis'][ch].items()}))
    decisions = {ch:{e:classify(views,ch,e) for e in EVENTS} for ch in CHANNELS}
    return dict(outcome='LINE_BUNDLE_EXCHANGE_DECISIONS',decisions=decisions,views=views,source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        words = ['z','qq','aa','aa','bb','rr']
        units = [['A'+'12345'['zqabr'.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(us)] for us in units]
        rows.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        x = [('a','a'),('a','a'),('b','b')]
        ids = list(permutations(range(len(x))))
        joint,split = model.pair_laws(x,x,True)
        assert joint==(Fraction(1,3),0) and split==(Fraction(1,9),Fraction(4,9))
        assert (joint,split)==model.pair_laws(x,x,True,True)
        for name,law in [('joint',joint),('split',split)]:
            scores = []
            for a,b in product(ids,repeat=2):
                second = a if name=='joint' else b
                left,right = x[a[0]][0]+x[second[0]][1],x[a[1]][0]+x[second[1]][1]
                scores.append(model.distance(left,right,True))
            assert tuple(Fraction(scores.count(i),len(scores)) for i in range(2))==law
        raw,sp,folds = fixture()
        p = folder+'/invented.jsonl.gz'
        with (ROOT/p).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(p,base.sha(p),True),sp,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert r['decisions']['ALL']['REPEAT']=='BUNDLING_INCREASES_EVENT'
            assert r['decisions']['ALL']['SUBSTITUTION']=='BUNDLING_DECREASES_EVENT'
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,sp,folds,False,noop,noop,True,((10000,15),(10000,12)))
        assert set(refused['decisions']['ALL'].values())=={'UNASSESSABLE_BUNDLE_SUPPORT'}
        checks = dict(status='PASS',source_payload_reads=0,exhaustive_column_permutations=True,
                      exact_joint_and_split_events=True,all_pairs_bundle_invariant=True,
                      gzip_json_lines=True,support_refusal=True,complete_candidate=True,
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
    for path in (REG,PROTOCOL,'tools/E1626.py','src/statistics/line_bundle_exchange.py'):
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
