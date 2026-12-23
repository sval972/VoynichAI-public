"""Compare two line distances while permuting only intact recorded tails."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1610 as prior

base, encode, convert = prior.base, prior.encode, prior.convert
links, frame, SOURCES = prior.links, prior.frame, prior.SOURCES
working_set, finalize = prior.working_set, prior.finalize
OUT = 'results/E1638'
REG = 'data/metadata/E1638_registration.json'
PROTOCOL = 'experiments/E1638_INTACT_LINE_DISTANCE_PROTOCOL.md'


def triple_rate(rates,a,b,c):
    return (rates[a,b]+rates[b,c])/2 - rates[a,c]


def prepare_page(page,audit):
    successor = {a:b for a,b,status in page['edges'] if status=='ORDINARY'}
    triples = [(a,b,successor[b]) for a,b in sorted(successor.items()) if b in successor]
    slots = sorted({locus for t in triples for locus in t})
    middle = {b for _,b,_ in triples}
    tails = {l:[page['words'][i] for i,_ in page['lines'][l]] for l in slots}
    cells = defaultdict(list)
    for locus in slots:
        cells[len(tails[locus]),locus in middle].append(locus)
    pools = {l:members for members in cells.values() for l in members}
    rates = {}
    for i,a in enumerate(slots):
        for b in slots[i+1:]:
            same = prior.model.overlap(tails[a],tails[b],audit)
            rates[a,b] = rates[b,a] = Fraction(1000*same,len(tails[a])*len(tails[b]))
    return dict(group=page['group'],triples=triples,slots=slots,cells=dict(cells),pools=pools,rates=rates)


def can_move(page,t):
    rates,pools = page['rates'],page['pools']
    original = triple_rate(rates,*t)
    for a in t:
        for b in pools[a]:
            if a!=b:
                assignment = [b if l==a else a if l==b else l for l in t]
                if triple_rate(rates,*assignment)!=original:
                    return [a,b]
    return None


def expected(page,a,b,audit):
    pools,rates = page['pools'],page['rates']
    aa,bb = pools[a],pools[b]
    if audit:
        values = [rates[i,j] for i in aa for j in bb if i!=j]
        return sum(values)/len(values)
    if aa==bb:
        subtotal = sum(rates[i,j] for k,i in enumerate(aa) for j in aa[k+1:])
        return 2*subtotal/(len(aa)*(len(aa)-1))
    return sum(rates[i,j] for i in aa for j in bb)/(len(aa)*len(bb))


def draw_assignment(page,rng,audit):
    assignment = {}
    for _,members in sorted(page['cells'].items()):
        targets = members.copy()
        if audit:
            for i in range(len(targets)-1,0,-1):
                j = rng.randrange(i+1)
                targets[i],targets[j] = targets[j],targets[i]
        else:
            rng.shuffle(targets)
        assignment.update(zip(members,targets,strict=True))
    return assignment


def evaluate_view(pages,audit,index,budget,draws):
    groups = defaultdict(lambda:[0,Fraction(),Fraction()])
    details = []
    for name,page in pages.items():
        budget()
        rates = page['rates']
        for a,b,c in page['triples']:
            obs = triple_rate(rates,a,b,c)
            mean = (expected(page,a,b,audit)+expected(page,b,c,audit))/2 - expected(page,a,c,audit)
            n = groups[page['group']]
            n[0] += 1
            n[1] += obs
            n[2] += mean
            details.append(dict(page=name,loci=[a,b,c],observed=str(obs),expected=str(mean)))
    rows = []
    per_group = []
    for group,(n,obs,mean) in sorted(groups.items()):
        rows.append(dict(group=group,glyphs=1,gain_bits=float((obs-mean)/n)))
        per_group.append(dict(group=group,triples=n,observed=str(obs/n),expected=str(mean/n),residual=str((obs-mean)/n)))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    group_result = bootstrap(rows,1638100+index)
    actual = sum(obs/n for n,obs,_ in groups.values())/len(groups)
    rng = Random(1638000+index)
    references = []
    for _ in range(draws):
        budget()
        draw = defaultdict(Fraction)
        digest = sha256()
        for name,page in pages.items():
            assignment = draw_assignment(page,rng,audit)
            digest.update(encode((name,sorted(assignment.items()))))
            draw[page['group']] += sum(triple_rate(page['rates'],*(assignment[l] for l in t)) for t in page['triples'])
        s = sum(draw[g]/n for g,(n,_,_) in groups.items())/len(groups)
        references.append(dict(sha256=digest.hexdigest(),exact_rate=str(s)))
    upper = sum(Fraction(r['exact_rate'])>=actual for r in references)
    lower = sum(Fraction(r['exact_rate'])<=actual for r in references)
    return dict(groups=per_group,bootstrap=group_result,observed_exact=str(actual),
                references=references,upper=upper,lower=lower,details=details)


def decision(views):
    values = list(views.values())
    if all(v['bootstrap']['summary']['low']>1 and v['upper']==0 for v in values):
        return 'ADJACENT_INTACT_LINES_SHARE_MORE'
    if all(v['bootstrap']['summary']['high']< -1 and v['lower']==0 for v in values):
        return 'ADJACENT_INTACT_LINES_SHARE_LESS'
    if all(v['bootstrap']['summary']['low']> -1 and v['bootstrap']['summary']['high']<1 for v in values):
        return 'SMALL_INTACT_LINE_DISTANCE_GRADIENT'
    return 'UNRESOLVED_INTACT_LINE_DISTANCE_GRADIENT'


def evaluate(raw,zl_edges,it_edges,split,folds,audit,budget,checkpoint,owned=False,limits=(40,25,10),draws=199):
    entries,policies = convert.parse_records(raw,split,folds,audit,budget,owned)
    frames,ledgers,support = {},{},{}
    for v,edges in zip(convert.VIEWS,(zl_edges,it_edges),strict=True):
        assert owned or sum(r['eligible'] for r in edges)==links.EDGE_COUNTS[v]
        pages,identities,table = prior.prepare(entries[v],edges,split,budget)
        frames[v] = {}
        all_triples, group_mobile = [],set()
        for name,page in sorted(pages.items()):
            budget()
            p = prepare_page(page,audit)
            if p['triples']:
                frames[v][name] = p
            for t in p['triples']:
                swap = can_move(p,t)
                if swap:
                    group_mobile.add(p['group'])
                all_triples.append(dict(page=name,group=p['group'],loci=list(t),witness_swap=swap))
        n = len(all_triples)
        m = sum(t['witness_swap'] is not None for t in all_triples)
        support[v] = dict(triples=n,movable=m,movable_groups=len(group_mobile),pages=len(frames[v]),
                          groups=len({p['group'] for p in frames[v].values()}),
                          edge_dispositions=dict(Counter(r['disposition'] for r in table.values())),
                          passes=n>=limits[0] and m>=limits[1] and len(group_mobile)>=limits[2])
        ledgers[v] = dict(lines=identities,edges=table,triples=all_triples)
    checkpoint(dict(stage='INTACT_LINE_DISTANCE_SUPPORT',support=support))
    out = dict(support=support,ledgers=ledgers,source_policy_counts=policies)
    if not all(s['passes'] for s in support.values()):
        return out | dict(outcome='UNASSESSABLE_INTACT_LINE_DISTANCE_SUPPORT')
    views = {}
    for i,(v,pages) in enumerate(frames.items()):
        views[v] = evaluate_view(pages,audit,i,budget,draws)
        checkpoint(dict(stage='INTACT_LINE_DISTANCE_VIEW_COMPLETE',view=v))
    return out | dict(outcome=decision(views),views=views)


def fixture():
    raw,split,folds = frame.fixture()
    codes = {c:'A'+str(i) for i,c in enumerate('abcd',1)}
    rows,edges = [],{v:[] for v in convert.VIEWS}
    for line in raw.splitlines():
        original = json.loads(line)
        if not original['locus_id'].endswith('.1'):
            continue
        group = original['folio_group']
        page = group+'r'
        view = original['source']+'_EVA'
        for i,w in enumerate(('bbb','bbb','ddd','ddd'),1):
            words = ['a','a',w,w,'c']
            units = [[codes[c] for c in word] for word in words]
            spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(seq)] for seq in units]
            locus = f'{page}.{i}'
            rows.append(original | dict(locus_id=locus,tokens=words,units=units,spans=spans))
            edges[view].append(dict(locus=locus,page=page,group=group,next_locus=f'{page}.{i+1}' if i<4 else None,
                                    eligible=i<4,reason=None if i<4 else 'no_eligible_consecutive_next'))
    return b''.join(map(encode,rows)),edges,split,folds


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q,r = folder+'/invented.jsonl.gz',folder+'/zl.json.gz',folder+'/it.json.gz'
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        raw,edges,split,folds = fixture()
        for path,content in zip((p,q,r),(raw,*(encode(edges[v]) for v in convert.VIEWS)),strict=True):
            with (ROOT/path).open('xb') as stream:
                stream.write(gzip.compress(content,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            inputs = [links.read_archive(path,base.sha(path),path==p) for path in (p,q,r)]
            result = evaluate(*inputs,split,folds,audit,noop,noop,True,(1,1,1),19)
            assert all(s['movable']>0 for s in result['support'].values())
            entries,_ = convert.parse_records(raw,split,folds,audit,noop,True)
            pages,_,_ = prior.prepare(entries['ZL_EVA'],edges['ZL_EVA'],split,noop)
            page = prepare_page(next(iter(pages.values())),audit)
            assert len(page['triples'])==2 and len(page['cells'])==2
            cells = list(page['cells'].values())
            observed=[]
            a,b,c=page['triples'][0]
            for option in product(*(permutations(cell) for cell in cells)):
                assignment = {i:j for lhs,rhs in zip(cells,option,strict=True) for i,j in zip(lhs,rhs,strict=True)}
                observed.append(triple_rate(page['rates'],*(assignment[l] for l in (a,b,c))))
            assert len(set(observed))>1 and len(observed)==4
            assert sum(observed)/len(observed)==(expected(page,a,b,audit)+expected(page,b,c,audit))/2 - expected(page,a,c,audit)
            assert all(0<=v['lower']<=19 and 0<=v['upper']<=19 and v['upper']+v['lower']>=19 for v in result['views'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,*(edges[v] for v in convert.VIEWS),split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_INTACT_LINE_DISTANCE_SUPPORT' and 'views' not in refused
        checks = dict(status='PASS',source_payload_reads=0,whole_line_permutation=True,
                      exact_pair_expectation_against_all_assignments=True,
                      bootstrap_and_reference_replay=True,exact_tie_handling=True,
                      support_refusal=True,gzip_json_and_json_lines=True,
                      complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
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
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1638.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,digest in SOURCES.items():
                budget()
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                inputs.append(links.read_archive(path,digest,path in frame.SOURCE))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            role = frame.prior.previous
            result = evaluate(*inputs,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
