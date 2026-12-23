"""Test ZL literal copying against every documented optional-tail donor."""
from collections import Counter
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1640 as gaps, E1666 as prior

base,edits,encode = prior.base,prior.edits,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1676'
REG = 'data/metadata/E1676_registration.json'
PROTOCOL = 'experiments/E1676_RECORDED_CUT_COPY_BUDGET_PROTOCOL.md'
CODE = 'tools/E1676.py'
VIEW = 'ZL_EVA_LITERAL'


def possible(text,fixed,optional,audit):
    result = set()
    if audit:
        allowed = sorted(set(fixed)|set(optional))
        for a,b in combinations(allowed,2):
            if not any(a<c<b for c in fixed):
                result.add((a,b))
    else:
        for left,right in zip(fixed,fixed[1:]):
            cuts = [left,*[x for x in optional if left<x<right],right]
            result.update(combinations(cuts,2))
    assert all(0<=a<b<=len(text) for a,b in result)
    return sorted(result)


def stable_position(text,fixed,optional,strict,position):
    if ''.join(strict)!=text:
        return 'STRICT_LETTERS_DIFFER'
    boundaries = [0,*accumulate(map(len,strict))]
    start = fixed[0]
    recorded = {p for p in boundaries if p>=start}
    if not set(fixed)<=recorded<=(set(fixed)|set(optional)):
        return 'STRICT_TAIL_CUTS_DIFFER'
    a,b = boundaries[position:position+2]
    if a<start:
        return 'EXCLUDED_PREFIX'
    if a not in fixed or b not in fixed or any(a<x<b for x in optional):
        return 'OPTIONAL_BOUNDARY'
    return 'STABLE'


