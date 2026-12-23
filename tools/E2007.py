"""Decompose context-rank coherence into within-line and additional page gains."""
from collections import defaultdict
from hashlib import sha256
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
from tools import E2006 as coupled

previous = coupled.previous
base,page,encode = coupled.base,coupled.page,coupled.encode
context,markers = coupled.context,coupled.markers
SOURCE = coupled.SOURCE
OUT = 'results/E2007'
REG = 'data/metadata/E2007_registration.json'
PROTOCOL = 'experiments/E2007_WITHIN_LINE_Y_COHERENCE_PROTOCOL.md'
CODE = 'tools/E2007.py'
HARD_SECONDS = 600
TARGET = coupled.TARGET
VIEWS = coupled.VIEWS
MARGIN = coupled.MARGIN


def decompose(fit,locations,texts,alphabet,target,audit,cache,budget):
    lines=[texts[l] for l in locations]
    page_score=coupled.page_scores(fit,lines,alphabet,target,audit,cache)
    results=[]
    for loc,s in zip(locations,lines,strict=True):
        ctr=previous.counts([s],audit)
        states=[(ctx,previous.base_probability(fit,ctx+target,len(alphabet),True),n,ctr.triples[ctx+target])
                for ctx,n in sorted(ctr.context.items())]
        gain,intervals,sha=coupled.coherent(states,audit,cache)
        if len(states)<=1:
            assert abs(gain)<1e-10
        results.append(dict(locus=loc,n=len(s),contexts=len(states),target_hits=sum(x[3] for x in states),
                            intervals=intervals,gain=gain,row_summary_sha=sha))
        budget()
    within=fsum(r['gain'] for r in results)
    score=page_score['scores']
    score['LINE_COHERENT']=score['LINE']+within
    delta=page_score['gain']-within
    equation=(score['COHERENT']-score['LINE_COHERENT'])-(score['INDEPENDENT']-score['LINE'])
    assert abs(delta-equation)<1e-9
    if len(results)==1:
        assert abs(delta)<1e-10
        assert results[0]['row_summary_sha']==page_score['row_summary_sha']
        assert abs(score['LINE']-score['INDEPENDENT'])<1e-10
    return page_score|dict(within_gain=within,interaction=delta,line_ledgers=results)


def contrast(groups,label,seed,audit):
    values={g:fsum(r[label] for r in rows)/sum(r['n'] for r in rows) for g,rows in groups.items()}
    e=context.partition.effects.effect(values,seed,audit)[0]
    return e|dict(positive=min(e['mean'],e['deletion'][0])>MARGIN and e['range'][0]>0,
                  negative=max(e['mean'],e['deletion'][1])<-MARGIN and e['range'][1]<0,
                  equivalent=max(map(abs,(e['mean'],*e['deletion'],*e['range'])))<MARGIN)


def qualify():
    alphabet='aby'
    common=['aay']*18+['bby']*18
    conflict=['aay']*18+['bba']*18
    other=['aybbaaayaaabybyaba']
    fixture_rows=[]
    for audit in (False,True):
        fit=previous.counts(['aabbaayy','bbybaabya'],audit)
        cases=[]
        for lines in (common,conflict,other):
            book={str(i):s for i,s in enumerate(lines)}
            x=decompose(fit,list(book),book,alphabet,'y',audit,{},lambda:None)
            assert all(abs(r['gain'])<1e-10 for r in x['line_ledgers'] if r['contexts']<=1)
            cases.append(x['interaction'])
        assert cases[0]>.2 and cases[1]<-.2 and abs(cases[2])<1e-10
        fixture_rows.append(cases)
    assert max(abs(i-j) for i,j in zip(*fixture_rows,strict=True))<1e-10
    rng=Random(2007001)
    a=previous.ALPHABET[:15]
    if 'y' not in a:
        a=(*a,'y')
    native_size={str(j):''.join(rng.choices(a,k=55)) for j in range(30)}
    values=[]
    elapsed=[]
    for audit in (False,True):
        fit=previous.counts(list(native_size.values())[1::2],audit)
        start=time.monotonic()
        result=decompose(fit,list(native_size),native_size,a,'y',audit,{},lambda:None)
        elapsed.append(time.monotonic()-start)
        assert result['contexts']>180 and result['lines']==30
        values.append(result['interaction'])
    assert abs(values[0]-values[1])<1e-9
    return dict(lines=30,signs=30*55,seconds=elapsed)


