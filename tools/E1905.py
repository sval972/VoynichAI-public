"""Compare hidden-space models on two established prose fitting sources."""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from itertools import accumulate
from math import fsum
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
from src.corpus.causal_source_pairs import adjacent_source_pairs
from src.corpus.source_control_views import ALPHABETS, VIEWS
from tools import E1900 as partition

base,page,encode = partition.base,partition.page,partition.encode
CODE = 'tools/E1905.py'
OUT = 'results/E1905'
REG = 'data/metadata/E1905_registration.json'
PROTOCOL = 'experiments/E1905_PROSE_PARTITION_CONTROL_PROTOCOL.md'
SOURCE = {
    'results/E087/v1/LA/paragraph_spans.jsonl.gz':'a3e1faade917b2b7037bfdce5e8f17b49daa8b5aca14fe1c47b8160d9f04f203',
    'results/E087/v1/EN/paragraph_spans.jsonl.gz':'db537b0033dd2c04eabde24e96886e4ed6885740c2a561f04ceb0266785f727f',
}
POPULATION = {'LA':(1779,22),'EN':(807,196)}
LANGUAGES = ('LA','EN')
LAWS = partition.LAWS
MARGIN = .025
N_WORDS = 7


def priority(key):
    return sha256(encode(['E1905',key])).digest(),key


def windows(paragraph,language):
    pairs = adjacent_source_pairs(paragraph,language)
    run = []
    prior_index = None
    for pair in pairs:
        if pair['previous_span_index'] != prior_index:
            run = [(pair['previous_span_index'],pair['previous'])]
        run.append((pair['target_span_index'],pair['target']))
        prior_index = pair['target_span_index']
        if len(run)==N_WORDS:
            indices,words = map(tuple,zip(*run,strict=True))
            if sum(map(len,words))<=84:
                yield (paragraph['group'],paragraph['paragraph_id'],indices),words
            # The following pair shares its left endpoint with this window.
            # Keep the index so the shared word is not included again.
            run = []


def read_pool(path,digest,language,budget,owned):
    blob = (ROOT/path).read_bytes()
    assert len(blob)<=16*1024**2 and sha256(blob).hexdigest()==digest
    groups = defaultdict(list)
    paragraphs = set()
    size = 0
    alphabet = set(ALPHABETS[language])
    with gzip.GzipFile(fileobj=BytesIO(blob)) as stream:
        for line in iter(lambda:stream.readline(2*1024**2+1),b''):
            budget()
            size += len(line)
            assert size<=192*1024**2 and len(line)<=2*1024**2
            row = json.loads(line)
            assert row['usage']=='fit' and row['language']==language and row['view']==VIEWS[language]
            identity = row['group'],row['paragraph_id']
            assert identity not in paragraphs
            paragraphs.add(identity)
            group_windows = groups[row['group']]
            for key,words in windows(row,language):
                assert all(w and set(w)<=alphabet for w in words)
                group_windows.append((key,words))
    if not owned:
        assert (len(paragraphs),len(groups))==POPULATION[language]
    return groups,len(paragraphs)


def prepare(pool):
    eligible = [g for g,lines in pool.items() if len(lines)>=16]
    groups = sorted(eligible,key=priority)[:22]
    keep = {g:sorted(pool[g],key=lambda r:priority(r[0])) for g in groups}
    assert all(len({l for l,_ in lines})==len(lines) for lines in keep.values())
    return groups,keep


def fitting(fit_groups,keep):
    matched = []
    for i in range(16):
        for g in fit_groups:
            matched.append(keep[g][i])
            if len(matched)==256:
                return matched
    raise AssertionError('exact fit budget required')


