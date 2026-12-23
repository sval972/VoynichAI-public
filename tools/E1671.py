"""Separate stock-membership and spelling-choice likelihoods."""
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from math import fsum, log, log1p, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1670 as prior

base,edits,model,encode = prior.base,prior.edits,prior.model,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1671'
REG = 'data/metadata/E1671_registration.json'
PROTOCOL = 'experiments/E1671_MEMBERSHIP_AND_SPELLING_PROTOCOL.md'
CODE = 'tools/E1671.py'
COHORTS = ('ALL','KNOWN','NOVEL')
EXPECTED = {'ZL_EVA':(3047,816),'IT_EVA':(7704,1850)}


def total(values,audit):
    if audit:
        with localcontext() as ctx:
            ctx.prec = 50
            return float(sum(Decimal(v.numerator)/Decimal(v.denominator) for v in values))
    return fsum(map(float,values))


def masses(role,stock,table,audit,budget):
    baseline = []
    active = {k:Fraction() for k in prior.ACTIVE}
    for i,w in enumerate(sorted(stock.words)):
        if i%128==0:
            budget()
        baseline.append(model.baseline(role,w,table,audit))
        probabilities,_ = stock.probabilities(w)
        for k,v in probabilities.items():
            active[k] += v
    b = total(baseline,audit)
    p = {k:(1-float(model.ACTIVE))*b+float(model.ACTIVE*v) for k,v in active.items()} | dict(BASE=b)
    assert all(0<v<1 for v in p.values()), 'DEGENERATE_MEMBERSHIP_MASS'
    return p,active


def decompose(original,membership,known):
    branch = {k:v if known else 1-v for k,v in membership.items()}
    gate = {k:log2(v) if known else log1p(-v)/log(2) for k,v in membership.items()}
    logs = {k:log2(p.numerator)-log2(p.denominator) for k,p in original.items()}
    conditional = {k:logs[k]-gate[k] for k in logs}
    assert all(abs(conditional[k]-log2(float(original[k])/branch[k]))<1e-10 for k in original)
    assert all(abs(logs[k]-conditional[k]-gate[k])<1e-10 for k in original)
    common = {k:gate['BASE']+v for k,v in conditional.items()}
    hybrid = common['SPLICE' if known else 'EDIT2']
    return logs,gate,conditional,common,hybrid


