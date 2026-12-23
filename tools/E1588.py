"""Exact TRAIN seed requirements under an optimistic one-edit copying rule."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import edit_seed_components as model
from tools import E1571 as prior, E1569_projection as projection
from tools.E1580 import finalize
from tools.edit_seed_component_checks import qualify

base,archive,encode = prior.base,prior.archive,prior.encode
OUT = 'results/E1588'
REG = 'data/metadata/E1588_registration.json'
PROTOCOL = 'experiments/E1588_MINIMUM_EDIT_SEEDS_PROTOCOL.md'
CONVERTED, CONVERTED_SHA = prior.parent.CONVERTED, prior.parent.CONVERTED_SHA
SOURCES = {phase:files | {CONVERTED:CONVERTED_SHA} for phase,files in prior.SOURCES.items()}
VIEWS = ('ZL_EVA','IT_EVA')
ROLE_FIELDS = ('view','source','source_sha256','alphabet','split','locus_id','folio_group','fold',
               'source_line_start','source_line_end','span_coordinates')
EXPECTED = dict(zip(VIEWS,((682,5682,43),(1575,14251,45)),strict=True))
POLICY_COUNTS = {'ZL|strict-v1':682,'ZL|uncertain-split-v1':1216,'ZL|uncertain-join-v1':1211,
                 'IT|strict-v1':1575,'IT|uncertain-split-v1':1575,'IT|uncertain-join-v1':1575}


def read_archive(path,digest,records):
    raw = archive.read_once(path,digest,cap=64*1024**2 if records else 16*1024**2)
    if records:
        return raw
    saved = json.loads(raw)
    assert saved['outcome']=='JOINT_LENGTH_BODY_ORDER_EXCESS' and saved['STA_ONLY_secondary_never_primary'] is True
    return saved


def parse_records(raw,split,folds,audit,budget,owned):
    entries = {v:{} for v in VIEWS}
    policies = Counter()
    for line in raw.splitlines():
        if not line.strip():
            continue
        budget()
        row = json.loads(line)
        source = row['source']
        assert (row['alphabet'],row['source_sha256'])==projection.SOURCE_INFO[source]
        src,policy = row['view'].split('|')
        assert src==source and policy in projection.POLICIES
        locus,group,fold = (row[k] for k in ('locus_id','folio_group','fold'))
        assert row['split']=='train' and split[group]['split']=='train' and fold==folds[group]
        policies[row['view']] += 1
        if policy!='strict-v1':
            continue
        page = locus.rsplit('.',1)[0]
        assert page in split[group]['pages'] and locus not in entries[source+'_EVA']
        assert row['span_coordinates']=='policy-normalized token codepoint offsets'
        assert 0<row['source_line_start']<=row['source_line_end']
        words,units,spans = (row[k] for k in ('tokens','units','spans'))
        assert len(words)==len(units)==len(spans) and len(words)>=3
        counts = [projection.unit_count(w,u,s,audit) for w,u,s in zip(words,units,spans,strict=True)]
        entries[source+'_EVA'][locus] = dict(page=page,group=group,fold=fold,tokens=words,units=units,counts=counts,
                                             role={k:row[k] for k in ROLE_FIELDS},unit_span_digest=sha256(encode(spans[1:])).hexdigest())
    assert owned or policies==POLICY_COUNTS
    return entries,dict(sorted(policies.items()))


def word_hash(word):
    return sha256(word.encode()).hexdigest()


def prepare(view,cert,rows,budget):
    originals = {r['locus']:r for r in view['rows']}
    verified = {r['locus']:r for r in cert['rows']}
    assert set(originals)==set(verified)==set(rows) and len(rows)==len(view['rows'])==len(cert['rows'])
    assert len(rows)==len({r['source_index'] for r in originals.values()})
    assert cert['all_word_ids_and_qy_flags_unchanged'] and cert['actual_MSword1_unused_for_scored_features']
    features = view['features']
    forms,groups = {},defaultdict(set)
    ledger = []
    for locus,r in sorted(rows.items()):
        budget()
        old,c = originals[locus],verified[locus]
        fields = ('source_index','locus','page','group','fold','tail_digest')
        assert all(old[k]==c[k] for k in fields) and all(r[k]==old[k] for k in ('page','group','fold'))
        assert c['conversion_identity']==r['role'] and c['canonical_spans_sha256']==r['unit_span_digest']
        words,units,counts = (r[k] for k in ('tokens','units','counts'))
        hashes = list(map(word_hash,words))
        assert c['canonical_units_sha256']==sha256(encode(units[1:])).hexdigest()
        assert old['tail_digest']==sha256(encode(words[1:])).hexdigest()
        assert c['unit_counts']==counts[1:] and [prior.pair(x) for x in old['lengths']]==list(zip(map(len,words[1:]),counts[1:],strict=True))
        assert all(type(w) is int and 0<=w<len(features) for w in old['states'])
        assert [features[i]['word_digest'] for i in old['states']]==hashes[1:]
        for word,unit,h in zip(words,units,hashes,strict=True):
            assert forms.setdefault(word,tuple(unit))==tuple(unit),'INCONSISTENT_WORD_UNITS'
            groups[word].add(r['group'])
            if h in cert['word_unit_counts']:
                assert cert['word_unit_counts'][h]==len(unit)
        ledger.append({k:old[k] for k in fields} | dict(word_hashes=hashes,
            canonical_word_hashes=[sha256(encode(unit)).hexdigest() for unit in units],actual_first_word_included=True))
    return forms,groups,ledger


def paired_anchors(entries):
    a,b = (entries[v] for v in VIEWS)
    anchors,positions = set(),[]
    agreement = 0
    for locus in sorted(a.keys() & b.keys()):
        x,y = a[locus],b[locus]
        assert all(x[k]==y[k] for k in ('group','page','fold'))
        if x['tokens'][1:]!=y['tokens'][1:]:
            continue
        agreement += 1
        for i,word in enumerate(x['tokens'][1:],1):
            anchors.add(word)
            positions.append(dict(locus=locus,page=x['page'],group=x['group'],tail_position=i,word_sha256=word_hash(word)))
    return anchors,positions,dict(common_loci=len(a.keys() & b.keys()),equal_complete_tails=agreement,
                                  corroborated_types=len(anchors),corroborated_positions=len(positions))


def graph(forms,groups,links,anchors,audit,budget):
    universe = set(forms)
    edges = set().union(*links.values())
    budget()
    comp = model.components(universe,edges,audit)
    assert len(universe)==sum(map(len,comp))
    rows = model.inventory(comp,groups,anchors)
    group_names = sorted(set().union(*groups.values()))
    counts = {g:[0,0] for g in group_names}
    for row in rows:
        if row['unique_group'] is not None:
            item = counts[row['unique_group']]
            item[0] += 1
            item[1] += bool(row['corroborated_words'])
    hashed = {word:word_hash(word) for word in universe}
    assert len(set(hashed.values()))==len(hashed)
    components = [r | dict(words=[hashed[w] for w in r['words']],
                           corroborated_words=[hashed[w] for w in r['corroborated_words']]) for r in rows]
    return dict(types=len(universe),edges=len(edges),components=components,group_seed_counts=counts,
                edges_by_convention={source:[[hashed[a],hashed[b]] for a,b in sorted(pairs)]
                                     for source,pairs in sorted(links.items())})


def evaluate(saved,raw,split,folds,audit,budget,checkpoint,owned=False):
    primary = saved['conditions']['JOINT']
    assert primary['outcome']=='CONDITIONAL_BODY_ORDER_EXCESS' and set(primary['views'])==set(VIEWS)
    entries,policies = parse_records(raw,split,folds,audit,budget,owned)
    anchors,positions,common = paired_anchors(entries)
    views,pooled_words,pooled_links,pooled_groups = {},set(),{},defaultdict(set)
    for view in VIEWS:
        forms,groups,ledger = prepare(primary['views'][view],saved['source_matching'][view],entries[view],budget)
        totals = (len(ledger),sum(len(r['word_hashes']) for r in ledger),len({r['group'] for r in ledger}))
        assert owned or totals==EXPECTED[view]
        links = {view+'_EVA_CODEPOINT':model.edges({w:tuple(w) for w in forms},audit,budget),
                 view+'_CANONICAL_UNIT':model.edges(forms,audit,budget)}
        views[view] = dict(rows=ledger,graph=graph(forms,groups,links,anchors,audit,budget))
        pooled_words.update(forms)
        pooled_links.update(links)
        for word,present in groups.items():
            pooled_groups[word].update(present)
        checkpoint(dict(stage='WITNESS_GRAPH_COMPLETE',view=view,types=len(forms),
                        edges={k:len(edges) for k,edges in links.items()}))
    optimistic = graph(pooled_words,pooled_groups,pooled_links,anchors,audit,budget)
    # Links are already retained, with provenance, in the two separate views.
    del optimistic['edges_by_convention']
    support = sum(x[1]>=2 for x in optimistic['group_seed_counts'].values())
    status = 'ONE_SEED_BUDGET_OBSTRUCTED' if support>=8 else 'NO_COHORT_SEED_CERTIFICATE'
    checkpoint(dict(stage='OPTIMISTIC_GRAPH_COMPLETE',types=optimistic['types'],edges=optimistic['edges'],groups_requiring_two=support))
    return dict(outcome=status,source_policy_counts=policies,views=views,optimistic=optimistic,
                groups_requiring_two=support,common=common,agreement_positions=positions)


def fixture(groups=9):
    saved,split,folds = prior.toy()
    records = []
    for v in VIEWS:
        source = v.split('_')[0]
        alphabet,digest = projection.SOURCE_INFO[source]
        view = saved['conditions']['JOINT']['views'][v]
        cert = saved['source_matching'][v]
        view['rows'],view['features'],cert['rows'],cert['word_unit_counts'] = [],[],[],{}
        codes = {glyph:f'A{digit}' for glyph,digit in zip('abcdefg','1234567',strict=True)}
        for i in range(groups):
            g = f'f{i+20}'
            page = g+'r'
            split[g],folds[g] = dict(split='train',pages=[page]),i%5
            k = i+2
            words = ['a','b'*(3*k),'c'*(3*k)]
            if v==VIEWS[1] and i==groups-1:
                words[-1] = 'd'*(3*k)
            units = [[codes[c] for c in w] for w in words]
            spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(us)] for us in units]
            locus = page+'.1'
            role = dict(view=source+'|strict-v1',source=source,source_sha256=digest,alphabet=alphabet,
                        split='train',locus_id=locus,folio_group=g,fold=folds[g],source_line_start=i+1,
                        source_line_end=i+1,span_coordinates='policy-normalized token codepoint offsets')
            records.append(role | dict(tokens=words,units=units,spans=spans))
            if i==0:
                records.append(records[-1] | dict(view=source+'|uncertain-split-v1'))
            identity = dict(source_index=groups-i,locus=locus,page=page,group=g,fold=folds[g],
                            tail_digest=sha256(encode(words[1:])).hexdigest())
            sizes = list(map(len,words[1:]))
            states = []
            for w in words[1:]:
                h = word_hash(w)
                states.append(len(view['features']))
                view['features'].append(dict(length=[len(w),len(w)],flags=0,word_digest=h))
                cert['word_unit_counts'][h] = len(w)
            view['rows'].append(identity | dict(states=states,lengths=[[n,n] for n in sizes]))
            cert['rows'].append(identity | dict(conversion_identity=role,unit_counts=sizes,
                canonical_units_sha256=sha256(encode(units[1:])).hexdigest(),
                canonical_spans_sha256=sha256(encode(spans[1:])).hexdigest()))
    return saved,records,split,folds


def volume_check():
    # One fixed 4,096-type synthetic universe with realistic length range.
    alphabet = 'abcdefgh'
    forms = {''.join(w):w for w in product(alphabet,repeat=4)}
    results,seconds = [],[]
    for audit in (False,True):
        start = time.monotonic()
        pairs = model.edges(forms,audit)
        assert len(model.components(forms,pairs,audit))==1
        seconds.append(time.monotonic()-start)
        results.append(pairs)
    assert results[0]==results[1] and 4*max(seconds)<100
    return dict(types=len(forms),edges=len(results[0]),seconds=seconds,conservative_graph_seconds=4*max(seconds))


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1588.py')))
    start = time.monotonic()
    try:
        checks = qualify() | dict(graph_volume=volume_check())
        saved,records,split,folds = fixture()
        jpath = folder+'/owned_joint.json.gz'
        rpath = folder+'/owned_records.jsonl.gz'
        base.write(jpath,saved,True)
        raw = b''.join(encode(r) for r in records)
        with (ROOT/rpath).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        for audit in (False,True):
            result = evaluate(read_archive(jpath,base.sha(jpath),False),read_archive(rpath,base.sha(rpath),True),
                              split,folds,audit,lambda:None,lambda row:None,True)
            assert result['outcome']=='ONE_SEED_BUDGET_OBSTRUCTED' and result['groups_requiring_two']==8
            assert result['common']['equal_complete_tails']==8
            assert result['source_policy_counts']['ZL|uncertain-split-v1']==1
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        toy,small,ss,ff = fixture(2)
        below = evaluate(toy,b''.join(encode(r) for r in small),ss,ff,False,lambda:None,lambda row:None,True)
        assert below['outcome']=='NO_COHORT_SEED_CERTIFICATE' and below['groups_requiring_two']==1
        try:
            parse_records(raw,split | {'f20':dict(split='validation',pages=['f20r'])},folds,False,lambda:None,True)
        except AssertionError:
            pass
        else:
            raise AssertionError('protected role accepted')
        checks.update(actual_json_and_jsonl_adapters=True,paired_anchor_exclusion_and_both_decisions=True,
                      first_words_and_other_policies_preserved=True,role_barrier=True,saved_audit=True,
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
    for path in (REG,PROTOCOL,'tools/E1588.py','src/statistics/edit_seed_components.py'):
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
            files = []
            for path,digest in allowed.items():
                budget()
                consumed.append(path)
                journal.write(encode(dict(path=path,sha256=digest)).decode())
                journal.flush()
                files.append(read_archive(path,digest,path==CONVERTED))

            def checkpoint(row):
                progress.write(encode(row).decode())
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(*files,base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],
                              audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                              consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
