"""Forecast the next unspaced line with or without predecessor transitions."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
from types import SimpleNamespace
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1914 as context

base, page, encode = context.base, context.page, context.encode
markers = context.markers
ALPHABET = tuple(markers.aligned.edit.ALPHABET)
SOURCE = context.SOURCE
LINKS = context.LINKS
OUT = 'results/E1916'
REG = 'data/metadata/E1916_registration.json'
PROTOCOL = 'experiments/E1916_PRECEDING_TRANSITION_FORECAST_PROTOCOL.md'
CODE = 'tools/E1916.py'
MODELS = ('BASE', 'MATCHED', 'LOCAL')
CONTRASTS = (('MATCHED', 'BASE'), ('LOCAL', 'BASE'), ('LOCAL', 'MATCHED'))
STRENGTH = 20
MARGIN = .01


def counts(lines, audit):
    starts, triples = Counter(), Counter()
    if audit:
        starts.update(text[:2] for text in lines)
        triples.update(text[i-2:i+1] for text in lines for i in range(2, len(text)))
        context_totals = Counter()
        next_pair = Counter()
        middle = Counter()
        final = Counter()
        for (a, b, c), n in triples.items():
            context_totals[a+b] += n
            next_pair[b+c] += n
            middle[b] += n
            final[c] += n
    else:
        context_totals, next_pair, middle, final = (Counter() for _ in range(4))
        for text in lines:
            starts[text[:2]] += 1
            for a,b,c in zip(text, text[1:], text[2:]):
                triples[a+b+c] += 1
                context_totals[a+b] += 1
                next_pair[b+c] += 1
                middle[b] += 1
                final[c] += 1
    assert triples.total()==context_totals.total()==next_pair.total()==middle.total()==final.total()
    return SimpleNamespace(starts=starts, triples=triples, context=context_totals,
        next_pair=next_pair, middle=middle, final=final, n=triples.total())


def margins(donor, audit):
    divide = Fraction if audit else lambda numerator,denominator: numerator/denominator
    emissions = defaultdict(list)
    for bc,n in donor.next_pair.items():
        emissions[bc[0]].append((bc[1],n))
    matched = {}
    for ab,n in donor.context.items():
        b = ab[1]
        for c,k in emissions[b]:
            matched[ab+c] = divide(n*k,donor.middle[b])
    moved = fsum(abs(matched.get(k,0)-donor.triples.get(k,0))
                 for k in sorted(matched.keys() | donor.triples.keys()))
    return matched,moved/(2*donor.n) if donor.n else 0.


def base_probability(fit, abc, size, audit):
    ab,bc = abc[:2],abc[1:]
    b,c = abc[1],abc[-1]
    if audit:
        unigram = Fraction(2*fit.final[c]+1,2*fit.n+size)
    else:
        unigram = (fit.final[c]+.5)/(fit.n+.5*size)
    bigram = (fit.next_pair[bc]+STRENGTH*unigram)/(fit.middle[b]+STRENGTH)
    return (fit.triples[abc]+STRENGTH*bigram)/(fit.context[ab]+STRENGTH)


def probabilities(fit, donor, matched, abc, size, audit):
    baseline = base_probability(fit,abc,size,audit)
    weight = donor.context[abc[:2]]
    denom = STRENGTH+weight
    return baseline, (STRENGTH*baseline+matched.get(abc,0))/denom, (
        STRENGTH*baseline+donor.triples[abc])/denom


def score(fit,donor,matched,text,audit,alphabet=ALPHABET):
    size = len(alphabet)
    if audit:
        start = (Fraction(fit.starts[text[:2]])+Fraction(1,size**2))/(fit.starts.total()+1)
        events = Counter(text[j-2:j+1] for j in range(2,len(text)))
        rows = [tuple(n*log2(q) for q in probabilities(fit,donor,matched,abc,size,True))
                for abc,n in sorted(events.items())]
    else:
        start = (fit.starts[text[:2]]+1/size**2)/(fit.starts.total()+1)
        rows = [tuple(log2(q) for q in probabilities(fit,donor,matched,a+b+c,size,False))
                for a,b,c in zip(text,text[1:],text[2:])]
    return dict(zip(MODELS,((log2(start)+fsum(terms))/len(text)
                           for terms in zip(*rows,strict=True)),strict=True))


def projection(src):
    return {l:''.join(r['tokens']) for l,r in src.items()}


def contrasts(group_rows, seed, audit):
    results = {}
    for i,(first,second) in enumerate(CONTRASTS):
        d = {g:fsum(r['scores'][first]-r['scores'][second] for r in rows)/len(rows)
             for g,rows in group_rows.items()}
        effect = context.partition.effects.effect(d,seed+i,audit)[0]
        bounds = (effect['mean'],*effect['deletion'],*effect['range'])
        results[f'{first}-{second}'] = effect | dict(
            positive=min(effect['mean'],effect['deletion'][0])>MARGIN and effect['range'][0]>0.,
            negative=max(effect['mean'],effect['deletion'][1])<-MARGIN and effect['range'][1]<0.,
            equivalent=max(map(abs,bounds))<MARGIN)
    return results


def evaluate(raw, links, split, folds, audit, budget, checkpoint, owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views, preparations = {},{}
    for view,src in entries.items():
        texts = projection(src)
        assert all(len(s)>=3 and set(s)<=set(ALPHABET) for s in texts.values())
        pairs = context.link_rows(src,links[view],owned,view)
        donors = {}
        for a,b in pairs:
            budget()
            donor = counts([texts[a]],audit)
            matched,moved = margins(donor,audit)
            donors[a] = (donor,matched,moved)
        movable = [(a,b) for a,b in pairs if donors[a][2]>1e-12]
        groups = {src[b]['group'] for _,b in movable}
        support = dict(lines=len(src),eligible_links=len(pairs),changed_links=len(movable),changed_groups=len(groups),
            mean_moved_fraction=fsum(z[2] for z in donors.values())/len(pairs),
            link_hash=sha256(encode(pairs)).hexdigest(),passes=len(movable)>=150 and len(groups)>=25)
        views[view] = dict(support=support)
        preparations[view] = (texts,pairs,donors)
        checkpoint(dict(view=view,stage='PREDECESSOR_SUPPORT',**support))
    prefix = 'PRECEDING_TRANSITION_FORECAST_'
    if not all(v['support']['passes'] for v in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,pairs,donors = preparations[view]
        groups,fits = defaultdict(list),{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fit_lines = [l for l,r in src.items() if r['fold']!=fold]
            fit = counts([texts[l] for l in fit_lines],audit)
            excluded = {src[l]['group'] for l in fit_lines}
            query = [(a,b) for a,b in pairs if src[b]['fold']==fold]
            for a,b in query:
                budget()
                group = src[b]['group']
                assert group==src[a]['group'] and group not in excluded
                donor,matched,moved = donors[a]
                scores = score(fit,donor,matched,texts[b],audit)
                groups[group].append(dict(pair=[a,b],fold=fold,n=len(texts[b]),moved=moved,scores=scores))
            info = dict(links=len(query),training_groups=len(excluded),training_events=fit.n,
                query_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_SEQUENCE_SCORES',fold=fold,**info))
        views[view].update(ledger=groups,fits=fits,comparison=contrasts(groups,1916000+100*i,audit))
    passes = lambda c,k:all(v['comparison'][c][k] for v in views.values())
    if passes('LOCAL-BASE','positive') and passes('LOCAL-MATCHED','positive'):
        status = 'LOCAL_WINS'
    elif passes('MATCHED-BASE','positive') and passes('LOCAL-MATCHED','negative'):
        status = 'MATCHED_WINS'
    elif passes('MATCHED-BASE','negative') and passes('LOCAL-BASE','negative'):
        status = 'STATIC_WINS'
    elif passes('MATCHED-BASE','positive') and passes('LOCAL-MATCHED','equivalent'):
        status = 'LOWER_ORDER_GAIN'
    else:
        status = 'OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    stock = ['ababab','abbbaa','aababb']
    fit = counts(stock,True)
    donor = counts(['ababbb'],True)
    matched,moved = margins(donor,True)
    assert moved>0.
    for ab,n in donor.context.items():
        assert sum(matched.get(ab+c,0) for c in 'ab')==n
    for bc,n in donor.next_pair.items():
        assert sum(matched.get(a+bc,0) for a in 'ab')==n
    for ab in ('aa','ab','ba','bb'):
        rows = [probabilities(fit,donor,matched,ab+c,2,True) for c in 'ab']
        assert all(sum(law)==1 for law in zip(*rows))
    empty = counts(['ab'],True)
    p = probabilities(fit,empty,{},'abb',2,True)
    assert p[0]==p[1]==p[2]
    for target in ('aabababab','ababbbbb','babaabab'):
        exact = score(fit,donor,matched,target,True,'ab')
        direct = score(counts(stock,False),counts(['ababbb'],False),matched,target,False,'ab')
        assert max(abs(exact[k]-direct[k]) for k in MODELS)<1e-12


def run_once(sources,split,folds,out,audit,freeze,owned=False):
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
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else context.metadata(path,digest))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            result = evaluate(inputs[0],dict(zip(LINKS,inputs[1:],strict=True)),split,folds,
                              audit,budget,checkpoint,owned)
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
            for row,split,folds in context.adjacent_fixture():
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
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['predecessor ab and bc margins','exact row normalization','empty donor equality',
                'direct vs multiplicity complete score','two full-size invented phases']))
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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
