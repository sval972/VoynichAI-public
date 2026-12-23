"""Check joint conditional generation of spelling recurrence and local order."""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from math import fsum
from pathlib import Path
from random import Random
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
OUT = 'results/E1672'
REG = 'data/metadata/E1672_registration.json'
PROTOCOL = 'experiments/E1672_CONDITIONAL_GENERATION_PROTOCOL.md'
CODE = 'tools/E1672.py'
METRICS = ('NOVEL','REPEAT','ADJ_NEAR','SKIP_NEAR','ADJ_MINUS_SKIP')
REPLICATES = 49


def cumulative(counts):
    return tuple(accumulate(counts))


def ticket(bounds,rank,audit):
    if audit:
        for i,v in enumerate(bounds):
            if rank<v:
                return i
        raise AssertionError('TICKET_OUTSIDE_SUPPORT')
    return bisect_right(bounds,rank)


class Sampler:
    def __init__(self,table,audit):
        self.audit = audit
        alphabet = model.ALPHABET
        self.position = {}
        self.refined = {}
        for k,c in table.items():
            if k[0]=='POSITION':
                self.position[k[1:]] = cumulative(2*c[x]+1 for x in alphabet)
            else:
                chars = tuple(alphabet) if audit else tuple(sorted(c))
                self.refined[k] = chars,cumulative(c[x] for x in chars)
        self.empty = tuple(range(1,len(alphabet)+1))

    def baseline(self,role,shape,rng):
        length,first,last = shape
        word = first
        for i in range(1,length-1):
            chain = self.refined.get(('CHAIN',role,shape,i,word[max(0,i-2):i]))
            edges = self.refined.get(('EDGES',role,shape,i))
            for candidate in (chain,edges):
                if candidate:
                    letters,bounds = candidate
                    rank = rng.randrange(bounds[-1]+8)
                    if rank<bounds[-1]:
                        word += letters[ticket(bounds,rank,self.audit)]
                        break
            else:
                bounds = self.position.get((role,length,i),self.empty)
                word += model.ALPHABET[ticket(bounds,rng.randrange(bounds[-1]),self.audit)]
        return word+last


def active(law,donors,rng):
    first = rng.randrange(len(donors))
    w = donors[first]
    if law=='SPLICE':
        other = rng.randrange(len(donors)-1)
        d = donors[other+int(other>=first)]
        cut = 2+rng.randrange(len(w)-3)
        return w[:cut]+d[cut:]
    steps = 1 if law=='EDIT1' else 2
    for _ in range(steps):
        j = 1+rng.randrange(len(w)-2)
        c = rng.randrange(len(model.ALPHABET)-1)
        replacement = model.ALPHABET[c+int(c>=model.ALPHABET.index(w[j]))]
        w = w[:j]+replacement+w[j+1:]
    return w


def generate(frame,samplers,stocks,law,rng,budget):
    result = []
    for i,(role,key) in enumerate(frame):
        if i%1024==0:
            budget()
        if law!='BASE' and rng.randrange(8)==0:
            result.append(active(law,stocks[key][0],rng))
        else:
            result.append(samplers[key[0]].baseline(role,key[1:],rng))
    return result


def plan(queries):
    groups = defaultdict(list)
    positions = {}
    for i,(_,r,key) in enumerate(queries):
        groups[r['group']].append(i)
        locus,slot = r['locus'],r['position']
        assert (locus,slot) not in positions
        positions[locus,slot] = i
    edges = defaultdict(lambda:[[],[]])
    for (locus,slot),i in positions.items():
        group = queries[i][1]['group']
        for lag in (1,2):
            j = positions.get((locus,slot+lag))
            if j is not None:
                assert queries[j][1]['group']==group
                edges[group][lag-1].append((i,j))
    layout = {g:(indices,*edges[g]) for g,indices in sorted(groups.items())}
    support = dict(words=len(queries),groups=len(groups),
        adjacent=sum(len(a) for _,a,_ in layout.values()),
        skip=sum(len(b) for _,_,b in layout.values()),
        joint_groups=sum(bool(a and b) for _,a,b in layout.values()))
    return layout,support