def extend(entries,joined,split,anchors_positions,audit,budget):
    lines,_ = gaps.project(joined,split,audit,budget)
    optional_words = set()
    by_locus = {}
    support = Counter()
    for row in lines:
        budget()
        locus,status = row['locus'],row['status']
        support[status] += 1
        if status not in ('FIXED_TAIL','VARIABLE_TAIL'):
            continue
        role,words = joined[locus]
        text = ''.join(words)
        fixed = [row['prefix_length'],*row['fixed'],len(text)]
        fixed = sorted(set(fixed))
        opt = row['optional']
        choices = possible(text,fixed,opt,audit)
        optional_words.update(text[a:b] for a,b in choices)
        by_locus[locus] = role,text,fixed,opt
        row['possible_spans'] = [[a,b,edits.word_hash(text[a:b])] for a,b in choices]
    stable,stable_groups,positions,dispositions = set(),set(),[],Counter()
    for p in anchors_positions:
        budget()
        locus,pos = p['locus'],p['tail_position']
        strict = entries['ZL_EVA'][locus]
        w = strict['tokens'][pos]
        assert edits.word_hash(w)==p['word_sha256']
        if locus not in by_locus:
            status = 'NO_PAIRED_POLICY'
        else:
            role,text,fixed,opt = by_locus[locus]
            observed = {k:v for k,v in strict['role'].items() if k!='view'}
            if role!=observed:
                status = 'STRICT_IDENTITY_DIFFERS'
            else:
                status = stable_position(text,fixed,opt,strict['tokens'],pos)
        dispositions[status] += 1
        if status=='STABLE':
            stable.add(w)
            stable_groups.add(p['group'])
        positions.append(p | dict(disposition=status))
    return optional_words,stable,dict(lines=lines,pair_support=support,
        stable_support=dict(types=len(stable),groups=len(stable_groups),positions=dispositions['STABLE']),
        anchor_dispositions=dispositions,anchor_positions=positions)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (join,split_rows),second = gaps.parse(raw,split,folds,budget,owned)
    assert policy==second
    anchors,positions,common = edits.paired_anchors(entries)
    strict = {w for r in entries['ZL_EVA'].values() for w in r['tokens']}
    extra,stable,lineage = extend(entries,join,split_rows,positions,audit,budget)
    if not owned:
        assert common==dict(common_loci=679,equal_complete_tails=441,
                            corroborated_types=1114,corroborated_positions=3063)
        assert len(strict)==1923
        assert sum(lineage['pair_support'][k] for k in ('FIXED_TAIL','VARIABLE_TAIL'))==1211
    checkpoint(dict(stage='BOUNDARY_STOCK',strict=len(strict),additional=len(extra-strict),
                    support=lineage['stable_support'],pairs=lineage['pair_support']))
    stock_worlds = {'STRICT':strict,'AUGMENTED':strict|extra}
    target_worlds = {'ALL':anchors}
    if lineage['stable_support']['types']>=200 and lineage['stable_support']['groups']>=15:
        target_worlds['STABLE'] = stable
    results = {}
    for stock,words in stock_worlds.items():
        forms = {w:tuple(w) for w in words}
        edges = edits.model.edges(forms,audit,budget)
        if not owned and stock=='STRICT':
            assert len(edges)==4982
        results[stock] = {}
        for target,types in target_worlds.items():
            result = prior.world(VIEW,forms,edges,types,audit,budget)
            if not owned and (stock,target)==('STRICT','ALL'):
                assert (result['lower'],result['upper'])==(88,90)
            results[stock][target] = result
            checkpoint(dict(stock=stock,target=target,lower=result['lower'],upper=result['upper'],status=result['status']))
    augmented = results['AUGMENTED']
    if augmented.get('STABLE',{}).get('status')=='EXCLUDED':
        outcome = 'RECORDED_CUT_ROBUST_OBSTRUCTION'
    elif augmented['ALL']['status']=='EXCLUDED':
        outcome = 'STRICT_TARGET_OBSTRUCTION_SURVIVES'
    elif augmented['ALL']['status']=='FEASIBLE':
        outcome = 'OPTIMISTIC_CUT_UNION_FEASIBLE'
    else:
        outcome = 'UNRESOLVED_CUT_COPY_BUDGET'
    return dict(outcome=outcome,worlds=results,common=common,source_policy_counts=policy,
        additional_hashes=sorted(edits.word_hash(w) for w in extra-strict),**lineage)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.prior.prior.prior.prior.working_set())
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
        return prior.prior.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    for n in range(2,9):
        fixed = [1,*([3] if n>3 else []),n]
        opt = [i for i in range(2,n) if i not in fixed]
        reference = set()
        for mask in product((False,True),repeat=len(opt)):
            legal = sorted(set(fixed)|{i for i,on in zip(opt,mask,strict=True) if on})
            reference.update(zip(legal,legal[1:]))
        assert all(set(possible('a'*n,fixed,opt,audit))==reference for audit in (False,True))
    assert stable_position('abcde',[1,3,5],[2],['a','bc','de'],2)=='STABLE'
    assert stable_position('abcde',[1,3,5],[2],['a','bc','de'],1)=='OPTIONAL_BOUNDARY'
    assert stable_position('abcde',[1,3,5],[2],['ab','c','de'],2)=='STRICT_TAIL_CUTS_DIFFER'


def fixture():
    z = 0
    for row,split,folds in prior.fixture():
        yield row,split,folds
        if row['source']=='ZL':
            words = row['tokens']
            split_words = []
            for i,w in enumerate(words):
                split_words.extend((w[:2],w[2:]) if i%3==1 else (w,))
            for mode,terms in zip(gaps.POLICIES,(words,split_words),strict=True):
                yield row | dict(view=mode,tokens=terms),split,folds
                if z<529:
                    extra_locus = row['locus_id'].split('.')[0]+'.'+str(10000+z)
                    yield row | dict(view=mode,tokens=terms,locus_id=extra_locus),split,folds
            z += 1


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(r['pair_support'].values())==1211 and r['stable_support']['types']>=200
    assert len(r['additional_hashes']) and set(r['worlds']['AUGMENTED'])=={'ALL','STABLE'}
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['all legal paths exhaustive','stable anchor position and prefix','full 1,211 invented pairs',
                'full strict stock','exact component and literal replay','actual gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(prior.prior.SPLIT),base.load(prior.prior.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
