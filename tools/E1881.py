"""Separate same-letter spacing and witness switching in reading bounds."""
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
from tools import E1852 as recorded, E1874 as orientation, E1879 as prior

base,page,edits,aligned,encode = recorded.base,recorded.page,recorded.edits,recorded.aligned,recorded.encode
fused,spelling,effects = orientation.fused,orientation.spelling,orientation.effects
SOURCE = recorded.SOURCE
OUT = 'results/E1881'
REG = 'data/metadata/E1881_registration.json'
PROTOCOL = 'experiments/E1881_SPACING_VERSUS_WITNESS_BOUNDS_PROTOCOL.md'
CODE = 'tools/E1881.py'
FITS,PANELS,WITNESSES = recorded.FITS,recorded.PANELS,recorded.WITNESSES
SCALE = 1000000
ERROR = .5/SCALE


SETS = ('ZL_SPACING','GROUP_WITNESS','MIXED')
contribution = prior.contribution


def certificate(rows,upper,audit):
    states = [[v for _,v in z] for _,_,z in rows]
    q,steps,indices,n = prior.optimum(states,upper,audit)
    selections = [(l,z[i][0]) for (l,_,z),i in zip(rows,indices,strict=True)]
    return q,dict(rate=float(q/SCALE),quantized_ratio=str(q),steps=steps,scored=n,
                  choices=selections,choices_sha=sha256(encode(selections)).hexdigest())


def nested(rows,audit):
    zl = [(l,n,[(k,v) for k,v in z if k!='IT_EVA']) for l,n,z in rows]
    it = [(l,n,[(k,v) for k,v in z if k=='IT_EVA']) for l,n,z in rows]
    result = {}
    for high,side,choose in ((False,'LOWER',min),(True,'UPPER',max)):
        a,b,c = [certificate(x,high,audit) for x in (zl,it,rows)]
        coherent = choose((a,b),key=lambda x:x[0])
        assert c[0]>=coherent[0]>=a[0] if high else c[0]<=coherent[0]<=a[0]
        for name,cert in zip(SETS,(a,coherent,c),strict=True):
            result[name+'_'+side] = cert[1]
    return result


def group_panel(groups,seed,audit):
    ledger,excluded = {},{}
    for g,rows in sorted(groups.items()):
        minimum = sum(min(n for _,(n,_) in z) for _,_,z in rows)
        if not minimum:
            excluded[g] = len(rows)
            continue
        ledger[g] = dict(guaranteed=minimum,new=sum(n for _,n,_ in rows),loci=len(rows),
                         certificates=nested(rows,audit))
    new = sum(z['new'] for z in ledger.values())
    words = sum(z['guaranteed'] for z in ledger.values())
    support = len(ledger)>=20 and words>=100 and new>=75
    out = dict(groups=len(ledger),guaranteed=words,new_loci=new,support=support,excluded=excluded,ledger=ledger)
    if len(ledger)<2:
        return out
    names = [k+'_'+j for k in SETS for j in ('LOWER','UPPER')]
    values = {k:{g:z['certificates'][k]['rate'] for g,z in ledger.items()} for k in names}
    for i,k in enumerate(SETS[1:]):
        prev = values[SETS[i]+'_LOWER']
        new = values[k+'_LOWER']
        values['LOWER_LOSS_'+k] = {g:prev[g]-new[g] for g in ledger}
    stats = {k:effects.effect(z,seed,audit)[0] for k,z in values.items()}
    flags = {}
    for k in SETS:
        z = stats[k+'_LOWER']
        flags[k] = dict(point_reversal=z['mean']<-ERROR,
                        positive=min(z['mean'],*z['deletion'])>.025+ERROR and z['range'][0]>ERROR,
                        robust_negative=max(z['mean'],*z['deletion'],z['range'][1])<-.025-ERROR)
    return out|dict(effects=stats,flags=flags)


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
            z = group_panel(panels[k],1881000+10*i+j,audit)
            views[v+'_'+k] = z|dict(training=fitting)
            checkpoint(dict(fit=v,panel=k,groups=z['groups'],guaranteed=z['guaranteed'],support=z['support']))
    def verdict(panel):
        relevant = [v for k,v in views.items() if k.endswith(panel)]
        if not all(v['support'] for v in relevant):
            return 'UNASSESSABLE'
        checks = [v['flags'] for v in relevant]
        if all(z['ZL_SPACING']['point_reversal'] for z in checks):
            return 'SPACING_SUFFICIENT'
        if all(z['MIXED']['point_reversal'] and z['GROUP_WITNESS']['positive'] for z in checks):
            return 'WITHIN_GROUP_SWITCH_NEEDED'
        if all(z['MIXED']['point_reversal'] and z['ZL_SPACING']['positive'] for z in checks):
            return 'WITNESS_CHANGE_NEEDED'
        return 'OPEN'
    state = verdict('COMBINED')
    return dict(outcome='NESTED_READING_'+state,decision=dict(status=state,new_only=verdict('NEW_ONLY')),
                views=views,scope=scope,source_policy_counts=policy,numerical_bound=ERROR)


def qualify():
    prior.qualify()
    rows = [('common',False,[('ZL_EVA',(1,F(4))),('IT_EVA',(1,F(-3)))]),
            ('new',True,[('JOIN',(1,F(-2))),('SPLIT',(2,F(2))),('IT_EVA',(1,F(4)))])]
    for audit in (False,True):
        z = nested(rows,audit)
        assert [F(z[n+'_LOWER']['quantized_ratio']) for n in SETS]==[F(1),F(1,2),F(-5,2)]
        assert [F(z[n+'_UPPER']['quantized_ratio']) for n in SETS]==[F(2),F(2),F(4)]
        assert z['GROUP_WITNESS_LOWER']['choices']==[('common','IT_EVA'),('new','IT_EVA')]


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
        checks=['nested exact reading-set extrema','independent ratio selection and witness certificates','source spans and novel body isolation','both complete invented phases']))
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
