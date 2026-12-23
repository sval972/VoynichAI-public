"""Conditional productive body likelihood at recorded paragraph marks."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import marked_body_profiles as model
from tools import E1539 as fitlib, E1559_core as body
from tools.E1580 import finalize
from tools.marked_body_profile_checks import qualify

base, archive, encode = fitlib.base, fitlib.archive, fitlib.encode
VIEWS = ('ZL_EVA','IT_EVA')
OUT = 'results/E1586'
REG = 'data/metadata/E1586_registration.json'
PROTOCOL = 'experiments/E1586_MARKED_BODY_PROFILE_PROTOCOL.md'
SEED = 1586000
TOL = 1e-10
LAWS = ('MARKED','SHIFT','SHARED')
CONTRASTS = (('MARKED','SHIFT'),('MARKED','SHARED'),('SHIFT','SHARED'))
FRAME = {v:f'results/E1165/v1/{v}/frame.json.gz' for v in VIEWS}
EDGE = {v:f'results/E1108/v1/{v}/boundary_eligibility.json.gz' for v in VIEWS}
EDGE_SHA = dict(zip(EDGE.values(),('3af43aa9af5f12f5ca2611231292930cd92af6f89715e604277bf11d8dcaca30',
                                  '5029b62c5fefc9bbe003c1f3f3be78e14fd224b632c1d5e48d3c5ae7f1bc582f'),strict=True))
SOURCES = {phase:paths | EDGE_SHA for phase,paths in fitlib.SOURCES.items()}
EXPECTED = dict(zip(VIEWS,((682,5000,43),(1575,12676,45)),strict=True))


def load_container(path,digest,array):
    data = json.loads(archive.read_once(path,digest,cap=48*1024**2))
    assert isinstance(data,list if array else dict)
    return data


def edge_index(edges,split):
    result = {}
    for row in edges:
        group,page,locus = (row[k] for k in ('group','page','locus'))
        assert split[group]['split']=='train' and page in split[group]['pages']
        assert locus.rsplit('.',1)[0]==page and locus not in result
        result[locus] = row
    return result


def prepare(frame, fit, edges, split, folds, audit, budget):
    rows, prepared = fitlib.prepare(frame,fit,split,folds,audit)
    raw = {r['source_index']:r['line'].split(' ')[2:-1] for r in frame}
    edge = edge_index(edges,split)
    paths,dispositions = model.chains(rows,edge,audit)
    for row in rows:
        words = raw[row['source_index']]
        assert len(words)==row['words']-2
        row['outgoing_disposition'] = dispositions[row['locus']]
        row['recorded_successor'] = edge.get(row['locus'],{}).get('next_locus')
        row['body_slots'] = len(words)
        row['unfixed_body_slots'] = sum(len(w)>=3 for w in words)
    by_locus = {r['locus']:r for r in rows}
    chain_rows = []
    for path in paths:
        budget()
        chain = [by_locus[locus] for locus in path]
        sizes = model.sizes_from_marks(path,dispositions)
        rotations = model.rotations(sizes)
        active = [i for i,r in enumerate(chain) if r['unfixed_body_slots']]
        assert len({(r['page'],r['group'],r['fold']) for r in chain})==1
        item = {k:chain[0][k] for k in ('group','page','fold')}
        chain_rows.append(item | dict(loci=list(path),segment_sizes=list(sizes),rotations=len(rotations),
                                      marked=len(sizes)>1,body_slots=sum(r['body_slots'] for r in chain),
                                      unfixed_body_slots=sum(r['unfixed_body_slots'] for r in chain),
                                      informative_lines=len(active),placement_can_matter=model.placement_changes(active,rotations)))
    scored = [r for r in chain_rows if r['marked']]
    informative = [r for r in scored if r['placement_can_matter']]
    gate = dict(original_lines=len(rows),original_tailwords=sum(r['words'] for r in rows),
                original_groups=len({r['group'] for r in rows}),edge_records=len(edges),
                unused_edge_records=len(edge.keys()-by_locus.keys()),dispositions=dict(Counter(dispositions.values())),
                all_chains=len(chain_rows),marked_chains=len(scored),marked_groups=len({r['group'] for r in scored}),
                scored_body_slots=sum(r['body_slots'] for r in scored),
                informative_chains=len(informative),informative_groups=len({r['group'] for r in informative}),
                informative_unfixed_body_slots=sum(r['unfixed_body_slots'] for r in informative))
    gate['passes'] = (gate['informative_chains']>=16 and gate['informative_groups']>=8 and
                      gate['informative_unfixed_body_slots']>=120)
    return dict(rows=rows,chains=chain_rows,support=gate), by_locus, raw, prepared


def conditional_likelihood(law, masses, index, word):
    if len(word)<=2:
        return 0.
    key = len(word),index[word[0]],index[word[-1]]
    lo,hi = (float(a[key]) for a in masses)
    assert 0<lo<=hi and (hi-lo)/lo<1e-10
    result = law.word_log(word)-log((lo+hi)/2)
    assert result<=TOL
    return result


def emissions(frame, raw, prepared, audit, budget, checkpoint):
    alphabet = sorted(base.ALPHABET)
    index = {glyph:i for i,glyph in enumerate(alphabet)}
    limit = max((len(w) for row in frame for w in raw[row['source_index']]),default=2)
    models = {}
    for fold in sorted({row['fold'] for row in frame}):
        d = prepared[fold]
        laws = [fitlib.old.ProfileLaw(d['counts'],d['classes'][z],alphabet,audit) for z in ('A','B')]
        models[fold] = [(law,body.flag_masses(law,limit,audit,budget),{}) for law in laws]
        checkpoint(dict(stage='WORD_SCAFFOLD_MASSES_READY',fold=fold,limit=limit))
    values = {}
    for row in frame:
        budget()
        words = raw[row['source_index']]
        components = []
        for law,masses,cache in models[row['fold']]:
            for word in words:
                if word not in cache:
                    cache[word] = conditional_likelihood(law,masses,index,word)
            components.append(fsum(cache[w] for w in words))
        values[row['locus']] = components
    return values


def score(data, by_locus, raw, fits, audit, seed, budget, checkpoint):
    chains = [r for r in data['chains'] if r['marked']]
    values = emissions([by_locus[locus] for r in chains for locus in r['loci']],raw,fits,audit,budget,checkpoint)
    totals = defaultdict(list)
    for chain in chains:
        budget()
        scores, by_rotation = model.scores([values[locus] for locus in chain['loci']],
                                           tuple(chain['segment_sizes']),float(fits[chain['fold']]['prior']),audit)
        chain.update(log_density_over_line_reset=scores,rotation_scores=[(list(s),v) for s,v in by_rotation],
                     line_body_log_components=[values[locus] for locus in chain['loci']])
        totals[chain['group']].append(chain)
        checkpoint(dict(stage='MARKED_CHAIN_SCORED',root=chain['loci'][0],body_slots=chain['body_slots'],scores=scores))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    rows = {}
    for a,b in CONTRASTS:
        records = [dict(group=g,glyphs=sum(r['body_slots'] for r in chains),
                        gain_bits=fsum((r['log_density_over_line_reset'][a]-r['log_density_over_line_reset'][b])/
                                       log(2) for r in chains)) for g,chains in sorted(totals.items())]
        excluded = [r['group'] for r in records if not r['glyphs']]
        assert all(abs(r['gain_bits'])<=TOL for r in records if not r['glyphs'])
        records = [r for r in records if r['glyphs']]
        output = bootstrap(records,seed)
        negative = sum(r['gain_bits']/r['glyphs'] < -TOL for r in records)
        output['summary']['negative_groups'] = negative
        rows[f'{a}_{b}'] = output | dict(group_rows=records,zero_denominator_groups=excluded)
    return rows


def decide(views):
    for law in LAWS:
        wins = []
        for view in views.values():
            for a,b in CONTRASTS:
                if law in (a,b):
                    summary = view['contrasts'][f'{a}_{b}']['summary']
                    mean,lower = (summary['mean'],summary['low']) if law==a else (-summary['mean'],-summary['high'])
                    wins.append(mean>.01 and lower>TOL)
        if all(wins):
            return f'{law}_BODY_PROFILE_FAVORED'
    return 'UNRESOLVED_MARKED_BODY_PROFILE'


def evaluate(read,fit_path,split,folds,audit,budget,checkpoint,owned=False):
    fit = read(fit_path,False)
    prepared = {}
    for v in VIEWS:
        prepared[v] = prepare(read(FRAME[v],True),fit['views'][v]['fits'],read(EDGE[v],True),split,folds,audit,budget)
        gate = prepared[v][0]['support']
        if not owned:
            assert tuple(gate[k] for k in ('original_lines','original_tailwords','original_groups'))==EXPECTED[v]
        checkpoint(dict(stage='SUPPORT_COMPLETE',view=v,support=gate))
    views = {v:d[0] for v,d in prepared.items()}
    if not all(v['support']['passes'] for v in views.values()):
        return dict(outcome='UNASSESSABLE_MARKED_BODY_SUPPORT',views=views)
    for i,v in enumerate(VIEWS):
        views[v]['contrasts'] = score(*prepared[v],audit,SEED+i,budget,lambda row:checkpoint(row | dict(view=v)))
    return dict(outcome=decide(views),views=views)


def fixture():
    frames,fit,split,folds = fitlib.fixture()
    saved = {'fit':fit}
    for v,frame in frames.items():
        by_group = defaultdict(list)
        for row in frame:
            by_group[row['group']].append(row)
        edges = []
        for group,rows in by_group.items():
            for i,row in enumerate(rows,1):
                row['locus'] = f'{group}r.{i}'
                nxt = f'{group}r.{i+1}' if i<len(rows) else None
                reason = 'no_eligible_consecutive_next' if nxt is None else 'paragraph_boundary' if i==2 else None
                edges.append(dict(group=group,page=row['page'],locus=row['locus'],next_locus=nxt,eligible=reason is None,
                                  reason=reason))
        saved[FRAME[v]],saved[EDGE[v]] = frame,edges
    return saved,split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1586.py')))
    start = time.monotonic()
    try:
        checks = qualify()
        def margins(ranks):
            return {f'{a}_{b}':dict(summary=dict(mean=ranks[a]-ranks[b],low=ranks[a]-ranks[b]-.002,
                                                high=ranks[a]-ranks[b]+.002)) for a,b in CONTRASTS}
        for law in LAWS:
            strong = dict(contrasts=margins({k:.02 if k==law else 0. for k in LAWS}))
            weak = dict(contrasts=margins({k:.008 if k==law else 0. for k in LAWS}))
            assert decide({'A':strong,'B':strong})==f'{law}_BODY_PROFILE_FAVORED'
            assert decide({'A':strong,'B':weak})=='UNRESOLVED_MARKED_BODY_PROFILE'
        saved,split,folds = fixture()
        paths = {}
        for i,(name,contents) in enumerate(saved.items()):
            path = f'{folder}/input_{i}.json.gz'
            base.write(path,contents,True)
            paths[name] = path,base.sha(path)

        def read(name,array):
            return load_container(*paths[name],array)

        for audit in (False,True):
            result = evaluate(read,'fit',split,folds,audit,lambda:None,lambda row:None,True)
            assert all(v['support']['passes'] and len(v['contrasts'])==3 for v in result['views'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        for v in VIEWS:
            for row in saved[EDGE[v]]:
                if row['reason']=='paragraph_boundary':
                    row.update(reason=None,eligible=True)
        def limited(name,array):
            return saved[name]
        absent = evaluate(limited,'fit',split,folds,False,lambda:None,lambda row:None,True)
        assert absent['outcome']=='UNASSESSABLE_MARKED_BODY_SUPPORT' and all('contrasts' not in r for r in absent['views'].values())
        bad = saved[EDGE[VIEWS[0]]][0]
        try:
            edge_index([bad],split | {bad['group']:dict(split='validation',pages=[bad['page']])})
        except AssertionError:
            pass
        else:
            raise AssertionError('protected edge identity accepted')
        checks.update(gzip_frames_fits_and_edges=True,actual_scaffold_probability_and_saved_audit=True,
                      full_volume_guard_and_no_support_branch=True,edge_role_refusal=True,
                      all_winners_and_joint_margin_refusals=True,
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
    for path in (REG,PROTOCOL,'tools/E1586.py','src/statistics/marked_body_profiles.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    allowed = SOURCES[phase]
    with (ROOT/OUT/f'{phase}_started.json').open('x',encoding='utf8') as stream:
        stream.write(encode(dict(freeze_commit=freeze,sources=allowed,role='TRAIN_ONLY')).decode())
    start = time.monotonic()
    peak,consumed = 0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start<180,'TIME_CAP'
        peak = max(peak,fitlib.working_set())
        assert peak<768*1024**2,'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path,array):
                budget()
                assert path in allowed and path not in consumed
                consumed.append(path)
                journal.write(encode(dict(path=path,sha256=allowed[path])).decode())
                journal.flush()
                return load_container(path,allowed[path],array)

            def checkpoint(row):
                progress.write(encode(row).decode())
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(read,f'results/E1533/{phase}.json.gz',base.load('data/metadata/folio_split.json'),
                              base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        assert set(consumed)==set(allowed)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                              consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
