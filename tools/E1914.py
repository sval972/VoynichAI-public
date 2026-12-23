"""Test full-word information from a preceding unspaced manuscript line."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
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
from tools import E1911 as held

free,partition,markers = held.free,held.partition,held.markers
base,page,encode = held.base,held.page,held.encode
LINKS = {
    'ZL_EVA':('results/E1108/v1/ZL_EVA/boundary_eligibility.json.gz',
              '3af43aa9af5f12f5ca2611231292930cd92af6f89715e604277bf11d8dcaca30'),
    'IT_EVA':('results/E1108/v1/IT_EVA/boundary_eligibility.json.gz',
              '5029b62c5fefc9bbe003c1f3f3be78e14fd224b632c1d5e48d3c5ae7f1bc582f'),
}
SOURCE = held.SOURCE | dict(LINKS.values())
OUT = 'results/E1914'
REG = 'data/metadata/E1914_registration.json'
PROTOCOL = 'experiments/E1914_UNSPACED_LEXICAL_CONTEXT_PROTOCOL.md'
CODE = 'tools/E1914.py'
WEIGHTS = 'data/metadata/E1912_closure.json'
MODELS = ('BASE','HISTORY','SHAPE')
PRIOR = 20.
MIN_TRANSFER = .20


def link_rows(src,roster,owned,view):
    assert len(roster)==len(src) and {r['locus'] for r in roster}==src.keys()
    found = []
    for r in roster:
        l = r['locus']
        a = src[l]
        assert (r['page'],r['group'])==(a['page'],a['group'])
        if not r['eligible']:
            continue
        next_locus = r['next_locus']
        b = src[next_locus]
        p1,n1 = l.rsplit('.',1)
        p2,n2 = next_locus.rsplit('.',1)
        assert (p1,int(n1)+1)==(p2,int(n2)) and p1==a['page']
        assert (a['page'],a['group'],a['fold'])==(b['page'],b['group'],b['fold'])
        found.append((l,next_locus))
    assert len({b for _,b in found})==len(found)
    if not owned:
        assert len(found)=={'ZL_EVA':226,'IT_EVA':1213}[view]
    return found


def shape(word):
    return len(word),word[0],word[-1]


def by_shape(counts):
    grouped = defaultdict(Counter)
    for word,n in counts.items():
        if n:
            grouped[shape(word)][word] = n
    return grouped


def relocate(cache,stock):
    groups = by_shape(cache)
    decoy = {}
    altered,total = [],[]
    for k,z in groups.items():
        mass = fsum(z.values())
        targets = stock.get(k)
        if targets:
            size = targets.total()
            replacement = {w:mass*x/size for w,x in targets.items()}
        else:
            replacement = dict(z)
        assert abs(fsum(replacement.values())-mass)<1e-10
        altered.append(.5*fsum(abs(z.get(w,0.)-replacement.get(w,0.)) for w in z.keys()|replacement.keys()))
        total.append(mass)
        decoy.update(replacement)
    return decoy,fsum(altered)/fsum(total)


def blend(a,b,w):
    return {k:w*a.get(k,0.)+(1.-w)*b.get(k,0.) for k in sorted(a.keys()|b.keys())}


def prior_line(raw,law,weight,audit,budget):
    nodes,graphs,source,sink = law.weight_graphs(raw,budget)
    _,before,spell = graphs
    # The inherited marginal routine also scores a path. A fixed dummy
    # partition supplies that unused argument without the recorded cuts.
    arbitrary_cuts = (1,2)
    a,_ = free.expected_words(raw,nodes,before,source,sink,arbitrary_cuts,audit)
    b,_ = free.expected_words(raw,nodes,spell,source,sink,arbitrary_cuts,audit)
    return blend(a,b,weight)


def cache_graph(text,width,spell,cache):
    mass = defaultdict(float)
    for word,n in cache.items():
        mass[len(word)] += n
    denominator = {n:log2(PRIOR+c) for n,c in mass.items()}
    prior = log2(PRIOR)
    edited = {}
    for source,edges in spell.items():
        out = []
        for (b,s),(dest,scale) in zip(edges,width[source],strict=True):
            assert b==dest
            word = text[source[0]:b[0]]
            count = cache.get(word,0.)
            if len(word) not in denominator:
                out.append((b,s))
                continue
            backoff = prior+s-scale
            score = partition.logsum([log2(count),backoff]) if count else backoff
            out.append((b,scale+score-denominator[len(word)]))
        edited[source] = out
    return edited


def score_case(previous_raw,words,law,weight,stock,audit,budget):
    antecedent = prior_line(previous_raw,law,weight,audit,budget)
    actual_cache = Counter()
    for w,m in antecedent.items():
        actual_cache[law.model.convert(w)] += m
    shape_cache,transfer = relocate(actual_cache,stock)
    raw = ''.join(words)
    cuts = tuple(accumulate(map(len,words[:-1])))
    nodes,graphs,source,sink = law.weight_graphs(raw,budget)
    width,before,spell = graphs
    text = law.model.convert(raw)
    a,score_a = free.expected_words(raw,nodes,before,source,sink,cuts,audit)
    alternatives = (spell,cache_graph(text,width,spell,actual_cache),cache_graph(text,width,spell,shape_cache))
    values = {}
    for name,graph in zip(MODELS,alternatives,strict=True):
        b,score_b = free.expected_words(raw,nodes,graph,source,sink,cuts,audit)
        score = held.mixed_log(len(words)*score_b,len(words)*score_a,weight)/len(words)
        values[name] = (score,blend(a,b,weight))
    return antecedent,values,transfer


def moments(antecedent,current,stock):
    repeats = fsum(a*antecedent.get(w,0.) for w,a in current.items())
    n = fsum(current.values())
    total = n*fsum(antecedent.values())
    novel = fsum(a for w,a in current.items() if w not in stock)
    return repeats,total,novel,n


def summarize(ledger,seed,audit):
    clean = {}
    for group,rows in ledger.items():
        models = {}
        for key in ('OBSERVED',*MODELS):
            n = len(rows)
            r,t,v,w = (fsum(z['terms'][key][i] for z in rows) for i in range(4))
            models[key] = dict(recurrence=r/t,novelty=v/w,word_count=w/n,
                score=fsum(z['scores'][key] for z in rows)/n if key!='OBSERVED' else None)
        clean[group] = dict(lines=len(rows),transfer=fsum(r['transfer'] for r in rows)/len(rows),models=models)
    pair_count = sum(z['lines'] for z in clean.values())
    transfer = fsum(z['transfer'] for z in clean.values())/len(clean) if clean else 0.
    support = len(clean)>=25 and pair_count>=150 and transfer>=MIN_TRANSFER
    contrast = {}
    if len(clean)>=2:
        for i,other in enumerate(('BASE','SHAPE')):
            d = {g:r['models']['HISTORY']['score']-r['models'][other]['score'] for g,r in clean.items()}
            e = partition.effects.effect(d,seed+i,audit)[0]
            contrast[other] = e | dict(passes=support and min(e['mean'],e['deletion'][0])>.025 and e['range'][0]>0.)
    comparisons = {}
    for j,law in enumerate(MODELS):
        if len(clean)<2:
            break
        comparisons[law] = {}
        for i,(metric,margin) in enumerate(free.MARGINS.items()):
            d = {g:r['models'][law][metric]-r['models']['OBSERVED'][metric] for g,r in clean.items()}
            e = partition.effects.effect(d,seed+10+5*j+i,audit)[0]
            values = (e['mean'],*e['deletion'],*e['range'])
            comparisons[law][metric] = e | dict(within=support and max(map(abs,values))<margin,
                predicted=fsum(q['models'][law][metric] for q in clean.values())/len(clean),
                observed=fsum(q['models']['OBSERVED'][metric] for q in clean.values())/len(clean))
    return dict(ledger=clean,groups=len(clean),links=pair_count,transfer=transfer,
                contrast=contrast,calibration=comparisons,support=support)


def evaluate(raw,links,split,folds,audit,budget,checkpoint,owned,weights):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(view,src) in enumerate(entries.items()):
        pairs = link_rows(src,links[view],owned,view)
        rows = markers.spelling.project(src,audit,budget)
        grouped,training = defaultdict(list),{}
        for fold in sorted({r['fold'] for r in src.values()}):
            fit,law = held.fold_member(src,rows,fold,audit)
            known = Counter(w for r in fit.values() for w in r['tokens'])
            mass = Counter()
            for w,n in known.items():
                mass[law.model.convert(w)] += n
            stock = by_shape(mass)
            fitted = {r['group'] for r in fit.values()}
            query = [(a,b) for a,b in pairs if src[b]['fold']==fold]
            identities = sha256()
            for a,b in query:
                past,current = src[a],src[b]
                assert past['group']==current['group'] and current['group'] not in fitted
                antecedent,results,transfer = score_case(''.join(past['tokens']),current['tokens'],law,
                    weights[str(fold)],stock,audit,budget)
                scores = {k:s for k,(s,_) in results.items()}
                terms = {k:moments(antecedent,c,known) for k,(_,c) in results.items()}
                terms['OBSERVED'] = moments(Counter(past['tokens']),Counter(current['tokens']),known)
                grouped[current['group']].append(dict(terms=terms,scores=scores,transfer=transfer))
                identities.update(encode([a,b]))
            info = dict(view=view,fold=fold,links=len(query),fit_groups=len(fitted),identity_sha=identities.hexdigest())
            training[str(fold)] = info
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            checkpoint(info)
        views[view] = summarize(grouped,1914000+100*i,audit) | dict(
            fits=training,eligible_links=len(pairs),link_hash=sha256(encode(pairs)).hexdigest())
    eligible = all(v['support'] for v in views.values())
    beats = {ref:eligible and all(v['contrast'][ref]['passes'] for v in views.values()) for ref in ('BASE','SHAPE')}
    joint = eligible and all(all(e['within'] for e in v['calibration']['HISTORY'].values()) for v in views.values())
    if all(beats.values()):
        status = 'JOINT' if joint else 'SCORE_ONLY'
    elif not eligible:
        status = 'UNASSESSABLE'
    else:
        status = 'IDENTITY_ONLY' if beats['SHAPE'] else 'OPEN'
    return dict(outcome='UNSPACED_LEXICAL_CONTEXT_'+status,views=views,source_policy_counts=policy)


def qualify():
    held.qualify()
    w1,w2,w3 = (1,3,2),(1,4,2),(1,5,2)
    cache = {w1:1.5,w2:.5}
    decoy,fraction = relocate(cache,by_shape({w1:1,w3:1}))
    assert decoy=={w1:1.,w3:1.} and fraction==.5
    fallback,fraction = relocate(cache,{})
    assert fallback==cache and fraction==0.
    a,b = (0,0),(1,3)
    assert cache_graph((1,),{a:[(b,-2.)]},{a:[(b,-5.)]}, {})=={a:[(b,-5.)]}
    assert blend({'aa':2.},{'aa':1.,'b':3.},.5)=={'aa':1.5,'b':1.5}
    r,t,v,n = moments({'a':2.,'b':1.},{'b':3.,'c':1.},{'a','b'})
    assert (r,t,v,n)==(3.,12.,1.,4.)


def metadata(path,digest):
    blob = (ROOT/path).read_bytes()
    assert len(blob)<128*1024 and sha256(blob).hexdigest()==digest
    raw = gzip.decompress(blob)
    assert len(raw)<=2*1024**2
    return json.loads(raw)


def adjacent_fixture():
    aliases,sequence = {},Counter()
    alphabet = markers.aligned.edit.ALPHABET
    codes = {glyph:'123456789abcdefghijklmnopq'[i] for i,glyph in enumerate(alphabet)}
    for row,split,folds in markers.fixture():
        old = row['locus_id']
        group = row['folio_group']
        page_id = old.rsplit('.',1)[0]
        source = row['source']
        identity = source,old
        if identity not in aliases:
            sequence[source,page_id] += 1
            aliases[identity] = page_id+'.'+str(sequence[source,page_id])
        phase = int.from_bytes(sha256(encode(group)).digest()[:2],'big')
        local = [alphabet[4+(phase+i)%12] for i in range(4)]
        words = [alphabet[0]+local[i%4]+local[(i+1)%4]+alphabet[1] for i in range(8)]
        units = [['A'+codes[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(locus_id=aliases[identity],tokens=words,units=units,spans=spans),split,folds


def run_once(sources,split,folds,out,audit,freeze,weights,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            names = ('E008_TRAIN_DERIVED',*LINKS)
            inputs = []
            for i,(name,(path,digest)) in enumerate(zip(names,sources.items(),strict=True)):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,role=name)))
                journal.flush()
                consumed.append(path)
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else metadata(path,digest))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            result = evaluate(inputs[0],dict(zip(LINKS,inputs[1:],strict=True)),split,folds,
                              audit,budget,checkpoint,owned,weights)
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
        native = out+'/invented.jsonl.gz'
        geometry = {view:{} for view in LINKS}
        with gzip.open(ROOT/native,'xb') as stream:
            for row,split,folds in adjacent_fixture():
                stream.write(encode(row))
                if row['view'].endswith('|strict-v1'):
                    geometry[row['source']+'_EVA'][row['locus_id']] = row['folio_group']
        sources = {native:base.sha(native)}
        for view,lines in geometry.items():
            synthetic = []
            for loc,g in lines.items():
                p,n = loc.rsplit('.',1)
                next_id = p+'.'+str(int(n)+1)
                synthetic.append(dict(locus=loc,group=g,page=p,next_locus=next_id,eligible=next_id in lines))
            path = out+'/invented_'+view+'.json.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                stream.write(encode(synthetic))
            sources[path] = base.sha(path)
        weights = {str(i):.5 for i in range(5)}
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,weights,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['verified link constraints','matched endpoint mass and shared fallback','original spelling with empty cache',
                'posterior mixture and pair moments','both full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and reg['source_order']==list(SOURCE)
    assert not (SOURCE.keys()&reg['bindings'].keys())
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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze,weights)))


if __name__=='__main__':
    main()