def fixture():
    yield from coupled.fixture()


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        src=entries[view]
        texts=previous.projection(src)
        assert all(len(s)>=3 and set(s)<=set(previous.ALPHABET) for s in texts.values())
        books=defaultdict(lambda:defaultdict(list))
        for loc,r in sorted(src.items()):
            books[r['group']][r['page']].append(loc)
        if not owned:
            expected={'ZL_EVA':(682,87,43),'IT_EVA':(1575,96,45)}
            assert (len(src),sum(len(b) for b in books.values()),len(books))==expected[view]
        by_fold={g:folds[g] for g in books}
        groups,fits={},{}
        for fold in sorted(set(by_fold.values())):
            train=[l for l,r in src.items() if r['fold']!=fold]
            excluded={src[l]['group'] for l in train}
            fit=previous.counts([texts[l] for l in train],audit)
            cache={}
            for g in sorted(g for g,f in by_fold.items() if f==fold):
                assert g not in excluded
                rows=[]
                for p,ls in sorted(books[g].items()):
                    assert all((src[l]['fold'],src[l]['group'])==(fold,g) for l in ls)
                    row=decompose(fit,ls,texts,previous.ALPHABET,TARGET,audit,cache,budget)
                    rows.append(row|dict(page=p,fold=fold,locus_sha=sha256(encode(ls)).hexdigest()))
                    budget()
                groups[g]=rows
                checkpoint(dict(view=view,stage='HELD_PAGES',group=g,fold=fold,pages=len(rows)))
            info=dict(training_groups=len(excluded),training_events=fit.n)
            fits[str(fold)]=info
            checkpoint(dict(view=view,stage='FOLD_DONE',fold=fold,**info))
        usable=[sum(r['repeated_mixed_contexts']>=2 for r in rs) for rs in groups.values()]
        support=dict(pages=sum(len(rs) for rs in groups.values()),groups=len(groups),lines=len(src),
                     informative_pages=sum(usable),informative_groups=sum(n>0 for n in usable))
        support['passes']=support['informative_pages']>=40 and support['informative_groups']>=20
        views[view]=dict(ledger=groups,support=support,fits=fits)
    status='UNASSESSABLE'
    if all(d['support']['passes'] for d in views.values()):
        for j,view in enumerate(VIEWS):
            d=views[view]
            seed=2006000+100*j
            d['primary']=contrast(d['ledger'],'interaction',seed,audit)
            d['diagnostics']={key:contrast(d['ledger'],key,seed+k,audit)
                              for k,key in enumerate(('gain','within_gain'),1)}
        if not owned:
            original={'ZL_EVA':.0030471217266025146,'IT_EVA':.0038828091568336043}
            assert all(abs(views[v]['diagnostics']['gain']['mean']-old)<1e-10 for v,old in original.items())
        status='OPEN'
        for flag,label in (('positive','ACROSS_LINE_ADDITION'),('negative','WITHIN_LINE_DOMINATES'),
                           ('equivalent','PRACTICAL_EQUIVALENCE')):
            if all(d['primary'][flag] for d in views.values()):
                status=label
    return dict(outcome=status,views=views,source_policy_counts=policy,protected_access=False)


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
        stress=qualify()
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
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,stress=stress,
        checks=['same single-line marginals', 'one-line and one-context identities',
                'positive and negative across-line fixtures', 'full score and gain arithmetic',
                'dense invented page stress and two complete phases']))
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
