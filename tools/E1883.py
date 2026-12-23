"""Bound normal-versus-swapped direction over recorded alternatives."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1852 as recorded, E1874 as orientation, E1879 as prior, E1881 as nested_reading

base,page,edits,aligned,encode = recorded.base,recorded.page,recorded.edits,recorded.aligned,recorded.encode
fused,spelling,effects = orientation.fused,orientation.spelling,orientation.effects
SOURCE = recorded.SOURCE
OUT = 'results/E1883'
REG = 'data/metadata/E1883_registration.json'
PROTOCOL = 'experiments/E1883_DIRECTIONAL_ROBUSTNESS_PROTOCOL.md'
CODE = 'tools/E1883.py'
FITS,PANELS,WITNESSES = recorded.FITS,recorded.PANELS,recorded.WITNESSES
SCALE = 1000000
ERROR = .5/SCALE


group_panel = nested_reading.group_panel


def contribution(form,stock,model,tuning):
    words,widths = form
    assert len(words)==len(widths)
    count = total = 0
    for w in words[1:-1]:
        if w in stock:
            continue
        base_prob,normal,swapped,_ = model.probabilities(w)
        a = fused.mix(base_prob,normal,tuning[0]['weight'])
        b = fused.mix(base_prob,swapped,tuning[1]['weight'])
        count += 1
        total += round((log2(a)-log2(b))*SCALE)
    return count,F(total)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    pages,forms,scope,counts = recorded.complete_choices(raw,entries,split,folds,audit,budget,owned)
    assert counts==policy
    views = {}
    for i,v in enumerate(FITS):
        rows = spelling.project(entries[v],audit,budget)
        panels = {k:defaultdict(list) for k in PANELS}
        fitting = {}
        for f,pack in sorted(pages.items()):
            budget()
            train = [r for r in rows if r['fold']!=f]
            stock = {w for r in entries[v].values() if r['fold']!=f for w in r['tokens']}
            assert not ({r['group'] for r in train}&{g for g,p in pack})
            tuning = orientation.tune(train,audit,budget)
            model = orientation.OrientationLaw(train,audit)
            evaluated = 0
            for (g,p),loci in sorted(pack.items()):
                budget()
                for l,new,options in sorted(loci):
                    tags = [(tag,contribution(forms[tag][l],stock,model,tuning)) for tag in options]
                    row = l,new,tags
                    panels['COMBINED'][g].append(row)
                    if new:
                        panels['NEW_ONLY'][g].append(row)
                    evaluated += 1
            fitting[str(f)] = dict(fitting_words=len(train),stock_types=len(stock),tuning=tuning,loci=evaluated)
            checkpoint(dict(fit=v,fold=f,loci=evaluated,fitting_words=len(train),weights=[x['weight'] for x in tuning]))
        for j,k in enumerate(PANELS):
            z = group_panel(panels[k],1883000+10*i+j,audit)
            views[v+'_'+k] = z|dict(training=fitting)
            checkpoint(dict(fit=v,panel=k,groups=z['groups'],guaranteed=z['guaranteed'],support=z['support']))
    def verdict(panel):
        relevant = [v for k,v in views.items() if k.endswith(panel)]
        if not all(v['support'] for v in relevant):
            return 'UNASSESSABLE'
        if all(v['flags']['MIXED']['positive'] for v in relevant):
            return 'MIXED_POSITIVE'
        if all(v['flags']['ZL_SPACING']['positive'] for v in relevant):
            return 'SPACING_POSITIVE'
        return 'OPEN'
    state = verdict('COMBINED')
    return dict(outcome='DIRECTIONAL_READING_'+state,decision=dict(status=state,new_only=verdict('NEW_ONLY')),
                views=views,scope=scope,source_policy_counts=policy,numerical_bound=ERROR)


def qualify():
    nested_reading.qualify()
    class Toy:
        def probabilities(self,w):
            assert w=='new'
            return .125,.5,.25,.125
    assert contribution((['first','new','last'],[1,1,1]),set(),Toy(),[dict(weight=1)]*3)==(1,F(SCALE))


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in recorded.fixture():
        words = list(row['tokens'])
        words[1] = 'zzzz'+alphabet[row['fold']]+words[1]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        assert len(r['views'])==4 and r['scope']['new_uncertain_tail']>100
        assert all(p['guaranteed'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['nested exact reading-set extrema','independent normal-versus-swapped score and certificates','source spans and novel body isolation','both complete invented phases']))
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
