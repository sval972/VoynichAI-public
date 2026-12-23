"""Attain the sharp minimum i/e co-presence with fixed piece marginals."""

from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1647 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.working_set, prior.finalize
OUT = 'results/E1648'
REG = 'data/metadata/E1648_registration.json'
PROTOCOL = 'experiments/E1648_MINIMUM_SIGN_PRESENCE_PROTOCOL.md'
WIDTH_SHA = 'ec1fbe10d4fa678a2c0f62012d0219e8a3966c73d85649c886c32fc0fd81ba4a'
SOURCES = {
    'producer':{'results/E1644/producer.json.gz':WIDTH_SHA,
                'results/E1647/producer.json.gz':'91bcbe401b21519f196182af7be455f94f4fd4f40ae00e0338753ca492b98d47'},
    'auditor':{'results/E1644/auditor_candidate.json.gz':WIDTH_SHA,
               'results/E1647/auditor_candidate.json.gz':'0d3342623bc75de10206b5cecdd4ab418a234e49b594fe3c2dadcb900db082a6'},
}
LABELS = ('NEITHER','I_ONLY','E_ONLY','BOTH')


def common_category(pieces):
    p = max(x[1]+x[3] for x in pieces)
    q = max(x[2]+x[3] for x in pieces)
    r = max(x[3] for x in pieces)
    a = max(1-x[0] for x in pieces)
    crossing = p+q-1
    both = max(r,crossing)
    only_i,only_e = p-both,q-both
    only_i += max(0,a-both-only_i-only_e)
    n = 1-both-only_i-only_e
    target = n,only_i,only_e,both
    assert sum(target)==1 and min(target)>=0
    return target,'WITHIN_PIECE' if r>=crossing else 'CROSS_PIECE_FORCED'


def transport(piece,target):
    rows = [[Fraction() for _ in LABELS] for _ in LABELS]
    rows[3][3] = piece[3]
    for i in (1,2):
        rows[i][i] = min(piece[i],target[i])
        rows[i][3] = piece[i]-rows[i][i]
    rows[0] = [v-sum(rows[j][i] for j in (1,2,3)) for i,v in enumerate(target)]
    assert min(rows[0])>=0
    assert tuple(map(sum,rows))==tuple(piece)
    assert tuple(sum(col) for col in zip(*rows,strict=True))==target
    assert all(not v or i|j==j for i,row in enumerate(rows) for j,v in enumerate(row))
    return rows


def minimum(pieces,audit):
    target,kind = common_category(pieces)
    couplings = [transport(p,target) for p in pieces]
    overall = [Fraction() for _ in LABELS]
    for j,p in enumerate(target):
        if p:
            parts = [[row[j]/p for row in t] for t in couplings]
            expected = prior.union(parts,audit)
            for i,v in enumerate(expected):
                overall[i] += p*v
    assert sum(overall)==1 and min(overall)>=0 and overall[3]==target[3]
    return tuple(overall),kind


def width_rates(width_view,sign_view,audit,budget):
    categories = {}
    for (f,shape),p in sign_view['piece_categories']:
        k = f,tuple(shape)
        assert k not in categories
        categories[k] = tuple(map(Fraction,p))
        assert sum(categories[k])==1 and min(categories[k])>=0
    output,cache,details = {},{},[]
    for k,plans in width_view['menus']:
        budget()
        fold,role,length = k
        n = sum(c for _,c,*_ in plans)
        rates = {law:[Fraction() for _ in LABELS] for law in ('RESET','MINIMUM')}
        causes = Counter()
        for vector,count,*_ in plans:
            assert count>0 and sum(vector)==length and min(vector)>0
            shapes = prior.prior.model.shapes(role,vector)
            key = fold,tuple(shapes)
            if key not in cache:
                pieces = [categories[fold,shape] for shape in shapes]
                lower,kind = minimum(pieces,audit)
                cache[key] = dict(RESET=prior.union(pieces,audit),MINIMUM=lower),kind
            values,kind = cache[key]
            w = Fraction(count,n)
            causes[kind] += w
            for law,p in values.items():
                for i,x in enumerate(p):
                    rates[law][i] += w*x
        assert sum(causes.values())==1 and all(sum(x)==1 for x in rates.values())
        output[tuple(k)] = rates
        details.append(dict(slot=k,counts=n,causes={z:str(x) for z,x in sorted(causes.items())},
                            exact={z:list(map(str,x)) for z,x in rates.items()}))
    return output,details


