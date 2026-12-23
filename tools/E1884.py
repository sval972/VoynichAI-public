"""Test interior ordering while preserving two signs at each end."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1874 as orientation, E1876 as cut

base,page,edits,aligned,encode = orientation.base,orientation.page,orientation.edits,orientation.aligned,orientation.encode
spelling,effects,fused = orientation.spelling,orientation.effects,orientation.fused
SOURCE = orientation.SOURCE
OUT = 'results/E1884'
REG = 'data/metadata/E1884_registration.json'
PROTOCOL = 'experiments/E1884_FIXED_OUTER_INTERIOR_ORDER_PROTOCOL.md'
CODE = 'tools/E1884.py'
LAWS = ('CHANCE','BASE','NORMAL','SWAP','POOL')
CONTRASTS = ((2,1),(2,3),(2,0),(2,4),(1,0),(3,0),(4,0))
fixture = orientation.fixture


def foil(row,known):
    w = row['word']
    if len(w)<6:
        return 'too_short',None
    swaps = {w[:j]+w[j+1]+w[j]+w[j+2:] for j in range(2,len(w)-3) if w[j]!=w[j+1]}
    if not swaps:
        return 'no_unequal_pair',None
    eligible = swaps-known
    if not eligible:
        return 'all_foils_attested',None
    chosen = min(eligible,key=lambda x:(sha256(encode([row['locus'],row['i'],x])).digest(),x))
    assert w[:2]==chosen[:2] and w[-2:]==chosen[-2:] and Counter(w)==Counter(chosen)
    return 'matched',chosen


def evaluate_view(lines,audit,budget,checkpoint,view,seed):
    rows = spelling.project(lines,audit,budget)
    all_words = {w for z in lines.values() for w in z['tokens']}
    groups,training = defaultdict(list),{}
    coverage = Counter()
    identity = sha256()
    for held in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=held]
        test = [r for r in rows if r['fold']==held and r['novel'] and r['role']!=2]
        assert not ({r['group'] for r in train}&{r['group'] for r in test})
        tuning = orientation.tune(train,audit,budget)
        model = orientation.OrientationLaw(train,audit)
        weights = [z['weight'] for z in tuning]
        def values(word):
            b,*parts = model.probabilities(word)
            return [log(b),*(log(fused.mix(b,p,t)) for p,t in zip(parts,weights,strict=True))]
        matched = 0
        for i,r in enumerate(test):
            if i%250==0:
                budget()
            disposition,x = foil(r,all_words)
            coverage[disposition] += 1
            if x is None:
                continue
            matched += 1
            w = r['word']
            diffs = [0.,*(a-b for a,b in zip(values(w),values(x),strict=True))]
            scores = [cut.log_score(d,audit) for d in diffs]
            accuracy = [1. if d>1e-12 else 0. if d< -1e-12 else .5 for d in diffs]
            ties = [abs(d)<=1e-12 for d in diffs]
            groups[r['group']].append((scores,accuracy,ties))
            coverage['no_edge_support'] += not model.edge_supported(len(w))
            identity.update(encode([r['locus'],r['i'],edits.word_hash(w),edits.word_hash(x)]))
        training[str(held)] = dict(fit=len(train),candidates=len(test),matched=matched,tuning=tuning)
        checkpoint(dict(view=view,fold=held,candidates=len(test),matched=matched,weights=weights))
    ledger = {}
    for g,z in groups.items():
        means = [[fsum(col)/len(col) for col in zip(*(row[i] for row in z),strict=True)] for i in range(3)]
        ledger[g] = dict(pairs=len(z),log_score=means[0],accuracy=means[1],ties=means[2])
    support = len(ledger)>=20 and coverage['matched']>=150
    results = {}
    if len(ledger)>=2:
        for i,(a,b) in enumerate(CONTRASTS):
            q,_ = effects.effect({g:z['log_score'][a]-z['log_score'][b] for g,z in ledger.items()},seed+i,audit)
            results[LAWS[a]+'_'+LAWS[b]] = q|dict(passes=min(q['mean'],*q['deletion'])>.025 and q['range'][0]>0)
    diagnostics = {name:{k:fsum(z[k][i] for z in ledger.values())/len(ledger) for k in ('accuracy','ties')}
                   for i,name in enumerate(LAWS)} if ledger else {}
    wins = support and all(results['NORMAL_'+n]['passes'] for n in ('BASE','SWAP','CHANCE'))
    return dict(groups=len(ledger),coverage=dict(coverage),support=support,passes=wins,contrasts=results,
                diagnostics=diagnostics,ledger=ledger,training=training,match_identity=identity.hexdigest())


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {v:evaluate_view(z,audit,budget,checkpoint,v,1884000+100*i) for i,(v,z) in enumerate(data.items())}
    state = 'UNASSESSABLE' if not all(x['support'] for x in views.values()) else (
        'NORMAL' if all(x['passes'] for x in views.values()) else 'OPEN')
    return dict(outcome='FIXED_OUTER_ORDER_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    row = dict(word='abcdef',locus='f1r.1',i=1)
    assert foil(row,set())==('matched','abdcef')
    assert foil(row,{'abdcef'})==('all_foils_attested',None)
    assert foil(row|dict(word='abccef'),set())==('no_unequal_pair',None)
    assert foil(row|dict(word='abcde'),set())==('too_short',None)
    for audit in (False,True):
        assert cut.log_score(log(3),audit)>-1>cut.log_score(-log(3),audit)
        assert abs(2**cut.log_score(log(3),audit)+2**cut.log_score(-log(3),audit)-1)<1e-12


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
            assert p['support'] and p['coverage']['matched']>=150
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact fixed ends and sign multiset','known two-way scores and deterministic held foils','nested fold and split controls','both full-size invented phases']))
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
