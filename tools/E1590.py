"""One unseen spelling under the original two fixed grouping rules."""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import consistent_edit_bridge as model, edit_bridge_contact as contact
from tools import E1589 as prior
from tools.E1580 import finalize
from tools.consistent_edit_bridge_checks import methods,qualify,snapshot

base,archive,encode = prior.base,prior.archive,prior.encode
OUT = 'results/E1590'
REG = 'data/metadata/E1590_registration.json'
PROTOCOL = 'experiments/E1590_CONSISTENT_BRIDGE_PROTOCOL.md'
BRIDGE = 'results/E1589/producer.json.gz'
BRIDGE_SHA = '1e8fa6c2092e3af21bdf078be08a4e06dd73d87a835ccc92ad6211e615119401'
RULES = 'results/E1570/rule_validation/producer_rules.json'
RULES_SHA = '75e483c6a1654a84d3d385cb4737d34c405ea641c3617b96d22446036e0bf0e8'
SOURCES = {p:files | {BRIDGE:BRIDGE_SHA,RULES:RULES_SHA} for p,files in prior.SOURCES.items()}


def load(path,digest,kind):
    if kind=='RULES':
        raw = (ROOT/path).read_bytes()
        assert len(raw)<1024**2 and sha256(raw).hexdigest()==digest
        return json.loads(raw)
    if kind=='BRIDGE':
        return json.loads(archive.read_once(path,digest,cap=1024**2))
    return prior.read_archive(path,digest,kind=='CONVERTED')


def verify_rules(bundle,forms,audit,budget,owned):
    assert bundle['format']=='frozen-canonical-group-count-rules-v1'
    assert bundle['no_query_fit'] and bundle['no_protected_source'] and bundle['word_tokenization_unchanged']
    decoders,alphabets,compute = methods(bundle['maps'],audit)
    if not owned:
        assert list(map(len,alphabets))==[45,55]
    cached = lru_cache(maxsize=100_000)(compute)
    recorded_literal = forms[prior.CHANNELS[0]]
    counts = {}
    for i,name in enumerate(prior.CHANNELS[1:]):
        for seq,component in forms[name].items():
            budget()
            word = decoders[i](seq)
            assert recorded_literal[tuple(word)]==component and cached(word,i)==seq
        counts[name] = len(forms[name])
    return decoders,alphabets,cached,counts


def assess(forms,components,original,previous,bundle,audit,budget,checkpoint,owned=False):
    decoders,alphabets,mapper,counts = verify_rules(bundle,forms,audit,budget,owned)
    checkpoint(dict(stage='ORIGINAL_RULES_VERIFIED',canonical_types=counts))
    indexes = [contact.ContactIndex(forms[k],audit) for k in prior.CHANNELS]
    groups = {}
    for g,(all_exclusive,corroborated) in sorted(original.items()):
        budget()
        older = previous['groups'][g]
        assert older['original']==corroborated
        if corroborated<2:
            assert not older['assessed']
            groups[g] = dict(assessed=False,original=corroborated)
            continue
        exclusive = {i for i,row in enumerate(components) if row['unique_group']==g}
        assert len(exclusive)==all_exclusive and older['assessed']
        targets = {i for i in exclusive if components[i]['corroborated_words']}
        assert len(targets)==corroborated and sorted(targets)==older['targets']
        grounded = set(range(len(components)))-exclusive
        result = model.solve(indexes,targets,grounded,decoders,alphabets,mapper,budget)
        left = older['relaxed']['remaining']
        right = older['literal_only']['remaining']
        assert left<=result['remaining']<=right
        if result['word'] is not None:
            literal = tuple(result['word'])
            assert literal not in indexes[0].observed and set(result['hit'])<=targets
            if contact.UNSEEN in literal:
                assert literal.count(contact.UNSEEN)==1 and result['channel_components'][1:]==[[],[]]
            else:
                result['canonical_sequences'] = [mapper(''.join(literal),i) for i in (0,1)]
        groups[g] = dict(assessed=True,original=corroborated,relaxed_remaining=left,
                         literal_only_remaining=right,consistent=result)
        checkpoint(dict(stage='GROUP_CONSISTENT_BRIDGE_COMPLETE',group=g,original=corroborated,
                        relaxed=left,literal_only=right,consistent=result['remaining'],candidates=result['candidates']))
    remains = sum(row['assessed'] and row['consistent']['remaining']>=2 for row in groups.values())
    assert previous['relaxed_over_budget_groups']<=remains<=previous['literal_only_over_budget_groups']
    status = 'ONE_SEED_BOUND_SURVIVES_CONSISTENT_BRIDGE' if remains>=8 else 'CONSISTENT_BRIDGE_SENSITIVE'
    return dict(outcome=status,consistent_over_budget_groups=remains,groups=groups,
                prior_over_budget_groups=dict(original=previous['original_over_budget_groups'],
                                              relaxed=previous['relaxed_over_budget_groups'],
                                              literal_only=previous['literal_only_over_budget_groups']),
                canonical_recorded_types_verified=counts)


