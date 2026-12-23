"""Forecast exact final width with a signed, normalized interior-rank tilt."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
from typing import NamedTuple
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1980 as prior

base, page, encode, markers = prior.base, prior.page, prior.encode, prior.markers
SOURCE, WITNESSES, MAPS = prior.SOURCE, prior.WITNESSES, prior.WIDTH_MAPS
OUT = "results/E1982"
REG = "data/metadata/E1982_registration.json"
PROTOCOL = "experiments/E1982_HELD_FINAL_WIDTH_PROTOCOL.md"
CODE = "tools/E1982.py"
ARMS = ("BASE", "COMPENSATE", "SHARE")
CONTRASTS = ("COMPENSATE_MINUS_BASE", "SHARE_MINUS_BASE", "COMPENSATE_MINUS_SHARE")


class Line(NamedTuple):
    locus: str
    widths: tuple

    @property
    def body(self):
        return sum(self.widths[:-1])

    @property
    def final(self):
        return self.widths[-1]


class Law:
    def __init__(self, explicit=None, geo=F(1)):
        self.explicit = {} if explicit is None else explicit
        self.geo = geo

    def blend(self, stock, mass):
        n = stock.total()+mass
        return Law({w:(mass*self.explicit.get(w,F(0))+stock[w])/n
                    for w in self.explicit.keys()|stock.keys()}, self.geo*mass/n)

    def prob(self,w):
        return self.explicit.get(w,0)+self.geo*F(1,2**w)

    def rank(self,w):
        below = self.geo*(1-F(1,2**(w-1)))
        below += sum(v for k,v in self.explicit.items() if k<w)
        return 2*below+self.prob(w)-1

    def limit(self):
        return max(self.explicit,default=0)

    def grouped_rank(self,w):
        m = self.limit()
        if w>m:
            return 1-self.geo*F(1,2**m)
        return self.rank(w)

    def moments(self,audit):
        m = self.limit()
        tail = self.geo*F(1,2**m)
        prob = [self.prob(w) for w in range(1,m+1)]+[tail]
        assert sum(prob)==1
        if audit:
            ranks = [2*sum(prob[:i])+p-1 for i,p in enumerate(prob)]
        else:
            ranks, cdf = [], F(0)
            for p in prob:
                ranks.append(2*cdf+p-1)
                cdf += p
        values = [*range(1,m+1),m+2]
        assert sum(p*r for p,r in zip(prob,ranks,strict=True))==0
        means = [x*p for x,p in zip(values,prob,strict=True)]
        return sum(means),sum(p*r for p,r in zip(means,ranks,strict=True))


class Stocks:
    def __init__(self, groups):
        self.body, self.final = Counter(), Counter()
        self.conditional = defaultdict(lambda:[Counter(),Counter()])
        for strata in groups:
            for (_,k), lines in strata.items():
                body_here,final_here = self.conditional[k]
                for line in lines:
                    self.body[line.body] += 1
                    self.final[line.final] += 1
                    body_here[line.body] += 1
                    final_here[line.final] += 1

    def at_count(self,k,exclude):
        cb,cf = self.conditional.get(k,(Counter(),Counter()))
        eb,ef = exclude.conditional.get(k,(Counter(),Counter()))
        b = Law().blend(self.body-exclude.body,1).blend(cb-eb,20)
        f = Law().blend(self.final-exclude.final,1).blend(cf-ef,20)
        return b,f


def parse_view(lines, map_index, audit):
    by_group = defaultdict(lambda:defaultdict(list))
    folds = {}
    lengths, slots = 0, 0
    for locus,r in sorted(lines.items()):
        group = r["group"]
        assert folds.setdefault(group,r["fold"])==r["fold"]
        if map_index==0:
            vals = tuple(map(len,r["tokens"][1:]))
        else:
            vals = tuple(r["counts"][1:] if audit else map(len,r["units"][1:]))
        by_group[group][r["page"],len(vals)+1].append(Line(locus,vals))
        lengths+=1
        slots+=len(vals)
    return {g:dict(sorted(x.items())) for g,x in sorted(by_group.items())},folds,[lengths,slots]


def line_features(line, donors, broad, audit, score):
    if audit:
        # Independently construct the other-row stock by explicit enumeration.
        cb,cf = Counter(x.body for x in donors if x.locus!=line.locus),Counter(x.final for x in donors if x.locus!=line.locus)
    else:
        cb,cf = Counter(x.body for x in donors),Counter(x.final for x in donors)
        cb.subtract([line.body])
        cf.subtract([line.final])
        cb,cf = +cb,+cf
    assert cb.total()==cf.total()==len(donors)-1
    qb,qf = (q.blend(c,20) for q,c in zip(broad,(cb,cf),strict=True))
    x,r = qb.rank(line.body),qf.grouped_rank(line.final)
    z = x*r
    assert abs(x)<1 and abs(r)<1
    if not score:
        return float(z)
    expected, rank_mean = qf.moments(audit)
    return qf.prob(line.final),float(z),float(expected),float(x*rank_mean)


def optimum(fitting):
    n = len(fitting)
    def derivative(beta):
        return fsum(fsum(z/(1+beta*z) for z in xs)/len(xs) for xs in fitting)/n
    if derivative(-1)<=0:
        return -1.0
    if derivative(1)>=0:
        return 1.0
    lo,hi = -1.0,1.0
    for _ in range(52):
        mid=(lo+hi)/2
        if derivative(mid)>0:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2


def build_group(strata, stocks, exclude, audit, score):
    result = {}
    broad = {k:stocks.at_count(k,exclude) for k in sorted({k for _,k in strata})}
    for key, lines in strata.items():
        if len(lines)>1:
            result[key] = [line_features(line,lines,broad[key[1]],audit,score) for line in lines]
    return result


def calibrate(lines,predictions,slopes,audit):
    body = [r.body for r in lines]
    raw = F(sum(body),len(body))
    centered = [float(x-raw) for x in body]
    observed = prior.cross(body,[r.final for r in lines],audit)
    d = prior.OrdinalStock([r.widths for r in lines],audit).expected
    target = []
    for beta in slopes:
        pred = [m+beta*shift for _,_,m,shift in predictions]
        if audit:
            covariance = fsum((x-y)*(v-w) for i,(x,v) in enumerate(zip(body,pred,strict=True))
                             for y,w in zip(body[i+1:],pred[i+1:],strict=True))*2/len(lines)
        else:
            covariance = 2*fsum(b*m for b,m in zip(centered,pred,strict=True))
        target.append(round(float(observed)-covariance,10))
    return dict(observed=str(observed),denominator=str(d),residual=target)


def evaluate_group(strata, predictions, slopes, audit):
    ledger = {}
    for (pid,k), lines in strata.items():
        ident = sha256(encode([r.locus for r in lines])).hexdigest()
        row = dict(target_count=len(lines),lineage_sha256=ident)
        key = f"{pid}/{k}"
        if len(lines)==1:
            ledger[key] = row | dict(status="SINGLETON")
            continue
        x = predictions[pid,k]
        losses = [[],[],[]]
        for q,z,_,_ in x:
            assert q>0
            for pos,beta in enumerate(slopes):
                value = log2(q)+log2(1+beta*z)
                losses[pos].append(value)
        ledger[key] = row | dict(status="HELD",score=[round(fsum(v),10) for v in losses],
                                  calibration=calibrate(lines,x,slopes,audit))
    return ledger


def summarize(ledger,seed,audit):
    ratios,scores = {},{}
    for group,strata in ledger.items():
        valid=[x for x in strata.values() if x["status"]=="HELD"]
        if not valid:
            continue
        n=sum(r["target_count"] for r in valid)
        scores[group] = tuple(fsum(r["score"][i] for r in valid)/n for i in range(3))
        active = [r["calibration"] for r in valid if F(r["calibration"]["denominator"])>0]
        if active:
            denominator = float(sum(F(r["denominator"]) for r in active))
            ratios[group] = tuple(fsum(r["residual"][i] for r in active)/denominator for i in range(3))
    targets = sum(r["target_count"] for p in ledger.values() for r in p.values() if r["status"]=="HELD")
    support=dict(targets=targets,groups=len(scores),calibration_groups=len(ratios),
                 passes=targets>=100 and len(scores)>=25)
    result=dict(support=support)
    if not support["passes"]:
        return result
    def interval(values,offset,margin):
        stat=prior.prior.inference.interval(values,seed+offset,audit,margin)
        stat.pop("passes")
        return stat
    compare={name:interval({g:s[a]-s[b] for g,s in scores.items()},i,.02)
             for i,(name,(a,b)) in enumerate(zip(CONTRASTS,((1,0),(2,0),(1,2)),strict=True))}
    absolute={mode:interval({g:s[i] for g,s in ratios.items()},10+i,.10)
              for i,mode in enumerate(ARMS)} if len(ratios)>=25 else {}
    return result | dict(contrasts=compare,calibration=absolute,
                         mean_score={mode:fsum(x[i] for x in scores.values())/len(scores)
                                     for i,mode in enumerate(ARMS)})


def one_view(lines,map_index,seed,audit,budget,checkpoint,view):
    groups,folds,shape = parse_view(lines,map_index,audit)
    ledger, fits = {}, {}
    for fold in sorted(set(folds.values())):
        fitting={g:x for g,x in groups.items() if folds[g]!=fold}
        held={g:x for g,x in groups.items() if folds[g]==fold}
        assert fitting and held and not fitting.keys()&held.keys()
        stocks=Stocks(fitting.values())
        training=[]
        for group in fitting:
            rows=build_group(fitting[group],stocks,Stocks([fitting[group]]),audit,False)
            flat=[z for values in rows.values() for z in values]
            if flat:
                training.append(flat)
            budget()
        beta=optimum(training) if training else 0.0
        test=(0.0,min(0.0,beta),max(0.0,beta))
        fits[str(fold)] = dict(coefficients=test,fitting_groups=len(training),fitting_lines=sum(map(len,training)))
        checkpoint(dict(view=view,fold=fold,stage="FIT",fitting_groups=len(training)))
        empty=Stocks([])
        for g,x in held.items():
            ledger[g]=evaluate_group(x,build_group(x,stocks,empty,audit,True),test,audit)
            checkpoint(dict(view=view,group=g,stage="HELD",strata=len(x)))
            budget()
    return dict(source_shape=shape,ledger=ledger,fits=fits) | summarize(ledger,seed,audit)


def verdict(views):
    if not all(x["support"]["passes"] for x in views.values()):
        return dict(outcome="UNASSESSABLE", calibrated=False)
    def wins(first,second):
        return all(x["contrasts"][first]["positive"] and x["contrasts"][CONTRASTS[2]][second] for x in views.values())
    winner = "COMPENSATE" if wins(CONTRASTS[0],"positive") else "SHARE" if wins(CONTRASTS[1],"negative") else None
    calibrated = bool(winner and all(x["calibration"].get(winner,{}).get("equivalent") for x in views.values()))
    return dict(outcome=winner+"_FORECAST" if winner else "OPEN",calibrated=calibrated)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,witness in enumerate(WITNESSES):
        for j,name in enumerate(MAPS):
            v=witness.split("_")[0]+"_"+name
            r=one_view(entries[witness],j,1982000+100*(2*i+j),audit,budget,checkpoint,v)
            if not owned:
                assert tuple(r["source_shape"])==tuple(prior.prior.prior.projection.EXPECTED["TRAIN"][witness])
            views[v]=r
    return verdict(views) | dict(views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    a = Law().blend(Counter({1:4,3:6}),20).blend(Counter({6:2}),20)
    m=a.limit()
    assert m==6 and a.grouped_rank(100)==a.grouped_rank(7)
    assert a.prob(8)*2==a.prob(7) and a.moments(False)==a.moments(True)
    for beta in (F(-1),F(0),F(1,2),F(1)):
        x=F(3,4)
        total=sum(a.prob(w)*(1+beta*x*a.grouped_rank(w)) for w in range(1,m+1))
        tail=a.geo*F(1,2**m)*(1+beta*x*a.grouped_rank(m+1))
        assert total+tail==1
    assert optimum([[.3,.5],[.2]])==1.0 and optimum([[-.3,-.2],[-.7]])==-1.0
    assert abs(optimum([[-.5,.5]]))<2**-50
    lines=[Line("one",(2,3,1)),Line("two",(9,8,5)),Line("three",(7,2,5))]
    broad=(a,a)
    assert line_features(lines[0],lines,broad,False,True)==line_features(lines[0],lines,broad,True,True)
    result=calibrate(lines,[line_features(r,lines,broad,False,True) for r in lines],(0,-1,1),False)
    aud=calibrate(lines,[line_features(r,lines,broad,True,True) for r in lines],(0,-1,1),True)
    assert result==aud


def fixture():
    alphabet = prior.prior.prior.parity.ALPHABET
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(alphabet)}
    for row,split,folds in prior.prior.prior.fixture():
        line=int(row["locus_id"].rsplit(".",1)[1])
        widths=(2,1,9) if line%2 else (8,7,1)
        words=["a"]+["e"*n for n in widths]
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise



def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path, 'xb') as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, out, audit, '0'*40, True)
        assert receipt['status'] == 'AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result["outcome"] == "COMPENSATE_FORECAST"
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['normalized exact width and tail law', 'opposite signed slope fits', 'held-group compensation',
                'exact null rank and centered integer archive', 'both complete invented phases']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS', json.dumps(dict(phase_started=False)))
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
