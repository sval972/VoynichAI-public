"""Compare intact and recombined lexical forecasts for full unspaced lines."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log2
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
OUT = 'results/E1928'
REG = 'data/metadata/E1928_registration.json'
PROTOCOL = 'experiments/E1928_COMPLETE_WORD_RECOMBINATION_PROTOCOL.md'
CODE = 'tools/E1928.py'
HARD_SECONDS = 900
MODELS = ('WHOLE','HALVES','SPELL','STATIC_TWO')
CONTRASTS = (('WHOLE','HALVES'),('WHOLE','SPELL'),('HALVES','SPELL'),
             ('WHOLE','STATIC_TWO'),('HALVES','STATIC_TWO'))


def split(w):
    at = len(w)//2
    return w[:at],w[at:]


def add_inventory(text,weight,signs,pairs):
    for c in text:
        signs[c] += weight
    for a,b in zip(text,text[1:]):
        pairs[a+b] += weight


class Lexicon:
    def __init__(self,lines):
        types = defaultdict(Counter)
        for words in lines:
            for i,w in enumerate(words):
                role = 0 if i==0 else 2 if i==len(words)-1 else 1
                types[len(w),role][w] += 1
        self.types = {key:(ts,ts.total(),len(ts)) for key,ts in types.items()}
        self.cells = {}
        productive,tokens=0,0
        unusual=Fraction(0)
        for (width,role),ts in types.items():
            if width==1:
                continue
            cells = defaultdict(list)
            seen_chars,seen_pairs=Counter(),Counter()
            for w,n in ts.items():
                a,b=split(w)
                cells[a[-1]+b[0]].append((a,b,n))
                add_inventory(w,n,seen_chars,seen_pairs)
            match_chars,match_pairs=Counter(),Counter()
            for face,rows in cells.items():
                left,right=Counter(),Counter()
                for a,b,n in rows:
                    left[a]+=n
                    right[b]+=n
                total=left.total()
                assert total==right.total()==sum(n for _,_,n in rows)
                self.cells[width,role,face]=(left,right,total)
                for pool in (left,right):
                    for frag,m in pool.items():
                        add_inventory(frag,m,match_chars,match_pairs)
                match_pairs[face]+=total
                outside=total**2-sum(left[a]*right[b] for a,b,_ in rows)
                assert outside>=0
                if outside:
                    productive+=1
                    tokens+=total
                    unusual+=Fraction(outside,total)
            assert match_chars==seen_chars and match_pairs==seen_pairs
        self.support=dict(cells=productive,tokens=tokens,novel_mass=float(unusual),
                          passes=productive>=25 and tokens>=250)

    def increments(self,w,role,spelling,audit):
        item=self.types.get((len(w),role))
        if item is None:
            return spelling,spelling
        words,total,backoff=item
        intact=words[w]
        if len(w)==1:
            recombined=intact
        else:
            a,b=split(w)
            cell=self.cells.get((len(w),role,a[-1]+b[0]))
            recombined=0
            if cell is not None:
                left,right,n=cell
                mul=left[a]*right[b]
                recombined=Fraction(mul,n) if audit else mul/n
        smooth=log2(backoff)+spelling
        den=log2(total+backoff)
        return tuple((partition.logsum([log2(c),smooth]) if c else smooth)-den
                     for c in (intact,recombined))


def complete_scores(raw,segments,lex,audit,budget):
    codes=segments.model.convert(raw)
    unigrams=segments.unigram_prefix(codes)
    nodes,topology,source,sink=partition.graph(len(raw))
    matched,independent,cached={},{},{}
    for x,targets in topology.items():
        budget()
        a=x[0]
        whole,halves=[],[]
        for y,role in targets:
            b=y[0]
            key=(a,b,role)
            if key not in cached:
                w=segments.width_log(b-a,role)+(segments.continuation if y!=sink else 0.)
                spell=segments.segment_log(codes,a,b,role,unigrams)
                full,parts=lex.increments(raw[a:b],role,spell,audit)
                cached[key]=w,w+spell,w+full,w+parts
            w,spell,l,r=cached[key]
            whole.append((y,(w,spell,l)))
            halves.append((y,(w,spell,r)))
        matched[x],independent[x]=whole,halves
    den,s,a=previous.path_totals(nodes,matched,source,sink,audit)
    d,t,b=previous.path_totals(nodes,independent,source,sink,audit)
    assert den==d and s==t and max(s,a,b)<=den+1e-10
    return dict(WHOLE=a-den,HALVES=b-den,SPELL=s-den)


def compare(groups,seed,audit):
    output={}
    for i,(a,b) in enumerate(CONTRASTS):
        d={g:(r['scores'][a]-r['scores'][b])/r['n'] for g,r in groups.items()}
        q=partition.effects.effect(d,seed+i,audit)[0]
        m=transitions.MARGIN
        val=(q['mean'],*q['deletion'],*q['range'])
        output[a+'-'+b]=q | dict(positive=min(q['mean'],q['deletion'][0])>m and q['range'][0]>0.,
            negative=max(q['mean'],q['deletion'][1])<-m and q['range'][1]<0.,
            equivalent=max(map(abs,val))<m)
    return output


def evaluate(raw,split_folios,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split_folios,folds,audit,budget,owned)
    views,frames={},{}
    for view,src in entries.items():
        texts=transitions.projection(src)
        assert all(len(t)>=3 and set(t)<=set(transitions.ALPHABET) for t in texts.values())
        fit_info,lexicons={},{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fitting={l for l,r in src.items() if r['fold']!=fold}
            lex=Lexicon([r['tokens'] for l,r in src.items() if l in fitting])
            lexicons[fold]=lex
            info=lex.support | dict(fit_lines=len(fitting),fit_groups=len({src[l]['group'] for l in fitting}))
            fit_info[str(fold)]=info
            checkpoint(dict(view=view,stage='MATCHED_HALF_SUPPORT',fold=fold,**info))
        views[view]=dict(fit_support=fit_info,lines=len(src))
        frames[view]=(texts,lexicons)
    prefix='COMPLETE_WORD_RECOMBINATION_'
    if not all(all(x['passes'] for x in v['fit_support'].values()) for v in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,lexicons=frames[view]
        scored,fits=defaultdict(list),{}
        for fold,lex in sorted(lexicons.items()):
            budget()
            fit={l:r for l,r in src.items() if r['fold']!=fold}
            excluded={r['group'] for r in fit.values()}
            static=transitions.counts([texts[l] for l in fit],audit)
            segments=previous.Segments([r['tokens'] for r in fit.values()],transitions.ALPHABET,audit)
            for (width,role),(_,n,_) in lex.types.items():
                assert n==segments.widths[role][width]
            query=sorted(l for l,r in src.items() if r['fold']==fold)
            for l in query:
                g=src[l]['group']
                assert g not in excluded
                s=complete_scores(texts[l],segments,lex,audit,budget)
                s['STATIC_TWO']=previous.static_score(texts[l],static,audit)
                scored[g].append(dict(locus=l,page=src[l]['page'],n=len(texts[l]),scores=s))
            info=dict(lines=len(query),fit_events=static.n,fit_groups=len(excluded),
                      identity_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)]=info
            checkpoint(dict(view=view,stage='HELD_COMPLETE_SCORES',fold=fold,**info))
            segments.log_symbol.cache_clear()
            del segments
            gc.collect()
        ledger={g:dict(lines=rows,n=sum(r['n'] for r in rows),
                 scores={m:fsum(r['scores'][m] for r in rows) for m in MODELS})
                for g,rows in scored.items()}
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1928000+100*i,audit))
    beats=lambda key,field:all(v['comparison'][key][field] for v in views.values())
    if beats('WHOLE-HALVES','positive'):
        status='WHOLE_JOINT' if beats('WHOLE-SPELL','positive') else 'WHOLE_ONLY'
    elif beats('WHOLE-HALVES','negative'):
        status='HALVES_JOINT' if beats('HALVES-SPELL','positive') else 'HALVES_ONLY'
    elif beats('WHOLE-HALVES','equivalent'):
        status='COUPLING_EQUIVALENCE'
    else:
        status='OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    lines=[['a','aaba','b'],['a','babb','b']]
    lex=Lexicon(lines)
    left,right,n=lex.cells[4,1,'ab']
    assert n==2 and left=={'aa':1,'ba':1} and right=={'ba':1,'bb':1}
    assert lex.support['cells']==1 and lex.support['novel_mass']==1.
    for word,direction in (('aaba',1),('aabb',-1)):
        p,q=lex.increments(word,1,-4.,True)
        assert direction*(p-q)>0
    letters=[''.join(row) for row in product('ab',repeat=6)]
    one=previous.Segments(lines,'ab',False)
    two=previous.Segments(lines,'ab',True)
    a=[complete_scores(w,one,lex,False,lambda:None) for w in letters]
    b=[complete_scores(w,two,lex,True,lambda:None) for w in letters]
    assert all(abs(fsum(2.**r[k] for r in a)-1.)<1e-12 for k in ('WHOLE','HALVES','SPELL'))
    assert max(abs(p[k]-q[k]) for p,q in zip(a,b,strict=True) for k in p)<1e-11


def fixture():
    alphabet=transitions.ALPHABET
    codes={glyph:'123456789abcdefghijklmnopq'[i] for i,glyph in enumerate(alphabet)}
    for row,split_folios,folds in context.adjacent_fixture():
        seed=sha256(encode([row['locus_id'],row['source']])).digest()
        words=[]
        for i in range(8):
            width=4+(seed[0]+i)%6
            middle=width//2
            family=(seed[1]+i)%3
            v=alphabet[10+(seed[2]+3*i)%6]
            words.append(v*(middle-1)+alphabet[family]+alphabet[family+3]+v*(width-middle-1))
        units=[['A'+codes[c] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split_folios,folds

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
        assert len(result['views'])==2 and all(all(x['passes'] for x in v['fit_support'].values()) for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact sign and bigram inventories','known cross-pair identities','complete binary normalization',
                'both full-size invented phases']))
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
