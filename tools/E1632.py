"""Compare exact literal run moments under one matched Markov spelling law."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import grammar_run_expectations as model
from tools import E1592 as structure, E1622 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,edits = prior.base,prior.encode,prior.edits
OUT = 'results/E1632'
REG = 'data/metadata/E1632_registration.json'
PROTOCOL = 'experiments/E1632_GRAMMAR_DURATION_PROTOCOL.md'
DFA = structure.rule.DFA
SOURCE = prior.SOURCE | {DFA:structure.rule.DFA_HASH}
SIGNS = ('i','e')
LAWS = ('ALPHABET','GRAMMAR')


def project(records,accept,alphabetical,audit,budget):
    rows,ledger,coverage = [],[],defaultdict(Counter)
    native = {s:defaultdict(Counter) for s in SIGNS}
    for locus,r in sorted(records.items()):
        budget()
        ident = {k:r[k] for k in ('page','group','fold')}
        ledger.append(ident | dict(locus=locus,conversion_identity=r['identity'],
                                   tail_words=len(r['tokens']),tail_sha256=sha256(encode(r['tokens'])).hexdigest()))
        g = r['group']
        for i,w in enumerate(r['tokens'],1):
            if not alphabetical(w):
                coverage[g]['OUTSIDE_ALPHABET_OR_LENGTH'] += 1
                continue
            coverage[g]['ADMITTED'] += 1
            covered = accept(w)
            coverage[g]['GRAMMAR_ACCEPTED'] += covered
            rows.append(ident | dict(locus=locus,position=i,word=w,accepted=covered))
            for s,_,n in prior.prior.word_runs(w,audit):
                native[s][g][n] += 1
    return rows,ledger,coverage,native


def support(native,limits):
    return {s:dict(runs=sum(sum(c.values()) for c in d.values()),groups=len(d),
                   passes=sum(sum(c.values()) for c in d.values())>=limits[0] and len(d)>=limits[1])
            for s,d in native.items()}


def fitted(rows,dfa,audit,budget):
    alphabet = sorted(dfa['alphabet'])
    acceptors = {'ALPHABET':([{a:0 for a in alphabet}],[True]),
                 'GRAMMAR':(dfa['transitions'],dfa['accepting'])}
    predictions,receipts = {},{}
    for f in sorted({r['fold'] for r in rows}):
        budget()
        sample = [r for r in rows if r['fold']!=f]
        lengths = sorted({len(r['word']) for r in rows if r['fold']==f})
        weights,scale = model.fit((r['word'] for r in sample),alphabet)
        receipts[str(f)] = dict(words=len(sample),groups=sorted({r['group'] for r in sample}),
                                weight_sha256=sha256(encode(weights)).hexdigest(),row_scale=str(scale))
        for s in SIGNS:
            for k,(edges,accepting) in acceptors.items():
                predicted = model.distribution(edges,accepting,weights,scale,s,max(lengths),audit,budget)
                if k=='ALPHABET':
                    assert all(v['acceptance']==1 for v in predicted.values())
                predictions[f,s,k] = {n:predicted[n] for n in lengths}
    return predictions,receipts


def evaluate_view(rows,native,coverage,predictions,audit,budget):
    lengths,folds = defaultdict(Counter),{}
    for r in rows:
        g = r['group']
        assert folds.setdefault(g,r['fold'])==r['fold']
        lengths[g][len(r['word'])] += 1
    acceptance = sum(Fraction(c['GRAMMAR_ACCEPTED'],c['ADMITTED']) for c in coverage.values() if c['ADMITTED'])/len(lengths)
    unsupported = []
    for f in sorted(set(folds.values())):
        for n,p in predictions[f,'i','GRAMMAR'].items():
            if p['reward'] is None:
                unsupported.append([f,n])
    result = dict(grammar_coverage_exact=str(acceptance),unsupported_grammar_lengths=unsupported,
                  counts_by_length={g:dict(sorted(c.items())) for g,c in sorted(lengths.items())})
    if unsupported:
        return result
    summary = {}
    for s,observed in native.items():
        budget()
        original = {g:prior.prior.moments(c) for g,c in sorted(observed.items())}
        rates = {'NATIVE':{g:tuple(map(float,r)) for g,r in original.items()}}
        expected = {}
        for name in LAWS:
            rates[name] = {}
            expected[name] = {}
            for g in original:
                cs = lengths[g]
                predicted = predictions[folds[g],s,name]
                adder = sum if audit else fsum
                sums = [adder(n*float(predicted[length]['reward'][j]) for length,n in sorted(cs.items())) for j in range(3)]
                expected[name][g] = sums
                if sums[0]>0:
                    rates[name][g] = sums[1]/sums[0],sums[2]/sums[0]
        if any(r.keys()!=original.keys() for r in rates.values()):
            summary[s] = dict(unassessable_zero_run_expectation=True,group_rates=rates,expected_counts=expected)
            continue
        out = {}
        for name,rs in rates.items():
            adder = sum if audit else fsum
            a,b = (adder(x[j] for x in rs.values())/len(rs) for j in (0,1))
            out[name] = dict(s2=a,s3=b,d=a*a-b)
        grammar_close = all(abs(out['NATIVE'][k]-out['GRAMMAR'][k])<=.05 for k in ('s2','s3','d'))
        alphabet_miss = abs(out['NATIVE']['d']-out['ALPHABET']['d'])>.05
        summary[s] = dict(moments=out,group_rates=rates,expected_counts=expected,
                          grammar_close=grammar_close,alphabet_miss=alphabet_miss)
    return result | dict(summary=summary)


def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned=False,limits=(200,20)):
    accept,alphabetical = structure.grammar_view(dfa,audit,owned)
    entries,policy = prior.read_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v,records in entries.items():
        rows,ledger,coverage,native = project(records,accept,alphabetical,audit,budget)
        gate = support(native,limits)
        views[v] = dict(lines=ledger,support=gate,coverage={g:dict(c) for g,c in sorted(coverage.items())},
                        native={s:{g:dict(sorted(c.items())) for g,c in sorted(x.items())} for s,x in native.items()})
        prepared[v] = rows,native,coverage
        checkpoint(dict(stage='GRAMMAR_RUN_SUPPORT',view=v,support=gate))
    if not all(d['support']['i']['passes'] for d in views.values()):
        return dict(outcome='UNASSESSABLE_GRAMMAR_RUN_SUPPORT',views=views,source_policy_counts=policy)
    for v,(rows,native,coverage) in prepared.items():
        p,receipt = fitted(rows,dfa,audit,budget)
        filtered = {s:n for s,n in native.items() if views[v]['support'][s]['passes']}
        results = evaluate_view(rows,filtered,coverage,p,audit,budget)
        exact = [[f,s,k,[[n,str(r['acceptance']),list(map(str,r['reward'])) if r['reward'] is not None else None]
                         for n,r in sorted(d.items())]] for (f,s,k),d in sorted(p.items())]
        views[v].update(results,exact_predictions=exact,training=receipt,
                        word_receipts=[{k:x for k,x in r.items() if k!='word'} |
                                       dict(word_sha256=edits.word_hash(r['word']),length=len(r['word'])) for r in rows])
        checkpoint(dict(stage='GRAMMAR_RUN_EXPECTATIONS_COMPLETE',view=v))
    if any(d['unsupported_grammar_lengths'] for d in views.values()):
        outcome = 'UNASSESSABLE_GRAMMAR_LENGTH_SUPPORT'
    elif all(Fraction(d['grammar_coverage_exact'])>=Fraction(9,10) and
             d['summary']['i'].get('grammar_close') and d['summary']['i'].get('alphabet_miss') for d in views.values()):
        outcome = 'FIXED_GRAMMAR_ACCOUNTS_FOR_LITERAL_I_MOMENTS'
    else:
        outcome = 'FIXED_GRAMMAR_RUN_CRITERION_NOT_MET'
    return dict(outcome=outcome,views=views,source_policy_counts=policy)


def toy_dfa(words,alphabet):
    transitions,accepting = [{}],[False]
    for word in words:
        s = 0
        for c in word:
            if c not in transitions[s]:
                transitions[s][c] = len(transitions)
                transitions.append({})
                accepting.append(False)
            s = transitions[s][c]
        accepting[s] = True
    return dict(root=0,transitions=transitions,accepting=accepting,dfa_states=len(accepting),
                alphabet=alphabet,length_bounds=[0,max(map(len,words))])


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        alphabet = ['a','e','i']
        accepted = ['a','ai','aii','ii','iia','iaa','eee','aai','eaa','aaaa','aiiee','iiie','eii','eiie','eeeeee']
        dfa = toy_dfa(accepted,alphabet)
        weights,scale = model.fit(accepted,alphabet)
        noop = lambda *args:None
        for law in ('ALPHABET','GRAMMAR'):
            tr,ac = ([{a:0 for a in alphabet}],[True]) if law=='ALPHABET' else (dfa['transitions'],dfa['accepting'])
            p = model.distribution(tr,ac,weights,scale,'i',4,False,noop)
            assert p==model.distribution(tr,ac,weights,scale,'i',4,True,noop)
            for length in range(1,5):
                words = [''.join(seq) for seq in product(alphabet,repeat=length)]
                exact = [0,0,0,0]
                for w in words:
                    if law=='GRAMMAR' and w not in accepted:
                        continue
                    weight = prod(weights[a][b] for a,b in zip(('',*w),w))
                    exact[0] += weight
                    for s,_,n in prior.prior.word_runs(w,True):
                        if s=='i':
                            for k in range(1,min(n,3)+1):
                                exact[k] += weight
                assert p[length]['acceptance']==Fraction(exact[0],scale**length)
                assert p[length]['reward']==[Fraction(x,exact[0]) for x in exact[1:]]
        raw,split,folds = prior.prior.fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        d = folder+'/toy_dfa.json'
        base.write(d,dfa)
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),structure.read_archive(d,base.sha(d),True),
                         split,folds,audit,noop,noop,True,(1,1))
            assert all(not v['unsupported_grammar_lengths'] for v in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,dfa,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_GRAMMAR_RUN_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,exhaustive_weighted_words=True,
                      independent_exact_run_reward_reconstruction=True,exact_grammar_mass=True,
                      gzip_json_lines_and_dfa_json=True,support_refusal=True,complete_candidate=True,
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
    for path in (REG,PROTOCOL,'tools/E1632.py','src/statistics/grammar_run_expectations.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress, (
                ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def read(path,dfa):
                budget()
                assert path in SOURCE and path not in consumed
                journal.write(encode(dict(path=path,sha256=SOURCE[path])))
                journal.flush()
                consumed.append(path)
                return structure.read_archive(path,SOURCE[path],True) if dfa else edits.read_archive(path,SOURCE[path],True)

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            dfa = read(DFA,True)
            raw = read(next(iter(prior.SOURCE)),False)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,dfa,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
