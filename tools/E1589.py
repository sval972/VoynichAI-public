"""Stress the E1588 seed count with one relaxed unseen bridge per group."""

from collections import defaultdict
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import edit_bridge_contact as model
from tools import E1588 as prior
from tools.E1580 import finalize
from tools.edit_bridge_contact_checks import qualify

base,archive,encode = prior.base,prior.archive,prior.encode
OUT = 'results/E1589'
REG = 'data/metadata/E1589_registration.json'
PROTOCOL = 'experiments/E1589_ONE_HIDDEN_BRIDGE_PROTOCOL.md'
SAVED = 'results/E1588/producer.json.gz'
SAVED_SHA = '12c00e94eb009bdf3106ba17f69ce94a8d0f8ab45c9bbef3180fbb71a7508b15'
SOURCES = {p:{SAVED:SAVED_SHA,prior.CONVERTED:prior.CONVERTED_SHA} for p in ('producer','auditor')}
CHANNELS = ('EVA_LITERAL','ZL_CANONICAL','IT_CANONICAL')


def read_archive(path,digest,records):
    raw = archive.read_once(path,digest,cap=64*1024**2 if records else 16*1024**2)
    if records:
        return raw
    saved = json.loads(raw)
    assert saved['outcome']=='ONE_SEED_BUDGET_OBSTRUCTED'
    return saved


def prepare(saved,raw,split,folds,audit,budget,owned):
    records,policy_counts = prior.parse_records(raw,split,folds,audit,budget,owned)
    assert policy_counts==saved['source_policy_counts']
    source = saved['optimistic']
    components = source['components']
    by_word = {}
    for i,row in enumerate(components):
        assert row['groups'] and len(set(row['groups']))==len(row['groups'])
        assert set(row['corroborated_words'])<=set(row['words']) and row['words']
        assert (len(row['groups'])==1 and row['unique_group']==row['groups'][0] or
                len(row['groups'])>1 and row['unique_group'] is None)
        for h in row['words']:
            assert len(h)==64 and h not in by_word
            by_word[h] = i
    assert len(by_word)==source['types']
    forms = {name:defaultdict(set) for name in CHANNELS}
    groups,seen = defaultdict(set),set()
    corroborated = {h for row in components for h in row['corroborated_words']}
    assert corroborated=={row['word_sha256'] for row in saved['agreement_positions']}
    for view,canon in zip(prior.VIEWS,CHANNELS[1:],strict=True):
        rows = saved['views'][view]['rows']
        by_locus = {r['locus']:r for r in rows}
        assert len(rows)==len(by_locus) and set(records[view])==set(by_locus)
        for locus,r in records[view].items():
            budget()
            old = by_locus[locus]
            assert all(r[k]==old[k] for k in ('group','page','fold')) and old['actual_first_word_included'] is True
            hashes = list(map(prior.word_hash,r['tokens']))
            assert hashes==old['word_hashes'] and sha256(encode(r['tokens'][1:])).hexdigest()==old['tail_digest']
            assert [sha256(encode(u)).hexdigest() for u in r['units']]==old['canonical_word_hashes']
            for word,h,units in zip(r['tokens'],hashes,r['units'],strict=True):
                i = by_word[h]
                groups[i].add(r['group'])
                forms[CHANNELS[0]][tuple(word)].add(i)
                forms[canon][tuple(units)].add(i)
                seen.add(h)
    assert seen==by_word.keys() and all(groups[i]==set(row['groups']) for i,row in enumerate(components))
    assert all(len(c)==1 for channel in forms.values() for c in channel.values())
    for row in saved['agreement_positions']:
        budget()
        a,b = (records[v][row['locus']] for v in prior.VIEWS)
        assert a['group']==b['group']==row['group'] and a['page']==b['page']==row['page']
        i = row['tail_position']
        assert 1<=i<len(a['tokens']) and a['tokens'][1:]==b['tokens'][1:]
        assert prior.word_hash(a['tokens'][i])==row['word_sha256']
    return forms,components


