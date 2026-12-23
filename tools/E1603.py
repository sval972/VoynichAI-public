"""Test cross-witness one-edit evidence at universally mapped word spans."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import shared_near_alignment as model
from tools import E1599 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base, encode, convert = prior.base, prior.encode, prior.convert
OUT = 'results/E1603'
REG = 'data/metadata/E1603_registration.json'
PROTOCOL = 'experiments/E1603_SHARED_NEAR_PROTOCOL.md'
SOURCE = prior.SOURCE
STRATA = ('CHANGED_LITERAL','SAME_LITERAL')


def relations(tokens, units, audit):
    return {(i,j):model.relation(tokens[i],tokens[j],units[i],units[j],audit)
            for i,j in combinations(range(len(tokens)),2)}


def inspect_pair(left,right,audit):
    words = left['tokens'][1:],right['tokens'][1:]
    units = left['units'][1:],right['units'][1:]
    cost,total,candidates,matched = model.mapping(*words,audit)
    tables = [relations(ws,us,audit) for ws,us in zip(words,units,strict=True)]
    scored = []
    matrix = {k:Counter() for k in STRATA}
    covered = [set(),set()]
    for (i,j),(a,b) in combinations(matched,2):
        pair = (i,a),(j,b)
        labels = [table[p] for table,p in zip(tables,pair,strict=True)]
        changed = [words[0][x]!=words[1][y] for x,y in ((i,j),(a,b))]
        stratum = STRATA[0] if any(changed) else STRATA[1]
        for p,seen in zip(pair,covered,strict=True):
            seen.add(p)
        matrix[stratum]['_'.join(labels)] += 1
        if 'NEAR' in labels:
            scored.append(dict(indices=pair,classes=labels,changed=changed))
    near_disposition = {}
    for v,table,seen in zip(convert.VIEWS,tables,covered,strict=True):
        near = {p for p,label in table.items() if label=='NEAR'}
        near_disposition[v] = dict(total=len(near),jointly_mapped=len(near & seen),
                                   not_universally_mapped=sorted(near-seen))
    return dict(cost=cost,paths=total,word_candidates=candidates,universal_mapping=matched,
                recorded_tail_sha256=[sha256(encode(ws)).hexdigest() for ws in words],
                recorded_tail_lengths=list(map(len,words)),
                matrix=matrix,near_pairs=scored,near_disposition=near_disposition)


def cohort_stats(groups, stratum):
    pages = []
    combined = Counter()
    for group,m in sorted(groups.items()):
        combined.update(m[stratum])
        union = sum(v for k,v in m[stratum].items() if 'NEAR' in k)
        both = m[stratum]['NEAR_NEAR']
        if union:
            pages.append(dict(group=group,glyphs=union,gain_bits=both))
    return pages,dict(union=sum(r['glyphs'] for r in pages),both=sum(r['gain_bits'] for r in pages),
                      groups=len(pages),matrix=combined)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(50,12)):
    entries, policies = convert.parse_records(raw,split,folds,audit,budget,owned)
    zl,it = (entries[v] for v in convert.VIEWS)
    common = sorted(zl.keys() & it.keys())
    sizes = [((1+sum(map(len,zl[l]['tokens'][1:])))*(1+sum(map(len,it[l]['tokens'][1:])))) for l in common]
    cells = dict(total=sum(sizes),maximum=max(sizes,default=0))
    assert owned or (len(zl),len(it),len(common))==(682,1575,679)
    unmatched = {v:[records[l]['role'] for l in sorted(records.keys()-set(common))]
                 for v,records in zip(convert.VIEWS,(zl,it),strict=True)}
    output = dict(unmatched=unmatched,source_policy_counts=policies,cells=cells)
    if cells['total']>15_000_000 or cells['maximum']>250_000:
        return output | dict(outcome='UNASSESSABLE_SHARED_NEAR_ALIGNMENT_COST')
    groups = defaultdict(lambda:{k:Counter() for k in STRATA})
    rows = []
    for locus in common:
        budget()
        a,b = zl[locus],it[locus]
        assert all(a[k]==b[k] for k in ('page','group','fold'))
        r = inspect_pair(a,b,audit)
        identity = {k:a[k] for k in ('page','group','fold')}
        identity.update(locus=locus,readings={v:x['role'] for v,x in zip(convert.VIEWS,(a,b),strict=True)})
        rows.append(identity | r)
        for k in STRATA:
            groups[a['group']][k].update(r['matrix'][k])
    stats = {k:cohort_stats(groups,k) for k in STRATA}
    support = {k:s for k,(_,s) in stats.items()}
    primary = support['CHANGED_LITERAL']
    checkpoint(dict(stage='SHARED_NEAR_SUPPORT',loci=len(rows),support=support))
    output |= dict(support=support,rows=rows)
    if primary['union']<limits[0] or primary['groups']<limits[1]:
        return output | dict(outcome='UNASSESSABLE_SHARED_NEAR_DISAGREEMENT_SUPPORT')
    summarize = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i,(key,(g,_)) in enumerate(stats.items()):
        if g:
            exact = sum(Fraction(r['gain_bits'],r['glyphs']) for r in g)/len(g)
            summaries[key] = summarize(g,1603000+i) | dict(groups=g,exact_equal_group_overlap=str(exact))
    decision = summaries['CHANGED_LITERAL']['summary']
    if decision['low']>.65:
        outcome = 'CORROBORATED_CHANGED_SPELLING_RELATIVES'
    elif decision['high']<.35:
        outcome = 'REPRESENTATION_SENSITIVE_CHANGED_SPELLING_RELATIVES'
    else:
        outcome = 'UNRESOLVED_CHANGED_SPELLING_RELATIVES'
    return output | dict(outcome=outcome,summaries=summaries)


def enumerate_paths(graph,end):
    if not end:
        yield ()
        return
    for prev in graph.parents[end]:
        for path in enumerate_paths(graph,prev):
            yield (*path,(prev,end))


def qualify():
    from itertools import accumulate
    fixtures = ((['ab','ce','xy'],['ab','cd','xy']),
                (['abcd','ef'],['axbcd','ef']),
                (['ab','b'],['ab']),
                (['a','aa','b'],['aa','a','b']))
    for left,right in fixtures:
        graph = model.Graph(''.join(left),''.join(right))
        x = list(accumulate(map(len,left),initial=0))
        y = list(accumulate(map(len,right),initial=0))
        paths = list(enumerate_paths(graph,len(graph.cost)-1))
        oracle = []
        for i,j in ((i,j) for i in range(len(left)) for j in range(len(right))):
            start,end = graph.node(x[i],y[j]),graph.node(x[i+1],y[j+1])
            diag = graph.width+1
            count = sum((start,start+diag) in path and (end-diag,end) in path for path in paths)
            if count:
                oracle.append((i,j,count))
        p = model.mapping(left,right,False)
        assert p==model.mapping(left,right,True)
        assert p[1:]==(len(paths),oracle,[(i,j) for i,j,n in oracle if n==len(paths)])
    assert (0,0) in model.mapping(['abcd','ef'],['axbcd','ef'])[3]
    assert model.relation('ac','ab',('a','c'),('a','b'))=='NEAR'
    assert model.relation('ac','ab',('a',),('a',))=='OTHER'
    return dict(all_optimal_path_oracle=True, unequal_word_length_correspondence=True,
                substitution_correspondence=True, grouped_collapse_not_near=True)


def fixture():
    raw, split, folds = prior.fixture()
    codes = dict(zip('abcd',('A1','A2','A3','A4'),strict=True))
    records = []
    for line in raw.splitlines():
        r = json.loads(line)
        tail = ['ab','ad','dd'] if r['source']=='IT' and r['locus_id'].endswith('.1') else ['ab','ac','dd']
        words = ['a',*tail]
        units = [[codes[c] for c in w] for w in words]
        spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(seq)] for seq in units]
        records.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,records)),split,folds


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p = folder+'/invented.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        checks = qualify()
        raw, split, folds = fixture()
        with (ROOT/p).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            data = prior.prior.prior.prior.read_archive(p,base.sha(p),True)
            r = evaluate(data,split,folds,audit,noop,noop,True,(1,1))
            changed = r['support']['CHANGED_LITERAL']
            assert (changed['union'],changed['both'])==(8,4)
            assert r['summaries']['CHANGED_LITERAL']['exact_equal_group_overlap']=='1/2'
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        r = evaluate(raw,split,folds,False,noop,noop,True)
        assert r['outcome']=='UNASSESSABLE_SHARED_NEAR_DISAGREEMENT_SUPPORT' and 'summaries' not in r
        checks.update(status='PASS', actual_gzip_json_lines=True, complete_candidate=True,
                      changed_and_same_literal_retained=True, support_refusal=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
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
    for path in (REG,PROTOCOL,'tools/E1603.py','src/statistics/shared_near_alignment.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start, peak, consumed = time.monotonic(),0,[]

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
            raw = prior.prior.prior.prior.read_archive(p,digest,True)
            role = prior.prior.previous
            result = evaluate(raw,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