def metrics(rows,audit,index):
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    out = {}
    for j,label in enumerate(COHORTS):
        groups = defaultdict(list)
        for row in rows:
            if label=='ALL' or (label=='NOVEL')==row['novel']:
                groups[row['group']].append(row)
        contrasts = {}
        for name in ('full','membership','conditional',*(f'hybrid-{k}' for k in prior.LAWS)):
            if name.startswith('hybrid-') and label!='ALL':
                continue
            table = [dict(group=g,glyphs=len(x),gain_bits=fsum(r['differences'][name] for r in x))
                     for g,x in sorted(groups.items())]
            contrasts[name] = bootstrap(table,1671000+3*index+j)
        calibration = {k:fsum(fsum(r['brier'][k] for r in x)/len(x) for x in groups.values())/len(groups)
                       for k in prior.LAWS}
        out[label] = dict(contrasts=contrasts,membership_brier=calibration)
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,ledger,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
        novel = sum(r['novel'] for _,r,_ in queries)
        assert owned or (len(queries),novel)==EXPECTED[v]
        cohorts = {}
        for label in COHORTS:
            group = [r for _,r,_ in queries if label=='ALL' or (label=='NOVEL')==r['novel']]
            cohorts[label] = dict(words=len(group),groups=len({r['group'] for r in group}))
        views[v] = dict(support=cohorts,coverage=coverage,identities=ledger,rejected=rejected,stocks=roster)
        prepared[v] = queries,tables,stocks
        checkpoint(dict(view=v,support=cohorts))
    for v,d in views.items():
        for c,n,g in (('KNOWN',120,20),('NOVEL',50,12)):
            support = d['support'][c]
            if support['words']<n or support['groups']<g:
                return dict(outcome='UNASSESSABLE_MEMBERSHIP_SUPPORT',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        queries,tables,stocks = prepared[v]
        fitted,rows,compact = {},[],[]
        for word,r,key in queries:
            budget()
            role,fold = r['role'],r['fold']
            slot = (role,*key)
            if slot not in fitted:
                fitted[slot] = masses(role,stocks[key],tables[fold],audit,budget)
            known = not r['novel']
            q,_ = fitted[slot]
            assert (word in stocks[key].words)==known
            b = model.baseline(role,word,tables[fold],audit)
            operation,_ = stocks[key].probabilities(word)
            p = {k:(1-model.ACTIVE)*b+model.ACTIVE*a for k,a in operation.items()} | dict(BASE=b)
            full,gate,conditional,common,hybrid = decompose(p,q,known)
            differences = {name:column['SPLICE']-column['EDIT2'] for name,column in
                           (('full',full),('membership',gate),('conditional',conditional))}
            assert abs(differences['full']-differences['membership']-differences['conditional'])<1e-10
            differences.update({f'hybrid-{k}':hybrid-common[k] for k in prior.LAWS})
            rows.append(dict(group=r['group'],novel=not known,differences=differences,
                             brier={k:(x-int(known))**2 for k,x in q.items()}))
            compact.append([r['locus'],r['position'],r['group'],r['word_sha256'],list(slot),known,
                            [full[k] for k in prior.LAWS]])
        views[v].update(cohorts=metrics(rows,audit,i),rows=compact,
                        row_fields=['locus','position','group','word_sha256','slot','known','original_log2'],
                        law_order=prior.LAWS,
                        slot_mass=[[list(k),q,{law:str(m) for law,m in a.items()}] for k,(q,a) in sorted(fitted.items())])
        checkpoint(dict(view=v,scored=len(rows),distinct_slots=len(fitted)))
    def wins(view,cohort,contrast,sign=1):
        c = view['cohorts'][cohort]['contrasts'][contrast]['summary']
        return sign*c['mean']>.02 and sign*c['low' if sign==1 else 'high']>1e-10
    specialization = all(wins(v,'KNOWN','conditional') and wins(v,'NOVEL','conditional',-1) for v in views.values())
    hybrid = all(wins(v,'ALL',f'hybrid-{law}') for v in views.values() for law in prior.LAWS)
    outcome = ('SPECIALIZATION_AND_HYBRID' if specialization and hybrid else
               'CONDITIONAL_SPECIALIZATION' if specialization else 'HYBRID_WINS' if hybrid else 'UNRESOLVED_MEMBERSHIP_DECOMPOSITION')
    return dict(outcome=outcome,specialization=specialization,hybrid=hybrid,views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.previous.prior.prior.prior.working_set())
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
        return prior.previous.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    p = dict(BASE=[Fraction(1,4)]*4,EDIT1=[Fraction(1,4)]*4,
             EDIT2=[Fraction(x,10) for x in (2,4,1,3)],SPLICE=[Fraction(x,10) for x in (3,4,2,1)])
    q = {k:float(sum(v[:2])) for k,v in p.items()}
    assert q['BASE']==.5 and q['SPLICE']==.7
    hybrid = []
    for i in range(4):
        original = {k:v[i] for k,v in p.items()}
        full,gate,cond,common,h = decompose(original,q,i<2)
        assert abs(full['BASE']-common['BASE'])<1e-12
        assert abs(full['SPLICE']-gate['SPLICE']-cond['SPLICE'])<1e-12
        hybrid.append(2**h)
    assert abs(sum(hybrid)-1)<1e-12
    ratios = [Fraction(2,9),Fraction(7,301),Fraction(119,1001)]
    assert abs(total(ratios,False)-total(ratios,True))<1e-15
    for mass in (Fraction(1,10**24),Fraction(1)-Fraction(1,2**50)):
        for known in (False,True):
            p = {law:(mass if known else 1-mass)/2 for law in prior.LAWS}
            q = dict.fromkeys(prior.LAWS,float(mass))
            assert abs(decompose(p,q,known)[2]['BASE']+1)<1e-10


def fixture():
    for row,split,folds in prior.fixture():
        length = len(row['tokens'][-1])
        word = 'a'+'o'*(length-2)+'d'
        codes = ['A'+'123456789abcdefghijklmnopq'[model.ALPHABET.index(c)] for c in word]
        spans = [dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(codes)]
        yield row | dict(tokens=[*row['tokens'][:-1],word],units=[*row['units'][:-1],codes],
                         spans=[*row['spans'][:-1],spans]),split,folds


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
    assert sum(len(v['rows']) for v in r['views'].values())==17676
    assert all(v['support']['KNOWN']['words']>=120 and v['support']['NOVEL']['words']>=50 for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['finite complete hybrid normalization','binary and conditional score identity','independent membership summation',
                'known and novel stock','17,676 full-size rows','actual gzip and complete audit']))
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
    split,folds = base.load(prior.owned_source.SPLIT),base.load(prior.owned_source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