def evaluate_view(width,sign,index,audit,budget):
    assert width['identities']==sign['identities'] and width['training']==sign['training']
    assert width['support']['passes'] and sign['support']['ALL']['passes']
    slots,details = width_rates(width,sign,audit,budget)
    groups,original = width['groups'],sign['presence']['groups']
    assert groups.keys()==original.keys()
    all_rates = {}
    for g,w in sorted(groups.items()):
        budget()
        r = original[g]
        n = w['words']
        assert n==r['words']==sum(r['observed'])==sum(c for _,c in w['slots'])
        fitted = {law:[Fraction() for _ in LABELS] for law in ('RESET','MINIMUM')}
        for k,m in w['slots']:
            for law,p in slots[tuple(k)].items():
                for j,q in enumerate(p):
                    fitted[law][j] += m*q
        assert list(map(str,fitted['RESET']))==r['fitted']['RESET']
        all_rates[g] = dict(words=n,OBSERVED=[Fraction(q,n)*1000 for q in r['observed']],
                            **{law:[1000*q/n for q in p] for law,p in fitted.items()})
    pooled = {law:[sum(r[law][j] for r in all_rates.values())/len(all_rates) for j in range(4)]
              for law in ('OBSERVED','RESET','MINIMUM')}
    assert list(map(str,pooled['OBSERVED']))==sign['presence']['observed']
    assert list(map(str,pooled['RESET']))==sign['presence']['laws']['RESET']['rates']
    fit,lower,obs = (pooled[k][3] for k in ('RESET','MINIMUM','OBSERVED'))
    boot = base.reference_bootstrap if audit else base.bootstrap
    sample = [dict(group=g,glyphs=1,gain_bits=float(v['MINIMUM'][3]-v['OBSERVED'][3])) for g,v in all_rates.items()]
    summary = boot(sample,1648000+index)
    summary['summary']['negative_groups'] = sum(v['MINIMUM'][3]<v['OBSERVED'][3] for v in all_rates.values())
    feasible = lower<=obs<=fit
    mixture = None
    if feasible:
        t = (fit-obs)/(fit-lower) if fit>lower else Fraction()
        joined = [t*a+(1-t)*b for a,b in zip(pooled['MINIMUM'],pooled['RESET'],strict=True)]
        assert joined[3]==obs
        truth = pooled['OBSERVED']
        mixture = dict(extreme_mass_exact=str(t),rates=list(map(str,joined)),
                       individual_error=[str(joined[i]+obs-truth[i]-truth[3]) for i in (1,2)])
    return dict(exact={k:list(map(str,p)) for k,p in pooled.items()},
                groups={g:dict(words=d['words'],**{k:list(map(str,p)) for k,p in d.items() if k!='words'})
                        for g,d in all_rates.items()},
                details=details,bootstrap=summary,feasible=feasible,mixture=mixture,
                obstruction=lower-obs>5 and summary['summary']['low']>1e-10)


def evaluate(width,sign,audit,budget,checkpoint):
    assert width['outcome']=='BOTH_POINTS_FEASIBLE_WITH_FREE_WIDTHS'
    assert sign['outcome']=='UNRESOLVED_WORD_SIGN_LAW'
    assert set(width['views'])==set(sign['views'])==set(edits.VIEWS)
    views = {}
    for i,v in enumerate(edits.VIEWS):
        d = evaluate_view(width['views'][v],sign['views'][v],i,audit,budget)
        views[v] = d
        checkpoint(dict(stage='MINIMUM_SIGN_VIEW',view=v,feasible=d['feasible'],obstruction=d['obstruction']))
    if all(d['obstruction'] for d in views.values()):
        outcome = 'BOTH_RATE_BELOW_ARBITRARY_COUPLING'
    elif all(d['feasible'] for d in views.values()):
        outcome = 'BOTH_RATE_ATTAINABLE_WITH_ARBITRARY_COUPLING'
    else:
        outcome = 'UNRESOLVED_ARBITRARY_SIGN_PRESENCE'
    return dict(outcome=outcome,views=views)


def fixture():
    k = [0,'BODY',2]
    groups = {f'owned-{j}':dict(words=100,slots=[[k,100]]) for j in range(2)}
    w = dict(identities=[dict(locus='owned')],training={'0':{}},support=dict(passes=True),
             groups=groups,menus=[[k,[[[1,1],1,'1','0','1/2']]]])
    p = ('0','1/2','1/2','0')
    s = dict(identities=w['identities'],training=w['training'],support=dict(ALL=dict(passes=True)),
             piece_categories=[[[0,['BODY',role,1]],p] for role in ('FIRST','LAST')],
             presence=dict(observed=['0','490','490','20'],
                           laws=dict(RESET=dict(rates=['0','250','250','500'])),
                           groups={g:dict(words=100,observed=[0,49,49,2],
                                          fitted=dict(RESET=['0','25','25','50'])) for g in groups}))
    return (dict(outcome='BOTH_POINTS_FEASIBLE_WITH_FREE_WIDTHS',views={v:w for v in edits.VIEWS}),
            dict(outcome='UNRESOLVED_WORD_SIGN_LAW',views={v:s for v in edits.VIEWS}))


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        items = list(combinations_with_replacement(range(4),2))
        for count in (2,3):
            for xs in product(items,repeat=count):
                p = [[Fraction(x.count(k),2) for k in range(4)] for x in xs]
                truth = min(sum(1 for r in zip(xs[0],*rest,strict=True) if (r[0]|r[1]|(r[2] if count==3 else 0))==3)
                            for rest in product(*(set(permutations(x)) for x in xs[1:])))
                a,_ = minimum(p,False)
                b,_ = minimum(p,True)
                assert a==b and a[3]==Fraction(truth,2)
        raw = fixture()
        paths = [folder+'/width.json.gz',folder+'/sign.json.gz']
        for p,r in zip(paths,raw,strict=True):
            with (ROOT/p).open('xb') as s:
                s.write(gzip.compress(encode(r),mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            x = [json.loads(edits.archive.read_once(p,base.sha(p),cap=16*1024**2)) for p in paths]
            r = evaluate(*x,audit,noop,noop)
            assert r['outcome']=='BOTH_RATE_ATTAINABLE_WITH_ARBITRARY_COUPLING'
            assert all(v['mixture']['extreme_mass_exact']=='24/25' for v in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        invalid = raw[1] | dict(outcome='WRONG_SCOPE')
        try:
            evaluate(raw[0],invalid,False,noop,noop)
        except AssertionError:
            pass
        else:
            raise AssertionError('Scope guard failed')
        checks = dict(status='PASS',source_payload_reads=0,exhaustive_small_couplings=True,
                      exact_constructive_transport=True,independent_category_union=True,
                      exact_mixture=True,scope_refusal=True,complete_candidate=True,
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
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1648.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES[phase],role='DERIVED_TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak<512*1024**2, 'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            inputs = []
            for path,digest in SOURCES[phase].items():
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                inputs.append(json.loads(edits.archive.read_once(path,digest,cap=16*1024**2)))
            result = evaluate(*inputs,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