def assess(forms,components,original,audit,budget,checkpoint):
    indexes = [model.ContactIndex(forms[name],audit) for name in CHANNELS]
    rows = {}
    for group,count in sorted(original.items()):
        budget()
        exclusive = [i for i,c in enumerate(components) if c['unique_group']==group]
        targets = [i for i in exclusive if components[i]['corroborated_words']]
        assert count==[len(exclusive),len(targets)]
        if len(targets)<2:
            rows[group] = dict(original=len(targets),assessed=False,reason='ALREADY_WITHIN_ONE_SEED_BUDGET')
            continue
        grounded = set(range(len(components)))-set(exclusive)
        channels = [index.patterns(targets,grounded,literal,budget) for index,literal in zip(indexes,(True,False,False),strict=True)]
        assert prod(map(len,channels))<=2_000_000,'COMBINATION_CAP'
        relaxed = model.optimize(targets,channels,audit)
        literal = model.optimize(targets,channels[:1],audit)
        assert 0<=relaxed['remaining']<=literal['remaining']<=len(targets)
        for result in (literal,relaxed):
            for sequence in result['representations']:
                if sequence is not None:
                    assert sequence and sequence.count(model.UNSEEN)<=1
        rows[group] = dict(assessed=True,targets=targets,all_exclusive=len(exclusive),
                           pattern_counts=dict(zip(CHANNELS,map(len,channels),strict=True)),
                           relaxed=relaxed,literal_only=literal,original=len(targets))
        checkpoint(dict(stage='GROUP_BRIDGE_COMPLETE',group=group,original=len(targets),
                        relaxed_remaining=relaxed['remaining'],literal_remaining=literal['remaining']))
    originally = sum(r['assessed'] for r in rows.values())
    broad = sum(r['assessed'] and r['relaxed']['remaining']>=2 for r in rows.values())
    narrow = sum(r['assessed'] and r['literal_only']['remaining']>=2 for r in rows.values())
    assert broad<=narrow<=originally
    return dict(outcome='ONE_SEED_BOUND_SURVIVES_RELAXED_BRIDGE' if broad>=8 else 'ONE_BRIDGE_SENSITIVE',
                original_over_budget_groups=originally,relaxed_over_budget_groups=broad,
                literal_only_over_budget_groups=narrow,groups=rows)


def evaluate(saved,raw,split,folds,audit,budget,checkpoint,owned=False):
    forms,components = prepare(saved,raw,split,folds,audit,budget,owned)
    original = saved['optimistic']['group_seed_counts']
    assert sum(count[1]>=2 for count in original.values())==saved['groups_requiring_two']
    if not owned:
        assert len(components)==501 and len(original)==45 and saved['groups_requiring_two']==11
        assert len(forms[CHANNELS[0]])==3900
    checkpoint(dict(stage='ORIGINAL_GRAPH_AND_UNIT_INVENTORY_VERIFIED',original_groups=len(original),
                    channel_types={name:len(forms[name]) for name in CHANNELS}))
    return assess(forms,components,original,audit,budget,checkpoint)


def volume_check():
    alphabet = 'abcdefg'
    observed = {word:{i//3} for i,word in enumerate(product(alphabet,repeat=4))}
    grounds = set(range(len(observed)//3+1))-{0,200,500,600,700,750,800}
    targets = (0,200,500,600,700,750,800)
    options,times = [],[]
    for audit in (False,True):
        start = time.monotonic()
        index = model.ContactIndex(observed,audit)
        options.append(index.patterns(targets,grounds,True))
        times.append(time.monotonic()-start)
    assert options[0]==options[1] and max(times)*33<120
    return dict(types=len(observed),target_components=len(targets),target_type_cap=21,seconds=times,
                forecast_seconds=max(times)*33)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1589.py')))
    start = time.monotonic()
    try:
        checks = qualify() | dict(volume=volume_check())
        joint,rows,split,folds = prior.fixture()
        raw = b''.join(encode(r) for r in rows)
        save = prior.evaluate(joint,raw,split,folds,False,lambda:None,lambda row:None,True)
        p = folder+'/graph.json.gz'
        q = folder+'/records.jsonl.gz'
        base.write(p,save,True)
        with (ROOT/q).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        for audit in (False,True):
            result = evaluate(read_archive(p,base.sha(p),False),read_archive(q,base.sha(q),True),split,folds,audit,
                              lambda:None,lambda row:None,True)
            assert result['original_over_budget_groups']==8 and len(result['groups'])==9
            assert result['relaxed_over_budget_groups']<=result['literal_only_over_budget_groups']
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        try:
            prepare(save,raw,split | {'f20':dict(split='validation',pages=['f20r'])},folds,False,lambda:None,True)
        except AssertionError:
            pass
        else:
            raise AssertionError('protected role accepted')
        checks.update(actual_two_compressed_formats=True,immutable_graph_and_anchors_reconciled=True,
                      role_barrier_and_saved_audit=True,maximum_owned_delta=receipt['maximum_audit_delta'],
                      owned_outcome=result['outcome'],seconds=time.monotonic()-start)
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
    for path in (REG,PROTOCOL,'tools/E1589.py','src/statistics/edit_bridge_contact.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    allowed = SOURCES[phase]
    closure = base.load('data/metadata/E1588_closure.json')
    assert closure['audit']=='EXACT_PASS' and closure['artifacts'][SAVED]==SAVED_SHA
    with (ROOT/OUT/f'{phase}_started.json').open('x',encoding='utf8') as stream:
        stream.write(encode(dict(freeze_commit=freeze,sources=allowed,role='TRAIN_ONLY')).decode())
    start = time.monotonic()
    peak,consumed = 0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start<240,'TIME_CAP'
        peak = max(peak,prior.prior.working_set())
        assert peak<512*1024**2,'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            inputs = []
            for path,digest in allowed.items():
                budget()
                consumed.append(path)
                journal.write(encode(dict(path=path,sha256=digest)).decode())
                journal.flush()
                inputs.append(read_archive(path,digest,path==prior.CONVERTED))

            def checkpoint(row):
                progress.write(encode(row).decode())
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(*inputs,base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],
                              audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                              consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
