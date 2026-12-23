"""Transport the literal duration diagnostic within the exact standing grant."""

from hashlib import sha256
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1614 as adapter, E1621 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode = adapter.base,adapter.encode
scope = adapter.scope
OUT = 'results/E1625'
REG = 'data/metadata/E1625_registration.json'
AUTH = 'data/metadata/E1625_standing_authority_application.json'
PROTOCOL = 'experiments/E1625_RUN_DURATION_VAL_PROTOCOL.md'
TAG = adapter.TAG


def evaluate(read,grant,split,audit,budget,checkpoint,owned=False,limits=((200,12),(120,10))):
    observations,identity,line_maps = {},{},{}
    for v in adapter.VIEWS:
        source = scope.val_path(v)
        lines = adapter.ledger(read(source),grant,split,audit)
        current,rows,words_count = {},[],0
        for r in lines:
            budget()
            ident = {k:r[k] for k in ('locus','page','group','source_index','analysis_role')}
            assert ident['analysis_role']=='validation'
            words = r['tail'].split(' ')
            words_count += len(words)
            assert r['locus'] not in current
            current[r['locus']] = (tuple(words),ident)
            rows.append(ident | dict(words=len(words),tail_sha256=sha256(encode(words)).hexdigest()))
        if not owned:
            expected_lines,expected_words,_,expected_groups = adapter.EXPECTED[v]
            assert (len(lines),words_count,len({r['group'] for r in lines}))==(expected_lines,expected_words,expected_groups)
        line_maps[v],identity[v] = current,rows
        runs = []
        for locus,(words,ident) in sorted(current.items()):
            budget()
            for i,w in enumerate(words,1):
                if not re.fullmatch(r'[a-z]+',w):
                    continue
                for s,start,n in prior.word_runs(w,audit):
                    runs.append({k:ident[k] for k in ('locus','page','group')} |
                                dict(position=i,word_sha256=prior.edits.word_hash(w),glyph=s,start=start,count=n))
        observations[v] = runs
        checkpoint(dict(stage='AUTHORIZED_LEDGER_PROJECTED',view=v,lines=len(lines),words=words_count,runs=len(runs)))
    a,b = (line_maps[v] for v in adapter.VIEWS)
    shared,discordant = [],[]
    for locus in sorted(a.keys() & b.keys()):
        assert all(a[locus][1][k]==b[locus][1][k] for k in ('group','page','locus'))
        (shared if a[locus][0]==b[locus][0] else discordant).append(locus)
    matching = set(shared)
    left,right = ([r for r in observations[v] if r['locus'] in matching] for v in adapter.VIEWS)
    assert left==right
    observations['EXACT_SHARED'] = left
    cells = {}
    for i,v in enumerate(prior.CHANNELS):
        cells[v] = {}
        for j,glyph in enumerate(prior.SIGNS):
            groups = prior.count_groups(observations[v],glyph)
            n,g = sum(sum(c.values()) for c in groups.values()),len(groups)
            n0,g0 = limits[v=='EXACT_SHARED']
            r = dict(groups=groups,support=dict(runs=n,groups=g,passes=n>=n0 and g>=g0))
            if r['support']['passes']:
                r['analysis'] = prior.analyze(groups,1625000+10*i+j,audit)
            cells[v][glyph] = r
    decisions = {}
    for glyph in prior.SIGNS:
        checks = [d[glyph] for d in cells.values()]
        decisions[glyph] = ('UNASSESSABLE_VAL_RUN_SUPPORT' if not all(x['support']['passes'] for x in checks) else
                            'TRANSPORTED_STATIONARY_RUN_OBSTRUCTION' if all(x['analysis']['obstruction'] for x in checks)
                            else 'NO_JOINT_VAL_RUN_OBSTRUCTION')
    checkpoint(dict(stage='DURATION_TRANSPORT_COMPLETE',role=TAG,decisions=decisions))
    return dict(outcome='VAL_RUN_DURATION_DECISIONS',role=TAG,decisions=decisions,cells=cells,
                identities=identity,runs=observations,exact_shared_loci=shared,discordant_common_loci=discordant,
                single_view={adapter.VIEWS[0]:sorted(a.keys()-b.keys()),adapter.VIEWS[1]:sorted(b.keys()-a.keys())})


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(protected_payload_reads=0))
    try:
        adapter.qualify_scope()
        group,page = 'ownedval','f8r'
        grant = dict(groups=[group],pages=[page])
        split = {group:dict(split='validation',pages=[page])}
        paths = {}
        items = [dict(source_index=1,locus=page+'.1',index=i,page=page,group=group,base=list(w),
                      role='UNUSED',q=False,y='UNUSED',excluded=False,analysis_role='validation')
                 for i,w in enumerate(('aiin','aiin','ee','e'),1)]
        data = b''.join((json.dumps(item,separators=(',',':'))+'\n').encode() for item in items)
        for v in adapter.VIEWS:
            paths[scope.val_path(v)] = f'{folder}/{v}.jsonl.gz'
            with (ROOT/paths[scope.val_path(v)]).open('xb') as stream:
                stream.write(gzip.compress(data,mtime=0))
        noop = lambda *args:None
        get = lambda p:scope.transport.read_once(paths[p],base.sha(paths[p]))
        for audit in (False,True):
            r = evaluate(get,grant,split,audit,noop,noop,True,((1,1),(1,1)))
            assert r['role']==TAG and r['decisions']['i']=='TRANSPORTED_STATIONARY_RUN_OBSTRUCTION'
            assert r['decisions']['e']=='TRANSPORTED_STATIONARY_RUN_OBSTRUCTION'
            assert len(r['exact_shared_loci'])==1
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
            wrong = data.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":[',b'"base":INVALID[',1)
            try:
                adapter.ledger(wrong,grant,split,audit)
            except (ValueError,AssertionError) as error:
                assert not isinstance(error,json.JSONDecodeError)
            else:
                raise AssertionError('outside spelling decoded')
        r = evaluate(get,grant,split,False,noop,noop,True)
        assert set(r['decisions'].values())=={'UNASSESSABLE_VAL_RUN_SUPPORT'}
        checks = dict(status='PASS',protected_payload_reads=0,exact_standing_scope=True,role_before_spelling=True,
                      both_signs_and_exact_shared=True,support_refusal=True,actual_gzip_ledger=True,
                      complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),protected_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert auth['question_item_id']==grant['question_item_id']
    assert auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha('tools/E1625.py')
    assert not set(reg['bindings']).intersection(grant['sources'])
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,PROTOCOL,'tools/E1625.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    allowed = grant['sources']
    split = base.load(scope.SPLIT)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=allowed,role=TAG))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(encode(dict(path=p,sha256=allowed[p],role=TAG)))
                journal.flush()
                consumed.append(p)
                return scope.transport.read_once(p,allowed[p])

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(read,grant,split,audit,budget,checkpoint)
        budget()
        assert set(consumed)==set(allowed)
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
