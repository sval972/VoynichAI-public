"""Compare immediate and older same-page donor information at equal row mass."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
from types import SimpleNamespace
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1916 as previous

base, page, encode = previous.base, previous.page, previous.encode
context, markers = previous.context, previous.markers
SOURCE, LINKS = previous.SOURCE, previous.LINKS
OUT = 'results/E1917'
REG = 'data/metadata/E1917_registration.json'
PROTOCOL = 'experiments/E1917_ADJACENT_DONOR_TIMING_PROTOCOL.md'
CODE = 'tools/E1917.py'
PREVIOUS = 'data/metadata/E1916_closure.json'
CONTRASTS = (('EARLY','BASE'),('RECENT','BASE'),('RECENT','EARLY'))


def triplets(src, roster, owned, view, audit):
    links = context.link_rows(src,roster,owned,view)
    if audit:
        successor = dict(links)
        chains = [(a,b,successor[b]) for a,b in links if b in successor]
    else:
        predecessor = {b:a for a,b in links}
        chains = [(predecessor[b],b,c) for b,c in links if b in predecessor]
    for a,b,c in chains:
        for key in ('page','group','fold'):
            assert src[a][key]==src[b][key]==src[c][key]
    assert len({c for _,_,c in chains})==len(chains)
    return sorted(chains)


def matched_updates(early, recent, audit):
    divide = Fraction if audit else lambda n,d: n/d
    common = {ab:min(early.context[ab],recent.context[ab])
              for ab in sorted(early.context.keys() & recent.context.keys())}
    projected = []
    for donor in (early,recent):
        by_middle = defaultdict(list)
        for bc,n in donor.next_pair.items():
            by_middle[bc[0]].append((bc[1],n))
        evidence = {}
        for ab,n in common.items():
            b = ab[1]
            row = {ab+c:divide(n*k,donor.middle[b]) for c,k in by_middle[b]}
            assert abs(fsum(row.values())-n)<1e-10
            evidence.update(row)
        projected.append(evidence)
    a,b = projected
    moved = .5*fsum(abs(a.get(abc,0)-b.get(abc,0)) for abc in sorted(a.keys() | b.keys()))
    return SimpleNamespace(context=defaultdict(int,common),triples=defaultdict(int,a)),b,moved


def scores(fit, early, recent, text, audit, alphabet=previous.ALPHABET):
    # E1916's scorer takes two alternative emission arrays with one common row mass.
    result = previous.score(fit,early,recent,text,audit,alphabet)
    return dict(BASE=result['BASE'],EARLY=result['LOCAL'],RECENT=result['MATCHED'])


def compare(ledger, seed, audit):
    results = {}
    for i,(a,b) in enumerate(CONTRASTS):
        d = {g:fsum(r['scores'][a]-r['scores'][b] for r in rows)/len(rows)
             for g,rows in ledger.items()}
        result = context.partition.effects.effect(d,seed+i,audit)[0]
        m = previous.MARGIN
        results[a+'-'+b] = result | dict(
            positive=min(result['mean'],result['deletion'][0])>m and result['range'][0]>0.,
            negative=max(result['mean'],result['deletion'][1])<-m and result['range'][1]<0.,
            equivalent=max(map(abs,(result['mean'],*result['deletion'],*result['range'])))<m)
    return results


def evaluate(raw, links, split, folds, audit, budget, checkpoint, owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    known = None if owned else base.load(PREVIOUS)['next_geometry_only']
    views,prepared = {},{}
    for view,src in entries.items():
        texts = previous.projection(src)
        alphabet = set(previous.ALPHABET)
        assert all(len(s)>=3 and set(s)<=alphabet for s in texts.values())
        chains = triplets(src,links[view],owned,view,audit)
        geometry = dict(triplets=len(chains),groups=len({src[c]['group'] for _,_,c in chains}))
        if known is not None:
            assert geometry==known[view]
        updates = {}
        for a,b,c in chains:
            budget()
            updates[c] = matched_updates(previous.counts([texts[a]],audit),previous.counts([texts[b]],audit),audit)
        movable = {c for c,z in updates.items() if z[2]>1e-12}
        groups = {src[c]['group'] for c in movable}
        support = geometry | dict(changed_triplets=len(movable),changed_groups=len(groups),
            chain_sha=sha256(encode(chains)).hexdigest(),passes=len(movable)>=55 and len(groups)>=20)
        views[view] = dict(support=support)
        prepared[view] = (texts,chains,updates)
        checkpoint(dict(view=view,stage='MATCHED_DONOR_SUPPORT',**support))
    prefix = 'ADJACENT_DONOR_TIMING_'
    if not all(r['support']['passes'] for r in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,chains,updates = prepared[view]
        ledger,fits = defaultdict(list),{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fit_lines = [k for k,r in src.items() if r['fold']!=fold]
            fit = previous.counts([texts[k] for k in fit_lines],audit)
            fit_groups = {src[k]['group'] for k in fit_lines}
            query = [(a,b,c) for a,b,c in chains if src[c]['fold']==fold]
            for a,b,c in query:
                budget()
                g = src[c]['group']
                assert g not in fit_groups
                early,recent,moved = updates[c]
                ledger[g].append(dict(triplet=[a,b,c],fold=fold,n=len(texts[c]),moved=moved,
                    shared_mass=sum(early.context.values()),scores=scores(fit,early,recent,texts[c],audit)))
            info = dict(triplets=len(query),groups=len(fit_groups),training_events=fit.n,
                        query_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_TRIPLET_SCORES',fold=fold,**info))
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1917000+100*i,audit))
    passes = lambda c,k:all(v['comparison'][c][k] for v in views.values())
    earlier = passes('EARLY-BASE','positive')
    newer = passes('RECENT-BASE','positive')
    if newer and passes('RECENT-EARLY','positive'):
        status = 'RECENT_WINS'
    elif earlier and passes('RECENT-EARLY','negative'):
        status = 'EARLY_WINS'
    elif earlier and newer and passes('RECENT-EARLY','equivalent'):
        status = 'USEFUL_DONORS_EQUIVALENT'
    elif passes('EARLY-BASE','equivalent') and passes('RECENT-BASE','equivalent'):
        status = 'EQUIVALENT_TO_BASE'
    else:
        status = 'OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    early = previous.counts(['abababababab'],True)
    recent = previous.counts(['ababbbababbb'],True)
    fit = previous.counts(['ababab','bbabbba','abbbb'],True)
    a,b,moved = matched_updates(early,recent,True)
    assert moved>0.
    assert all(sum(z.get(ab+c,0) for c in 'ab')==n
               for ab,n in a.context.items() for z in (a.triples,b))
    x = scores(fit,a,b,'abbbabbb',True,'ab')
    aa,bb,other = matched_updates(recent,early,True)
    y = scores(fit,aa,bb,'abbbabbb',True,'ab')
    assert moved==other and a.context==aa.context
    assert x['EARLY']==y['RECENT'] and x['RECENT']==y['EARLY'] and x['EARLY']!=x['RECENT']
    same,copy,none = matched_updates(early,early,True)
    assert same.triples==copy and not none


def triplet_fixture():
    alphabet = previous.ALPHABET
    codes = {glyph:'123456789abcdefghijklmnopq'[i] for i,glyph in enumerate(alphabet)}
    for row,split,folds in context.adjacent_fixture():
        role = (int(row['locus_id'].rsplit('.',1)[1])//2)%3
        glyph = alphabet[2+role]
        words = [w[:2]+glyph+w[3:] if i%2==0 else w for i,w in enumerate(row['tokens'])]
        units = [['A'+codes[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds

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
            for row,split,folds in triplet_fixture():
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
        checks=['both common ab margins','donor swap','distinct and equal donors',
                'direct versus rational multiplicity scores','two full-size invented phases']))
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
