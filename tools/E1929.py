"""Generate from the matched E1924 spelling reset laws and check recurrence."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import fsum, gcd, lcm, log2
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
from tools import E1920 as generation, E1924 as previous

transitions = previous.transitions
context,markers = previous.context,previous.markers
base,page,encode = previous.base,previous.page,previous.encode
free,partition,held = generation.free,generation.partition,generation.held
SOURCE = previous.SOURCE
OUT = 'results/E1929'
REG = 'data/metadata/E1929_registration.json'
PROTOCOL = 'experiments/E1929_SPELLING_RESET_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1929.py'
WEIGHTS = generation.WEIGHTS
HARD_SECONDS = 1200
DRAWS = 3
MODELS = ('RECORDED','RELOCATED')
READOUTS = ('inferred','emitted')
CONTRASTS = (('RECORDED','RELOCATED'),('RECORDED','observed'),('RELOCATED','observed'))


def seeded(*labels):
    return Random(int.from_bytes(sha256(encode(['E1929',*labels])).digest()[:8],'big'))


def tickets(weighted,audit):
    den=lcm(*(p.denominator for _,p in weighted))
    integers=[(k,p.numerator*(den//p.denominator)) for k,p in weighted]
    common=gcd(*(n for _,n in integers))
    return generation.TicketTable([(k,n//common) for k,n in integers],audit)


class WidthPaths:
    def __init__(self,counts,n_lines,maximum,audit):
        self.audit=audit
        totals=[r.total() for r in counts]
        words=sum(totals)
        self.rho=Fraction(words-n_lines,words)
        self.weights=[[Fraction(0)]+[Fraction(counts[role][n]*(2**n)+1,(totals[role]+1)*(2**n))
                                     for n in range(1,maximum+1)] for role in range(3)]
        self.tail=[Fraction(0)]
        self.must_continue=[Fraction(0)]
        for n in range(1,maximum+1):
            ws=range(n-1,0,-1) if audit else range(1,n)
            internal=sum((self.rho*self.weights[1][w]*self.tail[n-w] for w in ws),Fraction(0))
            self.tail.append(self.weights[2][n]+internal)
            self.must_continue.append(internal)
        self.tables={}

    def candidates(self,n,state):
        if state==0:
            return [((w,0),self.rho*self.weights[0][w]*self.must_continue[n-w]) for w in range(1,n-1)]
        values=[((w,1),self.rho*self.weights[1][w]*self.tail[n-w]) for w in range(1,n)]
        if state==2:
            values.append(((n,2),self.weights[2][n]))
        return values

    def draw(self,n,rng):
        total=n
        path=[]
        state=0
        while n:
            key=n,state
            if key not in self.tables:
                self.tables[key]=tickets(self.candidates(n,state),self.audit)
            width,role=self.tables[key].draw(rng)
            path.append((width,role))
            n-=width
            state=min(state+1,2)
        assert len(path)>=3 and sum(x for x,_ in path)==total
        assert [r for _,r in path]==[0]+[1]*(len(path)-2)+[2]
        return path


class GlyphDraw:
    def __init__(self,segments,alphabet,audit):
        self.segments=segments
        self.alphabet=tuple(alphabet)
        self.audit=audit
        self.table=lru_cache(maxsize=8192)(self.table)

    def table(self,n,j,prefix,role):
        s=self.segments
        model=s.model
        unseen=model.size-1
        if self.audit:
            numerator=[model.rational(n,j,prefix,role,i) for i in range(model.size)]
            p=numerator[unseen]
            weights=[(c,numerator[model.alphabet.get(c,unseen)] if c in model.alphabet else p/s.missing)
                     for c in self.alphabet]
            if not s.missing:
                weights=[(c,q/(1-p)) for c,q in weights]
            assert sum(q for _,q in weights)==1
            return tickets(weights,True)
        num,den=[1]*model.size,model.size
        for key in model.keys(n,j,prefix,role):
            if key not in model.events:
                continue
            row=model.events[key]
            prior=1 if key[0]==0 else 16 if key[0]==4 else 8
            num=[row[i]*den+prior*x for i,x in enumerate(num)]
            den*=model.totals[key]+prior
        assert sum(num)==den
        if s.missing:
            counts=[(c,num[model.alphabet[c]]*s.missing if c in model.alphabet else num[unseen])
                    for c in self.alphabet]
            assert sum(x for _,x in counts)==den*s.missing
        else:
            counts=[(c,num[model.alphabet[c]]) for c in self.alphabet]
            assert sum(x for _,x in counts)==den-num[unseen]
        common=gcd(*(n for _,n in counts))
        return generation.TicketTable([(c,n//common) for c,n in counts],False)

    def word(self,n,role,rng):
        raw=[]
        encoded=[]
        model=self.segments.model
        for j in range(n):
            c=self.table(n,j,tuple(encoded[-2:]),role).draw(rng)
            raw.append(c)
            encoded.append(model.alphabet.get(c,model.size-1))
        return ''.join(raw)


def qualify():
    words=[['a','ab','bbbb','bb'],['ab','bba','aa','bbb']]
    a=previous.Segments(words,'ab',False)
    pa,pb=(WidthPaths(a.widths,len(words),128,audit) for audit in (False,True))
    for n in (*range(3,19),128):
        assert pa.draw(n,seeded('owned',n))==pb.draw(n,seeded('owned',n))
    for n in range(3,8):
        nodes,topology,start,sink=partition.graph(n)
        accum={sink:Fraction(1)}
        for x in reversed(nodes[:-1]):
            accum[x]=sum((pa.weights[r][y[0]-x[0]]*(1 if y==sink else pa.rho)*accum[y]
                          for y,r in topology.get(x,())),Fraction(0))
        assert accum[start]==sum(p for _,p in pa.candidates(n,0))
    for alphabet in ('ab','abc'):
        p,q=(GlyphDraw(previous.Segments(words,alphabet,audit),alphabet,audit) for audit in (False,True))
        for n,role in product(range(1,10),range(3)):
            assert p.word(n,role,seeded('owned',n,role))==q.word(n,role,seeded('owned',n,role))
            for j in range(n):
                prefix=(0,1)[2-min(j,2):]
                t=p.table(n,j,prefix,role)
                expected=q.table(n,j,prefix,role)
                assert (t.labels,t.weights)==(expected.labels,expected.weights)
                for let,num in zip(t.labels,t.weights,strict=True):
                    c=p.segments.model.alphabet.get(let,p.segments.model.size-1)
                    assert abs(log2(Fraction(num,t.total))-p.segments.log_symbol(n,j,prefix,role,c))<1e-11


def simulate(locus,n,view,widths,arms,budget):
    records={m:[] for m in MODELS}
    width_ids=[]
    hashes={m:[] for m in MODELS}
    for j in range(DRAWS):
        budget()
        weights=widths.draw(n,seeded('width',view,locus,j))
        width_ids.append(sha256(encode(weights)).hexdigest())
        for mode,factory in arms.items():
            fresh=[factory.word(w,r,seeded('word',view,locus,j,k)) for k,(w,r) in enumerate(weights)]
            assert list(map(len,fresh))==[w for w,_ in weights]
            records[mode].append(fresh)
            hashes[mode].append(sha256(encode(fresh)).hexdigest())
    return records,dict(widths=width_ids,words=hashes)


def group_rates(loci,src,generated,law,weight,stock,audit,budget):
    recorded,ordered=free.GroupMoments(),free.GroupMoments()
    values={k:{m:[free.GroupMoments() for _ in range(DRAWS)] for m in MODELS} for k in READOUTS}
    for l in loci:
        budget()
        words=src[l]['tokens']
        raw=''.join(words)
        hats={raw:context.prior_line(raw,law,weight,audit,budget)}
        ordered.add(hats[raw],stock)
        recorded.add(Counter(words),stock)
        for mode in MODELS:
            for j,parts in enumerate(generated[l][mode]):
                z=''.join(parts)
                if z not in hats:
                    hats[z]=context.prior_line(z,law,weight,audit,budget)
                values['inferred'][mode][j].add(hats[z],stock)
                values['emitted'][mode][j].add(Counter(parts),stock)
    assert all(a.summary()['word_count']==b.summary()['word_count']
               for a,b in zip(values['emitted']['RECORDED'],values['emitted']['RELOCATED'],strict=True))
    return dict(observed=recorded.summary(),ordered=ordered.summary(),
        models={kind:{mode:[m.summary() for m in rs] for mode,rs in arms.items()} for kind,arms in values.items()})

def contrast(ledger,seed,audit):
    differences = {}
    for i,(a,b) in enumerate(CONTRASTS):
        values = {}
        for j,(metric,margin) in enumerate(free.MARGINS.items()):
            points = {}
            for g,r in ledger.items():
                if r['ordered'][metric] is None:
                    continue
                x = [item[metric] for item in r[a]]
                y = [r[b][metric]]*DRAWS if b=='observed' else [item[metric] for item in r[b]]
                points[g] = [p-q for p,q in zip(x,y,strict=True)]
            d = {g:fsum(z)/DRAWS for g,z in points.items()}
            stats = partition.effects.effect(d,seed+10*i+j,audit)[0]
            cohort = [fsum(z[k] for z in points.values())/len(points) for k in range(DRAWS)]
            values[metric] = stats | dict(cohort=cohort,
                positive=min(stats['mean'],stats['deletion'][0],*cohort)>margin and stats['range'][0]>0.,
                negative=max(stats['mean'],stats['deletion'][1],*cohort)<-margin and stats['range'][1]<0.,
                equivalent=max(map(abs,(stats['mean'],*stats['deletion'],*stats['range'],*cohort)))<margin)
        differences[a+'-'+b] = values
    return differences


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,weights):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames = {},{}
    for view,src in entries.items():
        texts = transitions.projection(src)
        assert all(len(t)>=3 and set(t)<=set(transitions.ALPHABET) for t in texts.values())
        pages = defaultdict(list)
        shifted,movement = {},{}
        for l,r in src.items():
            budget()
            shifted[l],movement[l] = previous.decoy(r['tokens'],view,l)
            pages[r['page']].append(l)
        for members in pages.values():
            assert len({(src[l]['group'],src[l]['fold']) for l in members})==1
        moved = {l for l,n in movement.items() if n>=2}
        groups = {src[l]['group'] for l in moved}
        support = dict(lines=len(src),groups=len({r['group'] for r in src.values()}),
            moved_lines=len(moved),moved_groups=len(groups),displaced=sum(movement.values()),
            passes=len(moved)>=150 and len(groups)>=25)
        views[view] = dict(support=support,movement=movement)
        frames[view] = (texts,pages,shifted)
        checkpoint(dict(view=view,stage='MATCHED_RESET_SUPPORT',**support))
    prefix = 'SPELLING_RESET_RECURRENCE_'
    if not all(r['support']['passes'] for r in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,pages,shifted = frames[view]
        rows = markers.spelling.project(src,audit,budget)
        records,ledgers,fits,page_ids = {},{},{},{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fitting,law = held.fold_member(src,rows,fold,audit)
            fit_groups = {r['group'] for r in fitting.values()}
            all_words = [r['tokens'] for r in fitting.values()]
            prior = previous.Segments(all_words,transitions.ALPHABET,audit)
            placebo = previous.Segments([shifted[l] for l in fitting],transitions.ALPHABET,audit)
            assert prior.widths==placebo.widths and prior.model.alphabet==placebo.model.alphabet
            assert prior.model.events[(0,)]==placebo.model.events[(0,)]
            stock = {w for r in fitting.values() for w in r['tokens']}
            query = {p:ls for p,ls in pages.items() if src[ls[0]]['fold']==fold}
            lengths = [len(texts[l]) for ls in query.values() for l in ls]
            widths = WidthPaths(prior.widths,len(fitting),max(lengths),audit)
            arms = {name:GlyphDraw(m,transitions.ALPHABET,audit) for name,m in zip(MODELS,(prior,placebo),strict=True)}
            emitted = {}
            for ls in query.values():
                for l in ls:
                    assert l not in records
                    emitted[l],records[l] = simulate(l,len(texts[l]),view,widths,arms,budget)
            groups = defaultdict(list)
            for p,ls in query.items():
                page_ids[p] = dict(lines=len(ls),n=sum(len(texts[l]) for l in ls),
                                   locus_sha=sha256(encode(sorted(ls))).hexdigest())
                for l in ls:
                    groups[src[l]['group']].append(l)
            for g,ls in sorted(groups.items()):
                assert g not in fit_groups and g not in ledgers
                ledgers[g] = group_rates(ls,src,emitted,law,weights[str(fold)],stock,audit,budget)
            info = dict(pages=len(query),lines=len(emitted),groups=len(groups),
                        fit_groups=len(fit_groups),fit_events=sum(len(texts[l])-2 for l in fitting))
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='GENERATED_GROUP_RATES',fold=fold,**info))
            law.log_symbol.cache_clear()
            for factory in arms.values():
                factory.table.cache_clear()
            del law,arms
            gc.collect()
        comparisons={}
        for j,kind in enumerate(READOUTS):
            simple={g:dict(observed=r['observed'],ordered=r['ordered'],**r['models'][kind])
                    for g,r in ledgers.items()}
            comparisons[kind]=contrast(simple,1929000+100*i+1000*j,audit)
        views[view].update(ledger=ledgers,fits=fits,identities=records,geometry=page_ids,comparison=comparisons)
    key='RECORDED-RELOCATED'
    status='OPEN'
    for field,name in (('positive','RECORDED_ADDS'),('negative','RELOCATED_ADDS'),('equivalent','RECURRENCE_EQUIVALENCE')):
        if all(v['comparison']['inferred'][key]['recurrence'][field] for v in views.values()):
            status=name
            break
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,weights,owned=False):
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
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned,weights)
        budget()
        assert len(encode(result))<=8*1024**2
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
        weights = {str(i):.5 for i in range(5)}
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,weights,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['views'])==2 and all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact width path masses and integer tickets','exact normalized glyph probabilities',
                'emitted versus inferred segments','both full-size invented phases']))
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
    weights = {k:v['before_probability'] for k,v in base.load(WEIGHTS)['learned_weights'].items()}
    assert set(weights)=={str(i) for i in range(5)} and all(0.<=w<=1. for w in weights.values())
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze,weights)))


if __name__=='__main__':
    main()