def panel(words,layout,frame,stocks):
    detail,rates = {},defaultdict(list)
    def one(p):
        a,b = (words[i] for i in p)
        return a!=b and edits.model.adjacent(a,b)
    for group,(indices,adj,skip) in layout.items():
        novel = sum(words[i] not in stocks[frame[i][1]][1] for i in indices)
        repeat = len(indices)-len({words[i] for i in indices})
        a,b = sum(map(one,adj)),sum(map(one,skip))
        detail[group] = [len(indices),novel,repeat,len(adj),a,len(skip),b]
        rates['NOVEL'].append(novel/len(indices))
        rates['REPEAT'].append(repeat/len(indices))
        if adj:
            rates['ADJ_NEAR'].append(a/len(adj))
        if skip:
            rates['SKIP_NEAR'].append(b/len(skip))
        if adj and skip:
            rates['ADJ_MINUS_SKIP'].append(a/len(adj)-b/len(skip))
    return detail,[1000*fsum(rates[k])/len(rates[k]) for k in METRICS]


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(1000,20,300,300,15)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for name in edits.VIEWS:
        words,ledger,coverage = prior.previous.project(entries[name],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(words,audit,budget)
        assert owned or len(queries)=={'ZL_EVA':3047,'IT_EVA':7704}[name]
        layout,support = plan(queries)
        shape_frame = [(r['role'],key) for _,r,key in queries]
        expected = [w for w,_,_ in queries]
        assert all(model.shape(w)==key[1:] for w,(_,key) in zip(expected,shape_frame,strict=True))
        stocks = {k:(tuple(sorted(s.words)),s.words) for k,s in stocks.items()}
        samplers = {k:Sampler(t,audit) for k,t in tables.items()}
        prepared[name] = layout,expected,shape_frame,samplers,stocks
        identities = [[r['locus'],r['position'],r['group'],r['fold'],r['role'],r['shape'],r['word_sha256']]
                      for _,r,_ in queries]
        views[name] = dict(support=support,identities=ledger,rejected=rejected,coverage=coverage,stock=roster,frame=identities)
        checkpoint(dict(view=name,support=support))
    keys = ('words','groups','adjacent','skip','joint_groups')
    if any(any(d['support'][k]<m for k,m in zip(keys,limits,strict=True)) for d in views.values()):
        return dict(outcome='UNASSESSABLE_CONDITIONAL_GENERATION_SUPPORT',views=views,source_policy_counts=policy)
    for i,name in enumerate(edits.VIEWS):
        layout,expected,frame,samplers,stocks = prepared[name]
        observed_detail,observed = panel(expected,layout,frame,stocks)
        views[name].update(observed=observed,observed_group_counts=observed_detail,models={})
        for j,law in enumerate(prior.LAWS):
            rows = []
            for r in range(REPLICATES):
                budget()
                seed = 1672000+10000*i+100*j+r
                words = generate(frame,samplers,stocks,law,Random(seed),budget)
                detail,rates = panel(words,layout,frame,stocks)
                rows.append(dict(seed=seed,digest=sha256(encode(words)).hexdigest(),group_counts=detail,rates=rates))
                if r%10==9 or r==REPLICATES-1:
                    checkpoint(dict(view=name,law=law,replicates=r+1,last_digest=rows[-1]['digest']))
            summaries = []
            for k,o in enumerate(observed):
                values = [r['rates'][k] for r in rows]
                mean,low,high = fsum(values)/len(values),min(values),max(values)
                summaries.append(dict(mean=mean,low=low,high=high,observed=o,
                                      passes=low<=o<=high and abs(o-mean)<=5))
            views[name]['models'][law] = dict(draws=rows,summaries=dict(zip(METRICS,summaries,strict=True)),
                                              passes=all(s['passes'] for s in summaries))
    joint = [law for law in prior.LAWS if all(v['models'][law]['passes'] for v in views.values())]
    return dict(outcome='CONDITIONAL_GENERATION_ADEQUATE' if joint else 'NO_JOINT_CONDITIONAL_ADEQUACY',
                joint=joint,metrics=METRICS,views=views,source_policy_counts=policy)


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
    prior.qualify()
    words = ['aacad','aacdd','aaaad']
    role,shape = 'BODY',model.shape(words[0])
    table = model.fit([dict(role=role,word=w) for w in words])
    samplers = [Sampler(table,audit) for audit in (False,True)]
    for seed in range(50):
        assert samplers[0].baseline(role,shape,Random(seed))==samplers[1].baseline(role,shape,Random(seed))
    alphabet = model.ALPHABET
    for index in range(1,len(words[0])-1):
        word = words[0]
        result = {letter:Fraction() for letter in alphabet}
        remaining = Fraction(1)
        for key in (('CHAIN',role,shape,index,word[max(0,index-2):index]),('EDGES',role,shape,index)):
            c = table[key]
            for letter in alphabet:
                result[letter] += remaining*Fraction(c[letter],c.total()+8)
            remaining *= Fraction(8,c.total()+8)
        c = table['POSITION',role,len(word),index]
        for letter in alphabet:
            result[letter] += remaining*Fraction(2*c[letter]+1,2*c.total()+len(alphabet))
        assert sum(result.values())==1
        ratios = []
        for letter in alphabet:
            prefix = word[:index]+letter+word[-1]
            ratios.append(model.baseline(role,prefix,model.fit([dict(role=role,word=w[:index+1]+w[-1]) for w in words])))
        assert sum(ratios)==model.baseline(role,word[:index]+word[-1],
                                           model.fit([dict(role=role,word=w[:index]+w[-1]) for w in words]))
    donor_tuple = tuple(words)
    for law in prior.ACTIVE:
        assert all(model.shape(active(law,donor_tuple,Random(seed)))==shape for seed in range(50))
    queries = [('aacad',dict(group='g',locus='l',position=i),None) for i in (1,3,4)]
    layout,s = plan(queries)
    assert s['adjacent']==s['skip']==1 and layout['g'][1:]==([(1,2)],[(0,1)])


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(v['support']['words'] for v in r['views'].values())==17676
    assert all(len(m['draws'])==REPLICATES for v in r['views'].values() for m in v['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact integer smoothing and active laws','independent ticket lookup','original lag support',
                'all 49 replicates and 17,676 words','full-size gzip and complete audit']))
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
