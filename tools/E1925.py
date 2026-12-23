"""Test learned latent word roles while retaining the continuous sign history."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import exp2, fsum, log2
from pathlib import Path
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1924 as previous

transitions = previous.transitions
context,markers = previous.context,previous.markers
base,page,encode = previous.base,previous.page,previous.encode
partition = previous.partition
SOURCE = previous.SOURCE
OUT = 'results/E1925'
REG = 'data/metadata/E1925_registration.json'
PROTOCOL = 'experiments/E1925_CONTINUOUS_LATENT_ROLES_PROTOCOL.md'
CODE = 'tools/E1925.py'
HARD_SECONDS = 900
K = transitions.STRENGTH
MODELS = ('RECORDED_ROLE','DECOY_ROLE','STATIC_TWO')
CONTRASTS = (('RECORDED_ROLE','DECOY_ROLE'),('RECORDED_ROLE','STATIC_TWO'),('DECOY_ROLE','STATIC_TWO'))


class Widths:
    def __init__(self, lines):
        self.counts = [Counter(),Counter(),Counter()]
        for words in lines:
            self.counts[0][len(words[0])] += 1
            self.counts[1].update(map(len,words[1:-1]))
            self.counts[2][len(words[-1])] += 1
        self.maximum = max(map(max,self.counts))
        totals = [q.total() for q in self.counts]
        self.sums = [log2(n+1) for n in totals]
        all_words = sum(totals)
        self.continue_log = log2((all_words-len(lines))/all_words)

    def weight(self,n,role):
        count = self.counts[role][n]
        return (log2(count+exp2(-n)) if count else -n)-self.sums[role]


class Roles:
    def __init__(self,lines,audit):
        rows = defaultdict(Counter)
        for words in lines:
            raw = ''.join(words)
            roles = [0,*([1]*(len(words)-2)),2]
            if audit:
                labels = [(len(word),j,r) for word,r in zip(words,roles,strict=True) for j in range(len(word))]
                for i in range(2,len(raw)):
                    rows[(*labels[i],raw[i-2:i])][raw[i]] += 1
            else:
                offset = 0
                for word,role in zip(words,roles,strict=True):
                    for j,c in enumerate(word):
                        i = offset+j
                        if i>=2:
                            rows[len(word),j,role,raw[i-2:i]][c] += 1
                    offset += len(word)
                assert offset==len(raw)
        self.rows = {key:(counts,counts.total()) for key,counts in rows.items()}
        self.n = sum(n for _,n in self.rows.values())
        self.score = lru_cache(maxsize=50000)(self.score)

    def score(self,key,c,baseline,relative):
        row = self.rows.get(key)
        if row is None:
            return 0. if relative else log2(baseline)
        counts,n = row
        probability = (K*baseline+counts[c])/(K+n)
        return log2(probability/baseline) if relative else log2(probability)


def role_scores(raw,widths,recorded,decoy,fit,alphabet,audit,budget):
    size = len(alphabet)
    start = log2((fit.starts[raw[:2]]+1/size**2)/(fit.starts.total()+1))
    events = [(i,raw[i-2:i],raw[i],transitions.base_probability(fit,raw[i-2:i+1],size,audit))
              for i in range(2,len(raw))]
    prefix = [0.,0.,0.]
    for _,_,_,q in events:
        prefix.append(prefix[-1]+log2(q))
    base_score = start+prefix[-1]
    nodes,topology,source,sink = partition.graph(len(raw))
    edges,cached = {},{}
    for x,targets in topology.items():
        budget()
        first = x[0]
        outgoing = []
        for y,role in targets:
            last = y[0]
            key = first,last,role
            if key not in cached:
                width = last-first
                w = widths.weight(width,role)+(widths.continue_log if y!=sink else 0.)
                begin = max(first,2)
                if width>widths.maximum or last<=begin:
                    a = b = prefix[last]-prefix[begin] if audit and last>=begin else 0.
                else:
                    common = [(width,i-first,role,history,c,q) for i,history,c,q in events[begin-2:last-2]]
                    a,b = (fsum(model.score((n,j,r,history),c,q,not audit)
                                for n,j,r,history,c,q in common) for model in (recorded,decoy))
                cached[key] = (w,w+a,w+b)
            outgoing.append((y,cached[key]))
        edges[x] = outgoing
    norm,a,b = previous.path_totals(nodes,edges,source,sink,audit)
    front = start if audit else base_score
    scores = front+a-norm,front+b-norm,base_score
    assert max(scores)<=1e-9
    return dict(zip(MODELS,scores,strict=True))


def qualify():
    real = [['a','ab','bbbb','bb'],['ab','bba','aa','bbb']]
    shifted = [['a','abbb','bb','bb'],['ab','bb','aaa','bbb']]
    spellings = [''.join(r) for r in real]
    assert spellings==[''.join(r) for r in shifted]
    w = Widths(real)
    assert w.counts==Widths(shifted).counts
    a,b = Roles(real,False),Roles(shifted,False)
    exact_a,exact_b = Roles(real,True),Roles(shifted,True)
    assert a.rows==exact_a.rows and b.rows==exact_b.rows
    base = transitions.counts(spellings,False)
    exact = transitions.counts(spellings,True)
    texts = [''.join(z) for z in product('ab',repeat=5)]
    p = [role_scores(t,w,a,b,base,'ab',False,lambda:None) for t in texts]
    q = [role_scores(t,w,exact_a,exact_b,exact,'ab',True,lambda:None) for t in texts]
    assert all(abs(fsum(2.**v[m] for v in p)-1.)<1e-12 for m in MODELS)
    assert max(abs(u[m]-v[m]) for u,v in zip(p,q,strict=True) for m in MODELS)<1e-11
    assert any(abs(r['RECORDED_ROLE']-r['DECOY_ROLE'])>1e-6 for r in p)
    empty = Roles([],True)
    for audit,fit in ((False,base),(True,exact)):
        r = role_scores('aababbba',w,empty,empty,fit,'ab',audit,lambda:None)
        assert max(r.values())-min(r.values())<1e-11

def compare(groups,seed,audit):
    output = {}
    for i,(a,b) in enumerate(CONTRASTS):
        d = {g:(v['scores'][a]-v['scores'][b])/v['n'] for g,v in groups.items()}
        e = partition.effects.effect(d,seed+i,audit)[0]
        margin = transitions.MARGIN
        val = (e['mean'],*e['deletion'],*e['range'])
        output[a+'-'+b] = e | dict(positive=min(e['mean'],e['deletion'][0])>margin and e['range'][0]>0.,
            negative=max(e['mean'],e['deletion'][1])<-margin and e['range'][1]<0.,
            equivalent=max(map(abs,val))<margin)
    return output


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames = {},{}
    for view,src in entries.items():
        texts = transitions.projection(src)
        assert all(len(t)>=3 and set(t)<=set(transitions.ALPHABET) for t in texts.values())
        shifted = {}
        movement = {}
        for l,r in src.items():
            budget()
            shifted[l],movement[l] = previous.decoy(r['tokens'],view,l)
        moved = {l for l,n in movement.items() if n>=2}
        groups = {src[l]['group'] for l in moved}
        support = dict(lines=len(src),groups=len({r['group'] for r in src.values()}),
            moved_lines=len(moved),moved_groups=len(groups),displaced=sum(movement.values()),
            passes=len(moved)>=150 and len(groups)>=25)
        views[view] = dict(support=support,movement=movement)
        frames[view] = (texts,shifted)
        checkpoint(dict(view=view,stage='DECOY_SUPPORT',**support))
    prefix = 'CONTINUOUS_LATENT_ROLES_'
    if not all(r['support']['passes'] for r in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,shifted = frames[view]
        groups,fits = defaultdict(list),{}
        alphabet = transitions.ALPHABET
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fitting = [l for l,r in src.items() if r['fold']!=fold]
            fit_groups = {src[l]['group'] for l in fitting}
            line_fit = transitions.counts([texts[l] for l in fitting],audit)
            actual = [src[l]['tokens'] for l in fitting]
            relocated = [shifted[l] for l in fitting]
            widths = Widths(actual)
            assert widths.counts==Widths(relocated).counts
            record = Roles(actual,audit)
            alternative = Roles(relocated,audit)
            assert record.n==alternative.n==line_fit.n
            query = sorted(l for l,r in src.items() if r['fold']==fold)
            for l in query:
                g = src[l]['group']
                assert g not in fit_groups
                signs=texts[l]
                budget()
                values = role_scores(signs,widths,record,alternative,line_fit,alphabet,audit,budget)
                groups[g].append(dict(locus=l,page=src[l]['page'],n=len(signs),scores=values))
            info = dict(lines=len(query),fit_groups=len(fit_groups),fit_events=line_fit.n,
                role_rows=dict(recorded=len(record.rows),decoy=len(alternative.rows)),
                identity_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_SIGN_SCORES',fold=fold,**info))
            record.score.cache_clear()
            alternative.score.cache_clear()
            del record,alternative
            gc.collect()
        ledger = {g:dict(lines=rows,n=sum(r['n'] for r in rows),
                  scores={m:fsum(r['scores'][m] for r in rows) for m in MODELS}) for g,rows in groups.items()}
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1925000+100*i,audit))
    passes = lambda c,k:all(v['comparison'][c][k] for v in views.values())
    if passes('RECORDED_ROLE-DECOY_ROLE','positive') and passes('RECORDED_ROLE-STATIC_TWO','positive'):
        status = 'RECORDED_WINS'
    elif passes('RECORDED_ROLE-DECOY_ROLE','positive'):
        status = 'BOUNDARIES_ONLY'
    elif passes('RECORDED_ROLE-DECOY_ROLE','equivalent'):
        status = 'BOUNDARY_EQUIVALENCE'
    else:
        status = 'OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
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
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in previous.fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['views'])==2 and all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['complete binary normalization','matched roles and widths','empty rows recover static exactly',
                'absolute versus relative probabilities','both full-size invented phases']))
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
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
