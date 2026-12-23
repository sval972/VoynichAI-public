"""Compare matched before- and after-cut effects on complete sign forecasts."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, product
from math import fsum, log2
from pathlib import Path
from random import Random
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1925 as previous

transitions = previous.transitions
context,markers = previous.context,previous.markers
base,page,encode = previous.base,previous.page,previous.encode
partition = previous.partition
SOURCE = previous.SOURCE
OUT = 'results/E1926'
REG = 'data/metadata/E1926_registration.json'
PROTOCOL = 'experiments/E1926_MATCHED_BOUNDARY_SIDES_PROTOCOL.md'
CODE = 'tools/E1926.py'
HARD_SECONDS = 300
K = transitions.STRENGTH
SIDES = (('BEFORE',-1),('AFTER',0))
MODELS = ('BEFORE_REAL','BEFORE_DECOY','AFTER_REAL','AFTER_DECOY','STATIC_TWO')
CONTRASTS = (('BEFORE_REAL','BEFORE_DECOY'),('AFTER_REAL','AFTER_DECOY'),
             ('BEFORE_REAL','STATIC_TWO'),('AFTER_REAL','STATIC_TWO'))


def eligible(n,c):
    return 3<=c<=n-2


def cutsets(words):
    boundaries = list(accumulate(map(len,words)))
    n = boundaries[-1]
    return {c for c in boundaries[:-1] if eligible(n,c)},n


def relocate(words,view,locus):
    sizes = [len(w) for w in words]
    if len(sizes)<6:
        return list(words),0
    middle = sizes[2:-2]
    seed = int.from_bytes(sha256(encode(['E1926',view,locus])).digest()[:8],'big')
    Random(seed).shuffle(middle)
    changed_sizes = [*sizes[:2],*middle,*sizes[-2:]]
    raw = ''.join(words)
    ends = list(accumulate(changed_sizes))
    changed = [raw[i:j] for i,j in zip([0,*ends[:-1]],ends,strict=True)]
    original_cuts,n = cutsets(words)
    shifted_cuts,m = cutsets(changed)
    assert raw==''.join(changed) and n==m and sorted(sizes)==sorted(changed_sizes)
    assert words[:2]==changed[:2] and words[-2:]==changed[-2:]
    assert len(original_cuts)==len(shifted_cuts)
    return changed,len(original_cuts-shifted_cuts)


class Marks:
    def __init__(self, lines, offset, audit):
        self.offset = offset
        table = defaultdict(Counter)
        self.n = self.marked = 0
        for words in lines:
            raw = ''.join(words)
            cuts,n = cutsets(words)
            marked = {c+offset for c in cuts}
            assert marked<=set(range(2,n-1))
            if audit:
                for label,positions in ((1,marked),(0,set(range(2,n-1))-marked)):
                    for i in sorted(positions):
                        table[int(label),raw[i-2:i]][raw[i]] += 1
            else:
                for i in range(2,n-1):
                    table[int(i in marked),raw[i-2:i]][raw[i]] += 1
            self.n += n-3
            self.marked += len(marked)
        self.rows = {key:(row,row.total()) for key,row in table.items()}
        assert sum(n for _,n in self.rows.values())==self.n
        assert sum(n for (flag,_),(_,n) in self.rows.items() if flag)==self.marked
        self.log = lru_cache(maxsize=50000)(self.log)

    def log(self,mark,history,sign,baseline):
        row = self.rows.get((mark,history))
        if row is None:
            return log2(baseline)
        counts,n = row
        return log2((K*baseline+counts[sign])/(K+n))


def path_totals(nodes,edges,source,sink,audit):
    empty = (0.,)*(len(MODELS))
    def combine(rows):
        return tuple(partition.logsum([r[i] for r in rows]) for i in range(len(MODELS)))
    if audit:
        got = {sink:empty}
        for x in reversed(nodes[:-1]):
            got[x] = combine([tuple(a+b for a,b in zip(w,got[y],strict=True))
                    for y,w in edges.get(x,()) if got[y][0]!=partition.NEG])
        return got[source]
    incoming = defaultdict(list)
    for x,next_rows in edges.items():
        for y,w in next_rows:
            incoming[y].append((x,w))
    got = {source:empty}
    for y in nodes[1:]:
        got[y] = combine([tuple(a+b for a,b in zip(w,got[x],strict=True))
                for x,w in incoming[y] if got[x][0]!=partition.NEG])
    return got[sink]


def score(raw,widths,models,fit,alphabet,audit,budget):
    n,size = len(raw),len(alphabet)
    start = log2((fit.starts[raw[:2]]+1/size**2)/(fit.starts.total()+1))
    probabilities = [(raw[i-2:i],raw[i],transitions.base_probability(fit,raw[i-2:i+1],size,audit))
                     for i in range(2,n)]
    static = start+fsum(log2(q) for _,_,q in probabilities)
    tables = []
    for model in models:
        prefix = [0.,0.,0.]
        corrections = [0.,0.]
        for i,(history,c,q) in enumerate(probabilities,2):
            if i==n-1:
                untargeted = log2(q)
                change = 0.
            else:
                untargeted = model.log(0,history,c,q)
                change = model.log(1,history,c,q)-untargeted
            prefix.append(prefix[-1]+untargeted)
            corrections.append(change)
        tables.append((model.offset,prefix,corrections))
    nodes,topology,source,sink = partition.graph(n)
    edges = {}
    for a,targets in topology.items():
        budget()
        first = a[0]
        outgoing = []
        for b,role in targets:
            last = b[0]
            w = widths.weight(last-first,role)+(widths.continue_log if b!=sink else 0.)
            terms = []
            for offset,ordinary,replacement in tables:
                cut = last if offset==-1 else first
                correction = replacement[cut+offset] if eligible(n,cut) else 0.
                if audit:
                    correction += ordinary[last]-ordinary[first]
                terms.append(w+correction)
            outgoing.append((b,(w,*terms)))
        edges[a] = outgoing
    normal,*totals = path_totals(nodes,edges,source,sink,audit)
    values = [b-normal+start+(ordinary[-1] if not audit else 0.)
              for b,(_,ordinary,_) in zip(totals,tables,strict=True)]
    assert max(values)<1e-9
    return dict(zip(MODELS,(*values,static),strict=True))


def compare(groups,seed,audit):
    differences = {a+'-'+b:{g:(v['scores'][a]-v['scores'][b])/v['n'] for g,v in groups.items()}
                   for a,b in CONTRASTS}
    a,b = (differences[key] for key in ('BEFORE_REAL-BEFORE_DECOY','AFTER_REAL-AFTER_DECOY'))
    differences['BEFORE_PLACEMENT_MINUS_AFTER'] = {g:a[g]-b[g] for g in a}
    result = {}
    m = transitions.MARGIN
    for i,(name,d) in enumerate(differences.items()):
        e = partition.effects.effect(d,seed+i,audit)[0]
        result[name] = e | dict(positive=min(e['mean'],e['deletion'][0])>m and e['range'][0]>0.,
            negative=max(e['mean'],e['deletion'][1])<-m and e['range'][1]<0.,
            equivalent=max(map(abs,(e['mean'],*e['deletion'],*e['range'])))<m)
    return result


def qualify():
    real = [['a','ab','b','aab','aa','ab'],['ab','b','aaa','bb','aa','b']]
    fake = []
    for z in real:
        raw = ''.join(z[2:-2])
        widths = [len(w) for w in z[2:-2]][::-1]
        fake.append([*z[:2],raw[:widths[0]],raw[widths[0]:],*z[-2:]])
    w = previous.Widths(real)
    assert w.counts==previous.Widths(fake).counts
    letters = [''.join(z) for z in real]
    fit = transitions.counts(letters,False)
    exact = transitions.counts(letters,True)
    models = [Marks(rows,offset,False) for _,offset in SIDES for rows in (real,fake)]
    checks = [Marks(rows,offset,True) for _,offset in SIDES for rows in (real,fake)]
    assert all(a.rows==b.rows for a,b in zip(models,checks,strict=True))
    assert len({(z.n,z.marked) for z in models})==1
    texts = [''.join(z) for z in product('ab',repeat=5)]
    a = [score(t,w,models,fit,'ab',False,lambda:None) for t in texts]
    b = [score(t,w,checks,exact,'ab',True,lambda:None) for t in texts]
    assert all(abs(fsum(2.**r[m] for r in a)-1.)<1e-12 for m in MODELS)
    assert max(abs(u[m]-v[m]) for u,v in zip(a,b,strict=True) for m in MODELS)<1e-11
    for audit,parameters in ((False,fit),(True,exact)):
        blank = [Marks([],offset,audit) for _,offset in SIDES for _ in (0,1)]
        result = score('aababbba',w,blank,parameters,'ab',audit,lambda:None)
        assert max(result.values())-min(result.values())<1e-11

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
            shifted[l],movement[l] = relocate(r['tokens'],view,l)
        moved = {l for l,n in movement.items() if n>=1}
        groups = {src[l]['group'] for l in moved}
        support = dict(lines=len(src),groups=len({r['group'] for r in src.values()}),
            moved_lines=len(moved),moved_groups=len(groups),displaced=sum(movement.values()),
            passes=len(moved)>=150 and len(groups)>=25)
        views[view] = dict(support=support,movement=movement)
        frames[view] = (texts,shifted)
        checkpoint(dict(view=view,stage='DECOY_SUPPORT',**support))
    prefix = 'MATCHED_BOUNDARY_SIDES_'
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
            widths = previous.Widths(actual)
            assert widths.counts==previous.Widths(relocated).counts
            models = [Marks(lines,offset,audit) for _,offset in SIDES for lines in (actual,relocated)]
            assert len({(z.n,z.marked) for z in models})==1
            assert models[0].n==line_fit.n-len(fitting)
            query = sorted(l for l,r in src.items() if r['fold']==fold)
            for l in query:
                g = src[l]['group']
                assert g not in fit_groups
                signs=texts[l]
                budget()
                values = score(signs,widths,models,line_fit,alphabet,audit,budget)
                groups[g].append(dict(locus=l,page=src[l]['page'],n=len(signs),scores=values))
            info = dict(lines=len(query),fit_groups=len(fit_groups),fit_events=line_fit.n,
                marked=models[0].marked,mark_opportunities=models[0].n,
                identity_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_SIGN_SCORES',fold=fold,**info))
            for model in models:
                model.log.cache_clear()
            del models
            gc.collect()
        ledger = {g:dict(lines=rows,n=sum(r['n'] for r in rows),
                  scores={m:fsum(r['scores'][m] for r in rows) for m in MODELS}) for g,rows in groups.items()}
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1926000+100*i,audit))
    key = 'BEFORE_PLACEMENT_MINUS_AFTER'
    status = 'OPEN'
    for field,name in (('positive','BEFORE_WINS'),('negative','AFTER_WINS'),('equivalent','SIDE_EQUIVALENCE')):
        if all(v['comparison'][key][field] for v in views.values()):
            status = name
            break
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
            for row,split,folds in previous.previous.fixture():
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
        checks=['identical side mark frequencies','complete binary normalization','empty-role identity',
                'absolute versus factored densities','both full-size invented phases']))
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
