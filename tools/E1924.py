"""Compare recorded and relocated training cuts in complete unspaced forecasts."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, product
from math import exp2, fsum, log2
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
from tools import E1922 as previous

transitions = previous.previous
context,markers = previous.context,previous.markers
base,page,encode = previous.base,previous.page,previous.encode
partition = context.partition
SOURCE = previous.SOURCE
OUT = 'results/E1924'
REG = 'data/metadata/E1924_registration.json'
PROTOCOL = 'experiments/E1924_MATCHED_WORD_RESET_PROTOCOL.md'
CODE = 'tools/E1924.py'
HARD_SECONDS = 900
MODELS = ('RECORDED','DECOY','STATIC_TWO')
CONTRASTS = (('RECORDED','DECOY'),('RECORDED','STATIC_TWO'),('DECOY','STATIC_TWO'))


def decoy(words,view,locus):
    sizes = [len(w) for w in words]
    internal = sizes[1:-1]
    seed = int.from_bytes(sha256(encode(['E1924',view,locus])).digest()[:8],'big')
    Random(seed).shuffle(internal)
    altered = [sizes[0],*internal,sizes[-1]]
    assert sorted(altered[1:-1])==sorted(sizes[1:-1])
    a,b = list(accumulate(sizes)),list(accumulate(altered))
    src = ''.join(words)
    shifted = [src[i:j] for i,j in zip([0,*b[:-1]],b,strict=True)]
    assert ''.join(shifted)==src and shifted[0]==words[0] and shifted[-1]==words[-1]
    return shifted,len(set(a)-set(b))


class Segments:
    def __init__(self,lines,alphabet,audit):
        self.alphabet = frozenset(alphabet)
        self.audit = audit
        counts = [Counter(),Counter(),Counter()]
        words = []
        for line in lines:
            for i,w in enumerate(line):
                role = 0 if i==0 else 2 if i==len(line)-1 else 1
                counts[role][len(w)] += 1
                words.append((w,role))
        self.widths = counts
        self.width_totals = [log2(r.total()+1) for r in counts]
        self.maximum = max(map(max,counts))
        self.continuation = log2((len(words)-len(lines))/len(words))
        self.model = partition.spelling.Spelling(words,audit)
        assert self.model.alphabet.keys()<=self.alphabet
        self.missing = len(self.alphabet-self.model.alphabet.keys())
        self.log_symbol = lru_cache(maxsize=50000)(self.log_symbol)

    def log_symbol(self,n,i,prefix,role,c):
        unseen = self.model.size-1
        if self.audit:
            q = self.model.rational(n,i,prefix,role,c)
            u = self.model.rational(n,i,prefix,role,unseen)
        else:
            p,_ = self.model.distribution(n,i,prefix,role)
            q,u = p[c],p[unseen]
        if self.missing:
            value = q/self.missing if c==unseen else q
        else:
            assert c!=unseen
            value = q/(1-u)
        assert 0.<value<=1.
        return log2(value)

    def width_log(self,n,role):
        amount = self.widths[role][n]
        return (log2(amount+exp2(-n)) if amount else -n)-self.width_totals[role]

    def unigram_prefix(self,codes):
        values = [0.]
        for c in codes:
            values.append(values[-1]+self.log_symbol(self.maximum+1,0,(),1,c))
        return values

    def segment_log(self,codes,i,j,role,unigrams):
        n = j-i
        if n>self.maximum:
            return unigrams[j]-unigrams[i]
        return fsum(self.log_symbol(n,k,codes[max(i,i+k-2):i+k],role,codes[i+k]) for k in range(n))


def path_totals(nodes, edges, source, sink, audit):
    def sum_channel(channels):
        return tuple(partition.logsum([v[i] for v in channels]) for i in range(3))
    if audit:
        totals = {sink:(0.,0.,0.)}
        for x in reversed(nodes[:-1]):
            totals[x] = sum_channel([tuple(a+b for a,b in zip(values,totals[y],strict=True))
                              for y,values in edges.get(x,()) if totals[y][0]!=partition.NEG])
        return totals[source]
    incoming = defaultdict(list)
    for x,future in edges.items():
        for y,values in future:
            incoming[y].append((x,values))
    totals = {source:(0.,0.,0.)}
    for y in nodes[1:]:
        totals[y] = sum_channel([tuple(a+b for a,b in zip(values,totals[x],strict=True))
                            for x,values in incoming[y] if totals[x][0]!=partition.NEG])
    return totals[sink]


def renewal_scores(text,recorded,invented,audit,budget):
    assert recorded.model.alphabet==invented.model.alphabet
    assert recorded.widths==invented.widths and recorded.maximum==invented.maximum
    assert recorded.continuation==invented.continuation
    codes = recorded.model.convert(text)
    real_prefix = recorded.unigram_prefix(codes)
    fake_prefix = invented.unigram_prefix(codes)
    nodes,topology,source,sink = partition.graph(len(text))
    edges,cached = {},{}
    for x,targets in topology.items():
        budget()
        i = x[0]
        outgoing = []
        for y,role in targets:
            j = y[0]
            key = i,j,role
            if key not in cached:
                w = recorded.width_log(j-i,role)
                if y!=sink:
                    w += recorded.continuation
                cached[key] = (w,w+recorded.segment_log(codes,i,j,role,real_prefix),
                                 w+invented.segment_log(codes,i,j,role,fake_prefix))
            outgoing.append((y,cached[key]))
        edges[x]=outgoing
    norm,a,b = path_totals(nodes,edges,source,sink,audit)
    assert norm<=1e-10 and a<=norm+1e-10 and b<=norm+1e-10
    return a-norm,b-norm


def static_score(text,fit,audit):
    size = len(transitions.ALPHABET)
    start = log2((fit.starts[text[:2]]+1/size**2)/(fit.starts.total()+1))
    if audit:
        n = transitions.counts([text],True).triples
        terms = (m*log2(transitions.base_probability(fit,w,size,True)) for w,m in sorted(n.items()))
    else:
        terms = (log2(transitions.base_probability(fit,a+b+c,size,False))
                 for a,b,c in zip(text,text[1:],text[2:]))
    return start+fsum(terms)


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
            shifted[l],movement[l] = decoy(r['tokens'],view,l)
        moved = {l for l,n in movement.items() if n>=2}
        groups = {src[l]['group'] for l in moved}
        support = dict(lines=len(src),groups=len({r['group'] for r in src.values()}),
            moved_lines=len(moved),moved_groups=len(groups),displaced=sum(movement.values()),
            passes=len(moved)>=150 and len(groups)>=25)
        views[view] = dict(support=support,movement=movement)
        frames[view] = (texts,shifted)
        checkpoint(dict(view=view,stage='DECOY_SUPPORT',**support))
    prefix = 'MATCHED_WORD_RESET_'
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
            record = Segments([src[l]['tokens'] for l in fitting],alphabet,audit)
            alternative = Segments([shifted[l] for l in fitting],alphabet,audit)
            assert record.model.events[(0,)]==alternative.model.events[(0,)]
            assert record.widths==alternative.widths and record.model.alphabet==alternative.model.alphabet
            query = sorted(l for l,r in src.items() if r['fold']==fold)
            for l in query:
                g = src[l]['group']
                assert g not in fit_groups
                signs=texts[l]
                a,b = renewal_scores(signs,record,alternative,audit,budget)
                values = dict(RECORDED=a,DECOY=b,STATIC_TWO=static_score(signs,line_fit,audit))
                groups[g].append(dict(locus=l,page=src[l]['page'],n=len(signs),scores=values))
            info = dict(lines=len(query),fit_groups=len(fit_groups),fit_events=line_fit.n,
                missing=sorted(set(alphabet)-record.model.alphabet.keys()),
                identity_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_SIGN_SCORES',fold=fold,**info))
            record.log_symbol.cache_clear()
            alternative.log_symbol.cache_clear()
            del record,alternative
            gc.collect()
        ledger = {g:dict(lines=rows,n=sum(r['n'] for r in rows),
                  scores={m:fsum(r['scores'][m] for r in rows) for m in MODELS}) for g,rows in groups.items()}
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1924000+100*i,audit))
    passes = lambda c,k:all(v['comparison'][c][k] for v in views.values())
    if passes('RECORDED-DECOY','positive') and passes('RECORDED-STATIC_TWO','positive'):
        status = 'RECORDED_WINS'
    elif passes('RECORDED-DECOY','positive'):
        status = 'BOUNDARIES_ONLY'
    elif passes('RECORDED-DECOY','equivalent'):
        status = 'BOUNDARY_EQUIVALENCE'
    else:
        status = 'OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    real = [['a','ab','bbbb','bb'],['ab','bba','aa','bbb']]
    displaced = [['a','abbb','bb','bb'],['ab','bb','aaa','bbb']]
    assert [''.join(line) for line in real]==[''.join(line) for line in displaced]
    for alphabet in ('ab','abc'):
        fit = Segments(real,alphabet,False),Segments(displaced,alphabet,False)
        inverse = Segments(real,alphabet,True),Segments(displaced,alphabet,True)
        source = [''.join(t) for t in product(alphabet,repeat=4)]
        p = [renewal_scores(t,*fit,False,lambda:None) for t in source]
        q = [renewal_scores(t,*inverse,True,lambda:None) for t in source]
        assert max(abs(a-b) for z,v in zip(p,q,strict=True) for a,b in zip(z,v,strict=True))<1e-11
        assert all(abs(fsum(2.**z[i] for z in p)-1.)<1e-12 for i in (0,1))
    original = ['aa','b','aca','ab','a','cc','b']
    alternative,moved = decoy(original,'owned','fixture')
    assert ''.join(original)==''.join(alternative)
    assert sorted(map(len,original[1:-1]))==sorted(map(len,alternative[1:-1]))
    assert moved==2


def fixture():
    alphabet = transitions.ALPHABET
    codes = {glyph:'123456789abcdefghijklmnopq'[i] for i,glyph in enumerate(alphabet)}
    for row,split,folds in context.adjacent_fixture():
        raw = ''.join(row['tokens'])
        widths = [3,5,4,6,1,3,5,5]
        ends = list(accumulate(widths))
        assert ends[-1]==len(raw)
        words = [raw[a:b] for a,b in zip([0,*ends[:-1]],ends,strict=True)]
        units = [['A'+codes[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds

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
            for row,split,folds in fixture():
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
        checks=['complete length-conditional normalization','matched source widths','missing sign allocation',
                'independent reverse graph evaluation','both full-size invented phases']))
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