def score(pool,paragraphs,language,audit,budget,checkpoint):
    groups,keep = prepare(pool)
    inventory = dict(paragraphs=paragraphs,total_original_groups=len(pool),
                     eligible_groups=sum(len(z)>=16 for z in pool.values()),query_groups=groups,
                     all_windows_by_group={g:len(z) for g,z in sorted(pool.items())})
    if len(groups)!=22:
        return dict(support=False,inventory=inventory)
    by_group,fit_log = {},{}
    for fold in range(5):
        fit_groups = [g for i,g in enumerate(groups) if i%5!=fold]
        held_groups = [g for i,g in enumerate(groups) if i%5==fold]
        assert set(fit_groups).isdisjoint(held_groups)
        samples = fitting(fit_groups,keep)
        edge = [dict(locus=l,i=i,word=w) for l,words in samples for i,w in enumerate(words[1:],1)]
        law = partition.LineLaw([dict(tokens=words) for _,words in samples],edge,audit)
        fold_digest = sha256()
        for g in held_groups:
            values = []
            for locus,words in keep[g][:12]:
                cuts = tuple(accumulate(map(len,words[:-1])))
                results = law.score(''.join(words),cuts,budget)
                fold_digest.update(encode([locus,cuts,[r['predicted'] for r in results]]))
                values.append(results)
            models = {model:dict(score=fsum(r[i]['score']/N_WORDS for r in values)/len(values),
                                 exact=sum(r[i]['exact'] for r in values)/len(values))
                      for i,model in enumerate(LAWS)}
            by_group[g] = dict(lines=len(values),models=models)
        fit_log[str(fold)] = dict(fit_windows=len(samples),fit_words=len(samples)*N_WORDS,
            fit_hash=sha256(encode([l for l,_ in samples])).hexdigest(),
            decision_hash=fold_digest.hexdigest(),held_groups=held_groups)
        law.log_symbol.cache_clear()
        del law
        gc.collect()
        checkpoint(dict(language=language,fold=fold,**fit_log[str(fold)]))
    models = {model:{k:fsum(r['models'][model][k] for r in by_group.values())/len(by_group)
                     for k in ('score','exact')} for model in LAWS}
    comparisons = {}
    for i,(a,b) in enumerate((('EDGE','SPELL'),('EDGE','WIDTH'),('SPELL','WIDTH'))):
        delta = {g:r['models'][a]['score']-r['models'][b]['score'] for g,r in by_group.items()}
        comparisons[a+'_minus_'+b] = partition.effects.effect(delta,1905000+100*LANGUAGES.index(language)+i,audit)[0]
    return dict(support=True,inventory=inventory,fits=fit_log,groups=by_group,models=models,
                contrasts=comparisons,query_windows=sum(r['lines'] for r in by_group.values()))


def decide(panels):
    if not all(p['support'] for p in panels.values()):
        return 'UNASSESSABLE'
    scores = [p['contrasts']['EDGE_minus_SPELL'] for p in panels.values()]
    if all(min(s['mean'],s['deletion'][0])>MARGIN and s['range'][0]>0 for s in scores):
        return 'EDGE_BOTH'
    if all(max(s['mean'],s['deletion'][1])<-MARGIN and s['range'][1]<0 for s in scores):
        return 'SPELL_BOTH'
    if all(max(map(abs,(s['mean'],*s['deletion'],*s['range'])))<MARGIN for s in scores):
        return 'EQUIVALENT_BOTH'
    return 'OPEN'


def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=240:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            panels = {}
            for language,(path,digest) in zip(LANGUAGES,sources.items(),strict=True):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,language=language,role='E087_FIT_SPANS_ONLY')))
                journal.flush()
                consumed.append(path)
                pool,paragraphs = read_pool(path,digest,language,budget,owned)
                panels[language] = score(pool,paragraphs,language,audit,budget,checkpoint)
                del pool
        budget()
        result = dict(outcome='PROSE_PARTITION_'+decide(panels),panels=panels)
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def fixture_paragraph(language,g,i,words,delimiter=lambda index:' '):
    spans = []
    start = 0
    for k,w in enumerate(words):
        if k:
            d = delimiter(k)
            spans.append(dict(kind='delimiter',span_index=len(spans),start=start,end=start+len(d),surface=d))
            start += len(d)
        spans.append(dict(kind='word',span_index=len(spans),start=start,end=start+len(w),surface=w,
            token_id=f'{g}:{i}:{k}',target=w,eligible=True,hyphen_adjacent=False))
        start += len(w)
    return dict(language=language,view=VIEWS[language],usage='fit',group=g,paragraph_id=f'{g}:{i}',
                paragraph_text_sha256='owned',spans=spans)


def qualify():
    partition.qualify()
    words = list('abcdefghijklmnopqrstu')
    row = fixture_paragraph('LA','g','p',words)
    assert [w for _,w in windows(row,'LA')]==[tuple(words[i:i+7]) for i in range(0,21,7)]
    row = fixture_paragraph('EN','g','p',words,lambda i:', ' if i==4 else ' ')
    assert [w for _,w in windows(row,'EN')]==[tuple(words[i:i+7]) for i in (4,11)]
    row['usage'] = 'evaluation'
    try:
        list(windows(row,'EN'))
    except ValueError:
        pass
    else:
        raise AssertionError('protected role accepted')
    assert decide({'LA':dict(support=False)})=='UNASSESSABLE'
    assert prepare({'g':[0]*15})==([], {})


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        rng = Random(1905700)
        sources = {}
        for language in LANGUAGES:
            path = out+f'/invented_{language}.jsonl.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                for g in range(24):
                    for i in range(24):
                        alphabet = ALPHABETS[language]
                        words = ['z'+''.join(rng.choices(alphabet[:-2],k=rng.randrange(2,9)))+'y'
                                 for _ in range(35)]
                        stream.write(encode(fixture_paragraph(language,f'g{g}',i,words)))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(p['query_windows']==264 and p['models']['EDGE']['score']>p['models']['WIDTH']['score']
                   for p in result['panels'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exhaustive partition oracle','nonoverlap and punctuation','FIT role refusal',
                'support refusal','full alphabet stress and both invented phases']))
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
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