def evaluate(graph,raw,previous,bundle,split,folds,audit,budget,checkpoint,owned=False):
    assert previous['outcome']=='ONE_BRIDGE_SENSITIVE'
    forms,components = prior.prepare(graph,raw,split,folds,audit,budget,owned)
    original = graph['optimistic']['group_seed_counts']
    assert set(original)==set(previous['groups'])
    if not owned:
        assert len(original)==45 and len(components)==501 and graph['groups_requiring_two']==11
        assert (previous['original_over_budget_groups'],previous['literal_only_over_budget_groups'],
                previous['relaxed_over_budget_groups'])==(11,8,3)
    return assess(forms,components,original,previous,bundle,audit,budget,checkpoint,owned)


def volume_check(bundle):
    decoders,alphabets,encoder = methods(bundle['maps'],True)
    words = ['a'*(i%11+2)+a+b+c+d for i,a in enumerate('abcdefg') for b in 'abcdefg' for c in 'abcdefg' for d in 'abcdefg']
    targets = set(range(7))
    literals = {tuple(w):{i//3 if i<21 else 7} for i,w in enumerate(words)}
    maps = [literals] + [{encoder(''.join(w),i):groups for w,groups in literals.items()} for i in range(2)]
    indexes = [contact.ContactIndex(channel,True) for channel in maps]
    start = time.monotonic()
    r = model.solve(indexes,targets,{7},decoders,alphabets,lru_cache(maxsize=50_000)(encoder))
    seconds = time.monotonic()-start
    assert r['candidates']>500 and 11*seconds<120
    return dict(owned_types=len(words),target_types=21,candidates=r['candidates'],seconds=seconds,
                projected_seconds=11*seconds)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1590.py')))
    start = time.monotonic()
    try:
        checks = qualify()
        joint,rows,split,folds = prior.prior.fixture()
        raw = b''.join(encode(r) for r in rows)
        graph = prior.prior.evaluate(joint,raw,split,folds,False,lambda:None,lambda row:None,True)
        previous = prior.evaluate(graph,raw,split,folds,False,lambda:None,lambda row:None,True)
        bundle = dict(format='frozen-canonical-group-count-rules-v1',maps=snapshot('abcdefg'),
                      no_query_fit=True,no_protected_source=True,word_tokenization_unchanged=True)
        paths = [folder+'/graph.json.gz',folder+'/records.jsonl.gz',folder+'/previous.json.gz',folder+'/rules.json']
        base.write(paths[0],graph,True)
        with (ROOT/paths[1]).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        base.write(paths[2],previous,True)
        base.write(paths[3],bundle)
        kinds = ('GRAPH','CONVERTED','BRIDGE','RULES')
        digests = [base.sha(p) for p in paths]
        for audit in (False,True):
            result = evaluate(*(load(p,h,k) for p,h,k in zip(paths,digests,kinds,strict=True)),split,folds,audit,
                              lambda:None,lambda row:None,True)
            assert result['outcome']=='ONE_SEED_BOUND_SURVIVES_CONSISTENT_BRIDGE'
            assert result['prior_over_budget_groups']['relaxed']<result['consistent_over_budget_groups']==8
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        checks.update(actual_gzip_jsonl_and_plain_adapters=True,exact_paired_intake_and_bounds=True,
                      physical_vs_relaxed_decision_control=True,maximum_owned_delta=receipt['maximum_audit_delta'],
                      volume=volume_check(bundle),seconds=time.monotonic()-start)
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
    for path in (REG,PROTOCOL,'tools/E1590.py','src/statistics/consistent_edit_bridge.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    allowed = SOURCES[phase]
    assert base.load('data/metadata/E1588_closure.json')['artifacts'][prior.SAVED]==prior.SAVED_SHA
    assert base.load('data/metadata/E1589_closure.json')['artifacts'][BRIDGE]==BRIDGE_SHA
    assert base.load('data/metadata/E1570_rule_closure.json')['canonical_bundle_sha256']==RULES_SHA
    with (ROOT/OUT/f'{phase}_started.json').open('x',encoding='utf8') as stream:
        stream.write(encode(dict(freeze_commit=freeze,sources=allowed,role='TRAIN_AND_OWNED_RULES')).decode())
    start = time.monotonic()
    peak,consumed = 0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start<240,'TIME_CAP'
        peak = max(peak,prior.prior.prior.working_set())
        assert peak<768*1024**2,'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            inputs = []
            for (path,digest),kind in zip(allowed.items(),('GRAPH','CONVERTED','BRIDGE','RULES'),strict=True):
                budget()
                consumed.append(path)
                journal.write(encode(dict(path=path,sha256=digest)).decode())
                journal.flush()
                inputs.append(load(path,digest,kind))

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
