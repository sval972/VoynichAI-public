"""Compare the direction of repeated word pairs between lines on one page."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import crossline_pair_orientation as model, ordinal_repeat_agreement as shuffle
from tools import E1571 as prior
from tools.E1580 import finalize
from tools.crossline_pair_orientation_checks import qualify

base,archive,encode = prior.base,prior.archive,prior.encode
OUT = 'results/E1587'
REG = 'data/metadata/E1587_registration.json'
PROTOCOL = 'experiments/E1587_PHRASE_ORIENTATION_PROTOCOL.md'
SOURCES = prior.SOURCES
VIEWS = ('ZL_EVA','IT_EVA')
EXPECTED = dict(zip(VIEWS,((682,5000,43),(1575,12676,45)),strict=True))
ROW_ID = ('source_index','locus','page','group','fold','tail_digest')
DRAWS = 199
SEED = 1587000


def load_container(path,digest):
    saved = json.loads(archive.read_once(path,digest,cap=16*1024**2))
    assert saved['outcome']=='JOINT_LENGTH_BODY_ORDER_EXCESS' and saved['STA_ONLY_secondary_never_primary'] is True
    assert saved['observed_currents_and_all_word_bags_identical'] is True
    return saved


def prepare(view,cert,v,split,folds,budget,owned):
    assert cert['all_word_ids_and_qy_flags_unchanged'] and cert['actual_MSword1_unused_for_scored_features']
    features = view['features']
    digests = [r['word_digest'] for r in features]
    assert len(set(digests))==len(digests) and all(len(h)==64 for h in digests)
    shape = [(*prior.pair(f['length']),f['flags']) for f in features]
    assert all(type(flags) is int and 0<=flags<4 for _,_,flags in shape)
    assert all(cert['word_unit_counts'][h]==s[1] for h,s in zip(digests,shape,strict=True))
    certificates = {r['locus']:r for r in cert['rows']}
    rows = sorted(view['rows'],key=lambda r:(r['page'],r['locus']))
    assert len(certificates)==len(cert['rows'])==len(rows)==len({r['locus'] for r in rows})
    assert len(rows)==len({r['source_index'] for r in rows})
    for row in rows:
        budget()
        group,page,locus = (row[k] for k in ('group','page','locus'))
        assert split[group]['split']=='train' and page in split[group]['pages'] and row['fold']==folds[group]
        assert len(row['tail_digest'])==64
        c = certificates[locus]
        assert all(c[k]==row[k] for k in ROW_ID)
        ci = c['conversion_identity']
        source = v.split('_')[0]
        assert (ci['split'],ci['locus_id'],ci['folio_group'],ci['fold'],ci['source'],ci['view'])==(
            'train',locus,group,row['fold'],source,source+'|strict-v1')
        words = row['states']
        assert 2<=len(words)<=63 and all(type(w) is int and 0<=w<len(features) for w in words)
        assert [prior.pair(n) for n in row['lengths']]==[shape[w][:2] for w in words]
        assert c['unit_counts']==[shape[w][1] for w in words]
    sizes = (len(rows),sum(len(r['states']) for r in rows),len({r['group'] for r in rows}))
    assert owned or sizes==EXPECTED[v]
    return rows,shape,digests


def group_pages(rows):
    pages = defaultdict(list)
    for r in rows:
        pages[r['page']].append(r)
    assert all(len({r['group'] for r in page})==1 for page in pages.values())
    return dict(sorted(pages.items()))


def denominator(page):
    return sum((len(a['states'])-1)*(len(b['states'])-1) for a,b in combinations(page,2))


def support(pages,shape,audit,budget):
    opportunities, witnesses = {}, []
    for name,page in pages.items():
        budget()
        opportunities[name] = denominator(page)
        if not opportunities[name]:
            continue
        observed = [model.observed_pairs(r['states']) for r in page]
        total = sum(observed,Counter())
        for i,(r,pairs) in enumerate(zip(page,observed,strict=True)):
            others = sum((p for j,p in enumerate(observed) if j!=i),Counter()) if audit else total-pairs
            found = model.swap_witness(r['states'],shape,others,audit)
            if found:
                witnesses.append({k:r[k] for k in ROW_ID} | dict(positions=found[:2],signed_change=found[2]))
    gates = dict(lines=sum(map(len,pages.values())),groups=len({rs[0]['group'] for rs in pages.values()}),
                 pages=len(pages),opportunity_pages=sum(bool(n) for n in opportunities.values()),
                 opportunities=sum(opportunities.values()),mobile_lines=len(witnesses),
                 mobile_pages=len({r['page'] for r in witnesses}),mobile_groups=len({r['group'] for r in witnesses}))
    gates['passes'] = gates['mobile_lines']>=15 and gates['mobile_groups']>=8
    return gates,opportunities,witnesses


def exact_pages(pages,shape,opportunities,audit,budget):
    rows = []
    for name,page in pages.items():
        budget()
        original = model.page_counts([model.observed_pairs(r['states']) for r in page],audit)
        expected = model.page_counts([model.exact_pairs(r['states'],shape,audit) for r in page],audit)
        rows.append(dict(page=name,group=page[0]['group'],loci=[r['locus'] for r in page],
                         denominator=opportunities[name],observed=original,expected_exact=list(map(str,expected))))
    return rows


def aggregate(pages):
    out = defaultdict(lambda: [0,0,0,F(),F()])
    for page in pages:
        row = out[page['group']]
        increments = [page['denominator'],*page['observed'],*map(F,page['expected_exact'])]
        for i,value in enumerate(increments):
            row[i] += value
    return dict(sorted(out.items()))


def mean(values):
    return sum(values,F())/len(values)


def reference(pages,shape,audit,seed,budget):
    rng = Random(seed)
    digest = sha256()
    groups = defaultdict(lambda: [0,0])
    for page in pages.values():
        budget()
        pairs = []
        for row in page:
            words = row['states']
            draw = shuffle.rearrange(words,shape,rng,audit)
            assert draw[0]==words[0] and draw[-1]==words[-1] and Counter(draw)==Counter(words)
            assert [shape[w] for w in words]==[shape[w] for w in draw]
            digest.update(encode([row['page'],row['locus'],draw]))
            pairs.append(model.observed_pairs(draw))
        group = groups[page[0]['group']]
        same,reverse = model.page_counts(pairs,audit)
        group[0] += same
        group[1] += reverse
    return digest.hexdigest(),dict(sorted(groups.items()))


def score(pages,shape,opportunities,audit,seed,budget,checkpoint):
    page_totals = exact_pages(pages,shape,opportunities,audit,budget)
    groups = aggregate(page_totals)
    primary = {g:r for g,r in groups.items() if r[0]}
    obs = mean([F(1000*(r[1]-r[2]),r[0]) for r in primary.values()])
    exp = mean([1000*(r[3]-r[4])/r[0] for r in primary.values()])
    rows = [dict(group=g,glyphs=r[0],gain_bits=float(1000*(r[1]-r[2]-r[3]+r[4]))) for g,r in primary.items()]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    bootstrap = sampler(rows,seed)
    bootstrap['summary']['negative_groups'] = sum(r[1]-r[2]<r[3]-r[4] for r in primary.values())
    assert abs(bootstrap['summary']['mean']-float(obs-exp))<1e-10
    references = []
    for i in range(DRAWS):
        draw_seed = seed+i+1
        digest,draw = reference(pages,shape,audit,draw_seed,budget)
        statistic = mean([F(1000*(draw[g][0]-draw[g][1]),r[0]) for g,r in primary.items()])
        item = dict(seed=draw_seed,sha256=digest,groups=draw,rate_exact=str(statistic),
                    at_least_original=statistic>=obs,at_most_original=statistic<=obs)
        references.append(item)
        checkpoint(dict(stage='REFERENCE_COMPLETE',**item))
    return dict(page_totals=page_totals,group_totals={g:[*r[:3],*map(str,r[3:])] for g,r in groups.items()},
                observed_exact=str(obs),expected_exact=str(exp),bootstrap=bootstrap,references=references,
                references_at_least=sum(r['at_least_original'] for r in references),
                references_at_most=sum(r['at_most_original'] for r in references))


def decision(views):
    if not all(v['support']['passes'] for v in views.values()):
        return 'UNASSESSABLE_PHRASE_ORIENTATION_SUPPORT'
    scores = [v['scoring'] for v in views.values()]
    if all(F(s['observed_exact'])-F(s['expected_exact'])>F(1,50) and
           s['bootstrap']['summary']['low']>1e-10 and not s['references_at_least'] for s in scores):
        return 'SAME_ORDER_PAIR_EXCESS'
    if all(F(s['observed_exact'])-F(s['expected_exact'])<-F(1,50) and
           s['bootstrap']['summary']['high']<-1e-10 and not s['references_at_most'] for s in scores):
        return 'REVERSE_ORDER_PAIR_EXCESS'
    return 'UNRESOLVED_PHRASE_ORIENTATION'


def evaluate(saved,split,folds,audit,budget,checkpoint,owned=False):
    primary = saved['conditions']['JOINT']
    assert primary['outcome']=='CONDITIONAL_BODY_ORDER_EXCESS' and set(primary['views'])==set(VIEWS)
    views,work = {},{}
    for v in VIEWS:
        rows,shape,digests = prepare(primary['views'][v],saved['source_matching'][v],v,split,folds,budget,owned)
        pages = group_pages(rows)
        gate,opportunities,witnesses = support(pages,shape,audit,budget)
        checkpoint(dict(stage='ORIENTATION_SUPPORT',view=v,support=gate))
        ledger = [{k:r[k] for k in ROW_ID} | dict(words=len(r['states']),full_scaffold=[list(shape[w]) for w in r['states']],
                                                   ordered_word_hashes=[digests[w] for w in r['states']]) for r in rows]
        views[v] = dict(support=gate,opportunities=opportunities,mobility_witnesses=witnesses,rows=ledger)
        work[v] = (pages,shape,opportunities)
    if all(v['support']['passes'] for v in views.values()):
        for i,v in enumerate(VIEWS):
            views[v]['scoring'] = score(*work[v],audit,SEED+1000*i,budget,lambda row:checkpoint(row | dict(view=v)))
    return dict(outcome=decision(views),views=views)


def fixture(groups=10):
    saved,split,folds = prior.toy()
    for v in VIEWS:
        result = saved['conditions']['JOINT']['views'][v]
        cert = saved['source_matching'][v]
        digest = [sha256(str(w).encode()).hexdigest() for w in range(6)]
        shapes = [(1,1,0),(2,2,0),(2,2,0),(2,2,0),(2,2,1),(1,1,0)]
        result['features'] = [dict(length=list(s[:2]),flags=s[2],word_digest=h) for s,h in zip(shapes,digest,strict=True)]
        cert['word_unit_counts'] = {h:s[1] for s,h in zip(shapes,digest,strict=True)}
        result['rows'],cert['rows'] = [],[]
        for i in range(groups):
            g = f'f{i+20}'
            page = g+'r'
            split[g],folds[g] = dict(split='train',pages=[page]),i%5
            for j,words in enumerate(([0,1,2,3,4,5],[0,1,2,3,4,5],[5,3,2,1,0])):
                # Intentional disagreement between index and recorded locus order.
                identity = dict(source_index=3*i+2-j,locus=f'{page}.{j+1}',page=page,group=g,fold=folds[g],
                                tail_digest=sha256(encode(words)).hexdigest())
                result['rows'].append(identity | dict(states=words,lengths=[list(shapes[w][:2]) for w in words]))
                src = v.split('_')[0]
                ci = dict(split='train',locus_id=identity['locus'],folio_group=g,fold=folds[g],source=src,view=src+'|strict-v1')
                cert['rows'].append(identity | dict(conversion_identity=ci,unit_counts=[shapes[w][1] for w in words]))
        result['rows'].reverse()
        cert['rows'].reverse()
    return saved,split,folds


def volume_check():
    samples = []
    for lines,words,groups in EXPECTED.values():
        rng = Random(1587888+lines)
        shape = [(2+i%4,2+i%4,i%2) for i in range(240)]
        rows = []
        for i in range(lines):
            n = words//lines+int(i<words%lines)
            g = f'g{i%groups}'
            page = g+str(i//groups%2)
            row = [rng.randrange(len(shape)) for _ in range(n)]
            rows.append(dict(page=page,group=g,locus=f'{page}.{i}',source_index=lines-i,fold=i%groups%5,
                             states=row,tail_digest='0'*64))
        pages = group_pages(rows)
        results = []
        for audit in (False,True):
            start = time.monotonic()
            _,opportunities,_ = support(pages,shape,audit,lambda:None)
            exact = exact_pages(pages,shape,opportunities,audit,lambda:None)
            fixed_seconds = time.monotonic()-start
            start = time.monotonic()
            refs = [reference(pages,shape,audit,SEED+i,lambda:None) for i in range(8)]
            projected = fixed_seconds+(time.monotonic()-start)*DRAWS/8
            samples.append(dict(lines=lines,words=words,groups=groups,auditor=audit,projected_seconds=projected))
            results.append((exact,refs))
        assert results[0]==results[1]
    forecast = max(sum(r['projected_seconds'] for r in samples if r['auditor']==a) for a in (False,True))
    assert forecast<120,'OWNED_FORECAST_CAP'
    return dict(full_volume_samples=samples,worst_phase_forecast_seconds=forecast)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1587.py')))
    start = time.monotonic()
    try:
        checks = qualify() | volume_check()
        for direction,outcome in ((1,'SAME_ORDER_PAIR_EXCESS'),(-1,'REVERSE_ORDER_PAIR_EXCESS')):
            s = dict(observed_exact=str(direction*F(3,100)),expected_exact='0',references_at_least=0,
                     references_at_most=0,bootstrap=dict(summary=dict(low=.02*direction,high=.02*direction)))
            d = dict(support=dict(passes=True),scoring=s)
            assert decision({'A':d,'B':d})==outcome
            s['observed_exact'] = str(direction*F(1,50))
            assert decision({'A':d,'B':d})=='UNRESOLVED_PHRASE_ORIENTATION'
        saved,split,folds = fixture()
        path = folder+'/fixture.json.gz'
        base.write(path,saved,True)
        for audit in (False,True):
            result = evaluate(load_container(path,base.sha(path)),split,folds,audit,lambda:None,lambda row:None,True)
            assert all(v['support']['passes'] and len(v['scoring']['references'])==DRAWS for v in result['views'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        limited,ls,lf = fixture(1)
        refused = evaluate(limited,ls,lf,False,lambda:None,lambda row:None,True)
        assert refused['outcome']=='UNASSESSABLE_PHRASE_ORIENTATION_SUPPORT' and all('scoring' not in v for v in refused['views'].values())
        try:
            evaluate(limited,ls | {'f20':dict(split='validation',pages=['f20r'])},lf,False,lambda:None,lambda row:None,True)
        except AssertionError:
            pass
        else:
            raise AssertionError('protected role accepted')
        checks.update(actual_compressed_input_and_conversion_roles=True,source_index_disagreement_exercised=True,
                      actual_gate_and_reference_paths=True,saved_complete_audit=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1587.py','src/statistics/crossline_pair_orientation.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    allowed = SOURCES[phase]
    assert base.load('data/metadata/E1569_closure.json')['audit']=='PASS'
    with (ROOT/OUT/f'{phase}_started.json').open('x',encoding='utf8') as stream:
        stream.write(encode(dict(freeze_commit=freeze,sources=allowed,role='TRAIN_ONLY')).decode())
    start = time.monotonic()
    peak,consumed = 0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start<240,'TIME_CAP'
        peak = max(peak,prior.working_set())
        assert peak<512*1024**2,'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            path,digest = next(iter(allowed.items()))
            budget()
            consumed.append(path)
            journal.write(encode(dict(path=path,sha256=digest)).decode())
            journal.flush()
            saved = load_container(path,digest)

            def checkpoint(row):
                progress.write(encode(row).decode())
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(saved,base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],
                              audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                              consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
