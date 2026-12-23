"""Compare matched-marginal whole and partial interior sharing for adjacent words."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1670 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,edits,model,encode = prior.base,prior.edits,prior.model,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1682'
REG = 'data/metadata/E1682_registration.json'
PROTOCOL = 'experiments/E1682_MATCHED_INTERIOR_COUPLING_PROTOCOL.md'
CODE = 'tools/E1682.py'
LAWS = ('IID','PARTIAL','FULL')
SCALE = 2**96


def integer_distribution(probabilities):
    weights = {w:max(1,p.numerator*SCALE//p.denominator) for w,p in sorted(probabilities.items())}
    total = sum(weights.values())
    assert total>len(weights)
    bound = Fraction(len(weights),total-len(weights))
    assert bound<Fraction(1,10**12)
    return {w:Fraction(n,total) for w,n in weights.items()},dict(total=total,types=len(weights),
        upper=str(bound),weight_hash=sha256(encode(weights)).hexdigest())


def distribution(role,stock,table,audit,budget):
    p = {}
    for word in sorted(stock.words):
        budget()
        b = model.baseline(role,word,table,audit)
        a,_ = stock.probabilities(word)
        p[word[1:-1]] = (1-model.ACTIVE)*b+model.ACTIVE*a['SPLICE']
    assert len(p)==len(stock.words)
    return integer_distribution(p)


def fragment(word,side):
    if side=='HEAD':
        return word[1:]
    if side=='TAIL':
        return word[:-1]
    return word


def class_masses(q,side):
    result = Counter()
    for w,p in q.items():
        result[fragment(w,side)] += p
    assert sum(result.values())==1
    return result


class Coupling:
    def __init__(self,left,right,side,audit):
        self.left,self.right,self.side = left,right,side
        self.a,self.b = class_masses(left,side),class_masses(right,side)
        self.overlap = {k:min(self.a[k],self.b[k]) for k in self.a.keys() & self.b.keys()}
        self.m = sum(self.overlap.values(),Fraction())
        self.audit = audit
        assert 0<=self.m<=1
        if audit:
            assert sum((abs(self.a[k]-self.b[k]) for k in self.a.keys()|self.b.keys()),Fraction())/2==1-self.m

    def joint(self,x,y):
        a,b = fragment(x,self.side),fragment(y,self.side)
        u,v = self.a[a],self.b[b]
        m,n = self.overlap.get(a,Fraction()),self.overlap.get(b,Fraction())
        diagonal = m if a==b else Fraction()
        if self.m==1:
            w = diagonal
        elif self.audit:
            w = diagonal+(1-self.m)*((u-m)/(1-self.m))*((v-n)/(1-self.m))
        else:
            w = diagonal+(u-m)*(v-n)/(1-self.m)
        return w*(self.left[x]/u)*(self.right[y]/v)


def pair_frame(queries):
    roster = {(r['locus'],r['position']):(w,r,key) for w,r,key in queries if not r['novel']}
    rows = []
    for (locus,position),left in sorted(roster.items()):
        right = roster.get((locus,position+1))
        if right is None:
            continue
        x,a,k = left
        y,b,l = right
        assert (a['group'],a['page'],a['fold'])==(b['group'],b['page'],b['fold'])
        if len(x)!=len(y) or int(x[0]!=y[0])+int(x[-1]!=y[-1])!=1:
            continue
        side = 'HEAD' if x[0]!=y[0] else 'TAIL'
        rows.append((left,right,side))
    return rows


def prepare(pairs,tables,stocks,audit,budget):
    masses,contexts,ledger = {},{},[]
    groups,overlap_groups = set(),set()
    overlap_pairs = 0
    for (x,a,k),(y,b,l),side in pairs:
        budget()
        first,second = (a['role'],*k),(b['role'],*l)
        for slot,source in ((first,k),(second,l)):
            if slot not in masses:
                masses[slot] = distribution(slot[0],stocks[source],tables[source[0]],audit,budget)
        pair_key = first,second,side
        if pair_key not in contexts:
            p,q = masses[first][0],masses[second][0]
            full,part = Coupling(p,q,'FULL',audit),Coupling(p,q,side,audit)
            common = p.keys() & q.keys()
            iid = sum((p[w]*q[w] for w in common),Fraction())
            partial = sum((part.joint(w,w) for w in common),Fraction())
            rates = dict(IID=iid,PARTIAL=(1-model.ACTIVE)*iid+model.ACTIVE*partial,
                         FULL=(1-model.ACTIVE)*iid+model.ACTIVE*full.m)
            contexts[pair_key] = full,part,rates
        full,part,rates = contexts[pair_key]
        group = a['group']
        groups.add(group)
        if full.m>0:
            overlap_pairs += 1
            overlap_groups.add(group)
        ledger.append(dict(group=group,locus=a['locus'],positions=[a['position'],b['position']],
            words=[a['word_sha256'],b['word_sha256']],context=[list(first),list(second),side],
            overlap=str(full.m),observed=x[1:-1]==y[1:-1],left=x[1:-1],right=y[1:-1],key=pair_key))
    support = dict(pairs=len(pairs),groups=len(groups),overlap_pairs=overlap_pairs,overlap_groups=len(overlap_groups))
    receipt = [[list(k),r] for k,(_,r) in sorted(masses.items())]
    return ledger,contexts,support,receipt


def summarize(ledger,contexts,audit,index,budget):
    groups = defaultdict(list)
    for row in ledger:
        budget()
        x,y,key = (row.pop(k) for k in ('left','right','key'))
        full,part,rates = contexts[key]
        iid = full.left[x]*full.right[y]
        p = dict(IID=iid,FULL=(1-model.ACTIVE)*iid+model.ACTIVE*full.joint(x,y),
                 PARTIAL=(1-model.ACTIVE)*iid+model.ACTIVE*part.joint(x,y))
        assert all(0<value<=1 for value in p.values())
        row['exact'] = {k:str(v) for k,v in p.items()}
        row['log2'] = {k:log2(v.numerator)-log2(v.denominator) for k,v in p.items()}
        row['rates'] = {k:float(v) for k,v in rates.items()}
        groups[row['group']].append(row)
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a,b in combinations(LAWS,2):
        rows = [dict(group=g,glyphs=len(x),gain_bits=fsum(r['log2'][a]-r['log2'][b] for r in x))
                for g,x in sorted(groups.items())]
        s = boot(rows,1682000+index)
        s['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in rows)
        contrasts[f'{a}-{b}'] = s
    n = len(groups)
    observed = 1000*fsum(sum(r['observed'] for r in x)/len(x) for x in groups.values())/n
    rates = {}
    for k in LAWS:
        e = 1000*fsum(fsum(r['rates'][k] for r in x)/len(x) for x in groups.values())/n
        rates[k] = dict(expected=e,passes=abs(observed-e)<=10)
    return dict(contrasts=contrasts,observed=observed,rates=rates)


def compact_pairs(pairs):
    contexts,values,rows = {},{},[]
    for r in pairs:
        key = tuple(tuple(x) if isinstance(x,list) else x for x in r['context'])
        context = contexts.setdefault(key,len(contexts))
        identity = context,*r['words']
        record = [r['exact'],r['log2'],r['rates']]
        if identity in values:
            i,existing = values[identity]
            assert existing==record
        else:
            i = len(values)
            values[identity] = i,record
        rows.append([r['group'],r['locus'],r['positions'],r['words'],context,r['overlap'],r['observed'],i])
    return dict(rows=rows,contexts=list(contexts),scores=[x[1] for x in values.values()],
                fields=['group','locus','positions','words','context','overlap','observed','score'],
                score_fields=['exact','log2','rates'])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(50,10,40,10)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    result,ready = {},{}
    for view in edits.VIEWS:
        words,identities,coverage = prior.previous.project(entries[view],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(words,audit,budget)
        assert owned or len(queries)=={'ZL_EVA':3047,'IT_EVA':7704}[view]
        pairs = pair_frame(queries)
        ledger,contexts,support,marginals = prepare(pairs,tables,stocks,audit,budget)
        checkpoint(dict(view=view,support=support))
        result[view] = dict(identities=identities,coverage=coverage,rejected=rejected,stock=roster,
                            marginals=marginals,support=support,pairs=ledger)
        ready[view] = contexts
    passes = all(all(r['support'][k]>=x for k,x in zip(('pairs','groups','overlap_pairs','overlap_groups'),limits,strict=True))
                 for r in result.values())
    if not passes:
        for v in result.values():
            for r in v['pairs']:
                for key in ('left','right','key'):
                    r.pop(key)
        return dict(outcome='UNASSESSABLE_MATCHED_INTERIOR_SUPPORT',views=result,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        result[v].update(summarize(result[v]['pairs'],ready[v],audit,i,budget))
        result[v]['pairs'] = compact_pairs(result[v]['pairs'])
    def wins(law,rival):
        direct = LAWS.index(law)<LAWS.index(rival)
        sign = 1 if direct else -1
        key = f'{law}-{rival}' if direct else f'{rival}-{law}'
        return all(sign*v['contrasts'][key]['summary']['mean']>.02 and
                   sign*v['contrasts'][key]['summary']['low' if direct else 'high']>1e-10
                   for v in result.values())
    winners = [law for law in LAWS if all(wins(law,r) for r in LAWS if r!=law)]
    assert len(winners)<=1
    return dict(outcome=winners[0]+'_WINS' if winners else 'UNRESOLVED_MATCHED_INTERIOR',
                views=result,source_policy_counts=policy,
                joint_rates={law:all(v['rates'][law]['passes'] for v in result.values()) for law in LAWS})


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,working_set())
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
        return finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    p = dict(aaa=Fraction(3,5),aab=Fraction(2,5))
    q = dict(aaa=Fraction(1,5),aab=Fraction(4,5))
    for side in ('HEAD','TAIL','FULL'):
        a,b = (Coupling(p,q,side,mode) for mode in (False,True))
        cells = {(x,y):a.joint(x,y) for x,y in product(p,q)}
        assert all(b.joint(x,y)==v for (x,y),v in cells.items())
        assert sum(cells.values())==1
        assert all(sum(cells[x,y] for y in q)==v for x,v in p.items())
        assert all(sum(cells[x,y] for x in p)==v for y,v in q.items())
        if side=='TAIL':
            assert cells['aaa','aaa']==p['aaa']*q['aaa']
        else:
            assert cells['aaa','aaa']==q['aaa']
    equal = Coupling(p,p,'FULL',False)
    assert equal.m==1 and equal.joint('aaa','aab')==0
    none = Coupling(p,{'ccc':Fraction(1)},'FULL',False)
    assert none.m==0 and none.joint('aaa','ccc')==p['aaa']
    approximation,r = integer_distribution(p)
    assert sum(approximation.values())==1
    assert sum(abs(p[w]-q) for w,q in approximation.items())/2 <= Fraction(r['upper'])


def fixture():
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in prior.fixture():
        n = len(row['tokens'])
        length = len(row['tokens'][0])
        suffix = 'a'*(length-4)
        swap = ((row['source_line_start']-1)//8)%2
        words = ['a'+'abc'[j%3]+suffix+'ab'[(j//3)%2]+'de'[(j+swap)%2] for j in range(n)]
        units = [['A'+codes[model.ALPHABET.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(s)] for s in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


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
    assert all(v['support']['overlap_pairs']>=40 and 'rates' in v for v in r['views'].values())
    assert sum(sum(row['words'] for row in v['identities']) for v in r['views'].values())==17676
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact joint normalization and marginals','approximation variation bound','whole and partial distinction',
                '17,676 full-size words','original adjacent position','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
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
