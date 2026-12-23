"""Check orientation evidence on literal swaps that preserve both grouped units."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import whole_unit_exchange as model
from tools import E1607 as prior, E1570_rules as rules
from tools.E1590 import RULES,RULES_SHA
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,convert = prior.base,prior.encode,prior.convert
OUT = 'results/E1608'
REG = 'data/metadata/E1608_registration.json'
PROTOCOL = 'experiments/E1608_WHOLE_UNIT_EXCHANGE_PROTOCOL.md'
OLD = {
    'producer': {'results/E1607/producer.json.gz':
                 '871316a5683008d673c27b2abfc90818cbdc97bd5acd1edf0acd5460943d39aa'},
    'auditor': {'results/E1607/auditor_candidate.json.gz':
                '6698c23a8a511bdb38b9b87b6f7d59220b36d578590a5ab888361ebe1160bd30'},
}
SOURCES = {phase:paths | prior.prior.SOURCE | {RULES:RULES_SHA} for phase,paths in OLD.items()}
STRATA = ('PURE_BOTH','PURE_ONE','GROUPING_CHANGED','UNMAPPABLE')


def encoder(bundle,audit):
    assert bundle['format']=='frozen-canonical-group-count-rules-v1'
    assert bundle['no_query_fit'] and bundle['no_protected_source'] and bundle['word_tokenization_unchanged']
    maps = bundle['maps']
    models = rules.compile_snapshot(maps)

    @cache
    def encode_one(word,source):
        try:
            return rules.encode_word(word,source,maps,models,audit)
        except rules.UnmappedGroupingWord:
            return None
    return encode_one


def classify(word,swapped,encode_one,audit):
    before,after = ([encode_one(w,s) for s in ('ZL','IT')] for w in (word,swapped))
    flags = [model.pure(word,a,b,audit) for a,b in zip(before,after,strict=True)]
    mapped = [a is not None and b is not None for a,b in zip(before,after,strict=True)]
    disposition = 'UNMAPPABLE' if not all(mapped) else STRATA[2-sum(flags)]
    return dict(disposition=disposition,pure=flags,mapped=mapped,
                original_group_sha256=[sha256(encode(a)).hexdigest() if a is not None else None for a in before],
                alternative_group_sha256=[sha256(encode(b)).hexdigest() if b is not None else None for b in after])


def project(rows,scored,encode_one,audit,budget):
    queries = {(r['locus'],r['position']):r for r in rows if r['different'] and len(r['word'])>=6}
    assert len(queries)==len(scored)
    known = {fold:{r['word'] for r in rows if r['fold']!=fold} for fold in {r['fold'] for r in rows}}
    classified = []
    for saved in scored:
        budget()
        query = queries.pop((saved['locus'],saved['position']))
        assert encode({k:saved[k] for k in query})==encode(query)
        words = known[saved['fold']]
        assert saved['novel'] is (saved['word'] not in words and saved['swapped'] not in words)
        assert set(saved['probabilities'])=={'FULL','NEAR','REMOTE'}
        assert all(0<Fraction(x)<1 for x in saved['probabilities'].values())
        classified.append({k:saved[k] for k in ('locus','position','page','group','fold','word','swapped',
                                                 'novel','probabilities')}
                          | classify(saved['word'],saved['swapped'],encode_one,audit))
    assert not queries
    return classified


def score(rows,audit,index,budget):
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    output = {}
    for j,label in enumerate(STRATA):
        output[label] = {}
        for i,cohort in enumerate(('ALL','NOVEL')):
            budget()
            groups = defaultdict(list)
            for r in rows:
                if r['disposition']==label and (cohort=='ALL' or r['novel']):
                    groups[r['group']].append({k:Fraction(x) for k,x in r['probabilities'].items()})
            if not groups:
                output[label][cohort] = {}
                continue
            contrasts = {}
            for a,b in prior.CONTRASTS:
                data = []
                for g,rs in sorted(groups.items()):
                    ratios = [r[a]/r[b] for r in rs]
                    value = fsum(log2(v.numerator)-log2(v.denominator) for v in ratios)
                    data.append(dict(group=g,glyphs=len(rs),gain_bits=value))
                c = bootstrap(data,1608000+100*index+10*j+i)
                c['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in data)
                contrasts[a+'_'+b] = c | dict(groups=data)
            output[label][cohort] = contrasts
    return output


def decision(results):
    near,full = [],[]
    for view in results.values():
        for k,margin in (('ALL',.01),('NOVEL',.02)):
            s = view['PURE_BOTH'][k]
            f_n,f_r,n_r = (s[a+'_'+b]['summary'] for a,b in prior.CONTRASTS)
            near.append(n_r['mean']>margin and n_r['low']>1e-10 and f_n['high']<=margin)
            full.append(min(f_n['mean'],f_r['mean'])>margin and min(f_n['low'],f_r['low'])>1e-10)
    if all(near):
        return 'PURE_UNIT_IMMEDIATE_CONTEXT_SUFFICIENT'
    if all(full):
        return 'PURE_UNIT_FULL_TEMPLATE_ADVANTAGE'
    return 'UNRESOLVED_PURE_UNIT_ORIENTATION'


def evaluate(saved,raw,bundle,split,folds,audit,budget,checkpoint,owned=False,limits=((120,15),(40,10))):
    assert owned or saved['outcome']=='IMMEDIATE_CONTEXT_SUFFICIENT_AT_MARGIN'
    entries,policy = convert.parse_records(raw,split,folds,audit,budget,owned)
    assert saved['source_policy_counts']==policy
    encode_one = encoder(bundle,audit)
    for view,records in entries.items():
        source = view.split('_')[0]
        for r in records.values():
            budget()
            fresh = [encode_one(w,source) for w in r['tokens'][1:]]
            assert all(a is not None for a in fresh)
            assert [u for u,_ in fresh]==r['units'][1:]
            assert sha256(encode([spans for _,spans in fresh])).hexdigest()==r['unit_span_digest']
    checkpoint(dict(stage='ORIGINAL_GROUPINGS_VERIFIED',policies=policy))
    frames = prior.prior.project(entries,budget,owned)
    rows, support = {},{}
    for v,frame in frames.items():
        assert frame[1]==saved['original_lines'][v]
        rows[v] = project(frame[0],saved['views'][v]['scored'],encode_one,audit,budget)
        support[v] = {}
        for stratum in STRATA:
            support[v][stratum] = {}
            for cohort in ('ALL','NOVEL'):
                subset = [r for r in rows[v] if r['disposition']==stratum and (cohort=='ALL' or r['novel'])]
                support[v][stratum][cohort] = dict(choices=len(subset),groups=len({r['group'] for r in subset}))
        support[v]['passes'] = all(support[v]['PURE_BOTH'][k]['choices']>=n and support[v]['PURE_BOTH'][k]['groups']>=g
                                    for k,(n,g) in zip(('ALL','NOVEL'),limits,strict=True))
    checkpoint(dict(stage='PURE_UNIT_SUPPORT',support=support))
    output = dict(support=support,classified=rows,original_lines=saved['original_lines'],source_policy_counts=policy)
    if not all(x['passes'] for x in support.values()):
        return output | dict(outcome='UNASSESSABLE_PURE_UNIT_SUPPORT')
    results = {v:score(rs,audit,i,budget) for i,(v,rs) in enumerate(rows.items())}
    return output | dict(outcome=decision(results),views=results)


def fixture():
    from tools.consistent_edit_bridge_checks import snapshot
    earlier, raw, split, folds = prior.fixture()
    noop = lambda *args:None
    saved = prior.evaluate(json.loads(encode(earlier)),raw,split,folds,False,noop,noop,True,((1,1),(1,1)))
    bundle = dict(format='frozen-canonical-group-count-rules-v1',maps=snapshot('abcdeoyz'),
                  no_query_fit=True,no_protected_source=True,word_tokenization_unchanged=True)
    lookup = encoder(bundle,False)
    records = []
    for line in raw.splitlines():
        row = json.loads(line)
        fresh = [lookup(w,row['source']) for w in row['tokens']]
        row['units'] = [u for u,_ in fresh]
        row['spans'] = [s for _,s in fresh]
        records.append(row)
    raw = b''.join(map(encode,records))
    return saved,raw,bundle,split,folds


def owned():
    from tools.consistent_edit_bridge_checks import snapshot
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q,r = folder+'/invented.json.gz',folder+'/words.jsonl.gz',folder+'/rules.json'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        saved,raw,bundle,split,folds = fixture()
        bundle_other = bundle | dict(maps=snapshot('abcdeoyz',('ab',)))
        for audit in (False,True):
            assert classify('oabecy','ocbeay',encoder(bundle,audit),audit)['disposition']=='PURE_BOTH'
            assert classify('oabecy','ocbeay',encoder(bundle_other,audit),audit)['disposition']=='GROUPING_CHANGED'
            assert classify('oabecy','ozbebx',encoder(bundle,audit),audit)['disposition']=='UNMAPPABLE'
        base.write(p,saved,True)
        base.write(r,bundle)
        with (ROOT/q).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = evaluate(prior.prior.read_archive(p,base.sha(p),False),
                              prior.prior.read_archive(q,base.sha(q),True),base.load(r),
                              split,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert all(v['PURE_BOTH']['ALL']['choices']==16 for v in result['support'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(json.loads(encode(saved)),raw,bundle,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_PURE_UNIT_SUPPORT'
        checks = dict(status='PASS', actual_gzip_json_jsonl_and_rule_adapters=True, both_groupers_replayed=True,
                      strict_span_and_code_swap=True, changed_and_unmappable_rejected=True,
                      exact_original_units_and_spans=True, support_refusal=True, complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def read(path,digest):
    if path==RULES:
        raw = (ROOT/path).read_bytes()
        assert len(raw)<1024**2 and sha256(raw).hexdigest()==digest
        return json.loads(raw)
    return prior.prior.read_archive(path,digest,path in prior.prior.SOURCE)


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
    for path in (REG,PROTOCOL,'tools/E1608.py','src/statistics/whole_unit_exchange.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    closure = base.load('data/metadata/E1607_closure.json')
    assert closure['audit']=='PASS' and closure['passes_remaining']==0
    assert all(closure['artifacts'][p]==h for p,h in OLD[phase].items())
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES[phase],role='TRAIN_ONLY'))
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
            for path,digest in SOURCES[phase].items():
                budget()
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                inputs.append(read(path,digest))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            role = prior.prior.prior.prior.previous
            result = evaluate(*inputs,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
