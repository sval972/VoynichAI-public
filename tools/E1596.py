"""Recover one versus two words without supplying the recorded count."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import hidden_span_count as model, paired_cut_recovery as priors
from tools import E1595 as prior
from tools.E1580 import finalize
from tools.E1519_cost import working_set
from tools.hidden_span_count_checks import qualify

base,archive,encode = prior.base,prior.archive,prior.encode
OUT = 'results/E1596'
REG = 'data/metadata/E1596_registration.json'
PROTOCOL = 'experiments/E1596_HIDDEN_COUNT_PROTOCOL.md'
SOURCES = prior.SOURCES
CONTRASTS = (('SPELL','LENGTH'),('SPELL','COUNT'),('LENGTH','COUNT'))


def span_key(words,units):
    return ''.join(words),*(tuple(code for w in words for code in units[v][w]) for v in prior.prior.VIEWS)


def source_spans(windows,units,budget):
    by_locus = defaultdict(list)
    for row in windows:
        by_locus[row['identity']['locus']].append(row)
    result = []
    for locus,rows in sorted(by_locus.items()):
        budget()
        rows.sort(key=lambda r:r['identity']['tail_position'])
        assert [r['identity']['tail_position'] for r in rows]==list(range(1,len(rows)+1))
        assert len({(r['identity']['group'],r['identity']['page'],r['fold']) for r in rows})==1
        words = [r['pair'][0] for r in rows]+[rows[-1]['pair'][1]]
        assert [tuple(words[i:i+2]) for i in range(len(words)-1)]==[r['pair'] for r in rows]
        identity = {k:rows[0]['identity'][k] for k in ('locus','page','group')}
        for i in range(len(words)):
            for k in (1,2):
                end = i+k
                if end>len(words) or (i==0 and end==len(words)):
                    continue
                real = tuple(words[i:end])
                key = span_key(real,units)
                result.append(dict(identity=identity | dict(start=i+1),fold=rows[0]['fold'],words=real,count=k,
                                   anchors=(i==0,end==len(words)),shape=tuple(map(len,key)),key=key))
    return result


def masks(key,shapes,units):
    text = key[0]
    out = []
    for words in [(text,),*((text[:i],text[i:]) for i in range(1,len(text)))]:
        if all(w in shapes for w in words) and span_key(words,units)==key:
            out.append(words)
    return out


def select(spans,shapes,units,budget):
    disposition = Counter()
    known = {}
    selected = []
    for row in spans:
        budget()
        key = row['key']
        if key not in known:
            known[key] = masks(key,shapes,units)
        candidates = known[key]
        if {len(c) for c in candidates}!={1,2}:
            disposition['COUNT_NOT_AMBIGUOUS'] += 1
            continue
        status = 'SCORED' if row['words'] in candidates else 'OBSERVED_MASK_OUTSIDE_VOCABULARY'
        disposition[status] += 1
        selected.append({k:v for k,v in row.items() if k!='key'} | dict(candidates=candidates,status=status,
                         stream_sha256=sha256(encode(key)).hexdigest()))
    assert sum(disposition.values())==len(spans)
    return selected,dict(disposition)


def fit(tokens,spans,shapes,fold):
    rows = [(w,r) for w,r,f,g in tokens if f!=fold]
    allowed = [r for r in spans if r['fold']!=fold and all(w in shapes for w in r['words'])]
    groups = {g for w,r,f,g in tokens if f!=fold}
    assert not groups.intersection(g for w,r,f,g in tokens if f==fold)
    assert all(r['identity']['group'] in groups for r in allowed)
    prior_counts = model.fit_counts((r['anchors'],r['shape'],r['count']) for r in allowed)
    word_fit = priors.fit(rows,[],shapes)
    return word_fit,prior_counts,dict(groups=sorted(groups),tokens=len(rows),
                                     spans_by_count=dict(Counter(str(r['count']) for r in allowed)))


def evaluate_scores(query,shapes,fits,audit,budget):
    rows,groups = [],defaultdict(lambda:defaultdict(list))
    normalizers = defaultdict(dict)
    for r in query:
        budget()
        word_fit,counts,_ = fits[r['fold']]
        candidates = r['candidates']
        p = model.forecast(candidates,r['anchors'],r['shape'],shapes,word_fit,counts,audit,normalizers[r['fold']])
        truth = candidates.index(r['words'])
        forecasts = {}
        for name,probs in p.items():
            by_count = {k:sum((x for words,x in zip(candidates,probs,strict=True) if len(words)==k),F()) for k in (1,2)}
            assert sum(by_count.values())==1
            correct = by_count[r['count']]
            top = [i for i,v in enumerate(probs) if v==max(probs)]
            forecasts[name] = dict(mask_probabilities=list(map(str,probs)),
                count_probabilities=[str(by_count[k]) for k in (1,2)],correct_count_log2=log2(correct.numerator)-log2(correct.denominator),
                count_correct=correct>F(1,2),count_tie=correct==F(1,2),unique_correct_mask=top==[truth])
        item = r | dict(forecasts=forecasts)
        rows.append(item)
        groups[r['count']][r['identity']['group']].append(item)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts,ranks = {},{}
    for k in (1,2):
        strata = [r for r in rows if r['count']==k]
        ranks[str(k)] = {law:{m:sum(r['forecasts'][law][m] for r in strata)
                              for m in ('count_correct','count_tie','unique_correct_mask')} for law in model.LAWS}
        contrasts[str(k)] = {}
        for a,b in CONTRASTS:
            grouped = [dict(group=g,glyphs=len(rs),gain_bits=fsum(
                r['forecasts'][a]['correct_count_log2']-r['forecasts'][b]['correct_count_log2'] for r in rs))
                for g,rs in sorted(groups[k].items())]
            out = sampler(grouped,1596000+k)
            out['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in grouped)
            contrasts[str(k)][a+'_'+b] = out | dict(groups=grouped)
    return rows,contrasts,ranks


def decision(contrasts):
    for law in model.LAWS:
        comparisons = []
        for view in contrasts.values():
            for a,b in CONTRASTS:
                if law in (a,b):
                    s = view[a+'_'+b]['summary']
                    mean,low = (s['mean'],s['low']) if law==a else (-s['mean'],-s['high'])
                    comparisons.append(mean>.05 and low>1e-10)
        if all(comparisons):
            return law+'_HIDDEN_COUNT_FAVORED'
    return 'UNRESOLVED_HIDDEN_SPAN_COUNT'


def evaluate(saved,raw,split,folds,audit,budget,checkpoint,owned=False,limits=(30,12,16,8)):
    assert saved['outcome']=='CORROBORATED_SAME_COUNT_WORD_CODE_COLLISION'
    tokens,windows,units,shapes,_ = prior.collect(saved,raw,split,folds,audit,budget,owned)
    spans = source_spans(windows,units,budget)
    selected,dispositions = select(spans,shapes,units,budget)
    query = [r for r in selected if r['status']=='SCORED']
    readiness = {str(k):dict(windows=sum(r['count']==k for r in query),
                            groups=len({r['identity']['group'] for r in query if r['count']==k})) for k in (1,2)}
    one,two = readiness['1'],readiness['2']
    quantities = (one['windows'],one['groups'],two['windows'],two['groups'])
    supported = all(n>=minimum for n,minimum in zip(quantities,limits,strict=True))
    support = dict(original_eligible_spans=len(spans),vocabulary=len(shapes),dispositions=dispositions,
                   readiness=readiness,passes=supported)
    checkpoint(dict(stage='HIDDEN_COUNT_SUPPORT_COMPLETE',support=support))
    if not supported:
        return dict(outcome='UNASSESSABLE_HIDDEN_COUNT_SUPPORT',support=support,matched_spans=selected)
    fits = {f:fit(tokens,spans,shapes,f) for f in sorted({r['fold'] for r in query})}
    for f,(_,_,receipt) in fits.items():
        checkpoint(dict(stage='OTHER_FOLD_COUNT_FIT_COMPLETE',fold=f,**receipt))
    rows,contrasts,ranks = evaluate_scores(query,shapes,fits,audit,budget)
    outcome = decision(contrasts)
    checkpoint(dict(stage='HIDDEN_COUNT_SCORES_COMPLETE',outcome=outcome,ranks=ranks))
    return dict(outcome=outcome,support=support,matched_spans=selected,scored=rows,contrasts=contrasts,ranks=ranks,
                fits={str(f):receipt for f,(_,_,receipt) in fits.items()})


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1596.py')))
    start = time.monotonic()
    try:
        checks = qualify()
        saved,raw,split,folds = prior.fixture()
        p,q = folder+'/collisions.json.gz',folder+'/words.jsonl.gz'
        base.write(p,saved,True)
        with (ROOT/q).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        for audit in (False,True):
            result = evaluate(prior.read_archive(p,base.sha(p),False),prior.read_archive(q,base.sha(q),True),
                              split,folds,audit,lambda:None,lambda row:None,True,(1,1,1,1))
            assert result['support']['passes'] and set(result['ranks'])=={'1','2'}
            assert all(not all(r['anchors']) for r in result['scored'])
            assert all(r['identity']['group'] not in result['fits'][str(r['fold'])]['groups'] for r in result['scored'])
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(saved,raw,split,folds,False,lambda:None,lambda row:None,True)
        assert refused['outcome']=='UNASSESSABLE_HIDDEN_COUNT_SUPPORT'
        checks.update(actual_gzip_and_jsonl_adapters=True,both_observed_counts_and_group_isolation=True,
                      whole_tail_excluded_and_support_refusal=True,saved_complete_audit=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1596.py','src/statistics/hidden_span_count.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    allowed = SOURCES[phase]
    assert base.load('data/metadata/E1594_closure.json')['artifacts'][prior.SAVED]==prior.SAVED_SHA
    with (ROOT/OUT/f'{phase}_started.json').open('x',encoding='utf8') as stream:
        stream.write(encode(dict(freeze_commit=freeze,sources=allowed,role='TRAIN_ONLY')).decode())
    start = time.monotonic()
    peak,consumed = 0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP'
        peak = max(peak,working_set())
        assert peak<512*1024**2,'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            inputs = []
            for path,digest in allowed.items():
                budget()
                consumed.append(path)
                journal.write(encode(dict(path=path,sha256=digest)).decode())
                journal.flush()
                inputs.append(prior.read_archive(path,digest,path==prior.CONVERTED))

            def checkpoint(row):
                progress.write(encode(row).decode())
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(*inputs,base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],
                              audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                              consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
