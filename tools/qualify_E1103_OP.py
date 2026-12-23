"""Fixed pre-freeze owned correctness tests, actual actors and transport boundary controls."""
from pathlib import Path
import sys, copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_operations import *
from unittest.mock import patch
guard('OP_E1103_contexts_v1');controller_gate()
root=BASE+'/qualification/v1';local(root).mkdir(parents=True,exist_ok=False)
ledger=[]
def passed(name,detail):ledger.append(dict(name=name,passed=True,detail=detail))
def refuses(fn):
    try:fn()
    except (AssertionError,ValueError,TypeError,KeyError,UnicodeError):return True
    raise AssertionError('expected whole refusal')

before={p:sha(p) for p in INPUTS.values()}
for name in ('canonical','blank'):
    raw=prepare_pair(root,name)
    assert len(display(raw))<=17408
    passed(name+'_exact_pair',dict(payload_bytes=len(raw),payload_SHA256=hashlib.sha256(raw).hexdigest()))
for role in ROLES:
    for name in ('encrypted','corrupt'):
        a=actor(root,name+'_'+role,role,name);r=a['record']
        assert a['terminal']['returncode']==0 and not a['terminal']['timeout']
        assert r['status']=='REFUSED' and r['text'] is None
        assert r['counters']==dict(context_complete=True,document_callbacks=1,text_callbacks=0)
        passed(name+'_'+role,r)
    for action in ('raise','missing','sleep'):
        a=actor(root,action+'_'+role,role,'canonical',action)
        if action=='raise':
            assert a['terminal']['returncode']==0 and a['record']['status']=='REFUSED'
            assert a['record']['counters']['document_callbacks']==0
        elif action=='missing':assert a['terminal']['returncode']==0 and a['record'] is None
        else:assert a['terminal']['timeout'] and a['record'] is None
        assert a['terminal']['child_ended']
        passed(action+'_'+role,a)
    a=actor(root,'wrong_runtime_'+role,role,'canonical',runtime=read(SPEC)['controller'])
    assert a['record']['status']=='REFUSED' and a['record']['counters']['document_callbacks']==0
    passed('wrong_runtime_'+role,a)
    for i,path in enumerate(['data/raw/external_documentation/E1085/retained_entity.bin',
                              'results/E1092/private_CANARY_DO_NOT_OPEN',
                              'envs/E1056_pdf2/Scripts/pymupdf.exe',
                              '../output/pdf/E1103_owned_v1/canonical.pdf',
                              'OUTPUT/pdf/E1103_owned_v1/canonical.pdf']):
        a=actor(root,'forbidden_'+role+'_'+str(i),role,path)
        assert a['record']['status']=='REFUSED'
        assert a['record']['counters']==dict(context_complete=False,document_callbacks=0,text_callbacks=0)
        passed('lexical_'+role+'_'+str(i),a)
    a=actor(root,'wrong_capsule_'+role,role,'canonical',capsule=read(INDEX)['controller']['path'])
    assert a['record']['counters']==dict(context_complete=False,document_callbacks=0,text_callbacks=0)
    passed('wrong_capsule_'+role,a)

# Instrumented seam tests deliberately change selected bookkeeping in memory;
# originals on disk remain immutable. Actual workers above test wrong contexts.
import tools.E1103_pipeline as core
req=dict(mode='OWNED_SIMULATION',role='pypdf',input=INPUTS['canonical'],action='normal',
         capsule=read(INDEX)['readers']['pypdf']['path'])
original_read=core.read; original_sha=core.sha
for mutation in ('drop','change'):
    entry=read(INDEX)['readers']['pypdf'];cap=read(entry['path']);bad=copy.deepcopy(cap)
    key=next(iter(bad['files']))
    if mutation=='drop':bad['files'].pop(key)
    else:bad['files'][key]='0'*64
    # Full altered serialization has a different trusted digest, so refusal precedes import.
    altered=ascii_json(bad)
    def changed_sha(p):return hashlib.sha256(altered).hexdigest() if p==entry['path'] else original_sha(p)
    with patch.object(core,'sha',changed_sha),patch.object(core,'load_reader',side_effect=AssertionError('reader import forbidden')):
        r=core.witness(req)
    assert r['status']=='REFUSED' and r['counters']==dict(context_complete=False,document_callbacks=0,text_callbacks=0)
    passed('instrumented_capsule_'+mutation,dict(altered_serialization_SHA256=hashlib.sha256(altered).hexdigest(),
           zero_reader_imports=True,not_a_separate_process_or_external_attestation=True))
bad=copy.deepcopy(req);bad['mode']='REAL_SOURCE'
with patch.object(core,'read',side_effect=AssertionError('no bookkeeping read')),patch.object(core,'sha',side_effect=AssertionError('no hash')):
    r=core.witness(bad)
assert r['counters']==dict(context_complete=False,document_callbacks=0,text_callbacks=0)
passed('REAL_SOURCE_early_refusal',r)

left,right=exact_bound();raw=payload(left,right);assert len(raw)==16384
assert strict(raw)['witnesses']==dict(pypdf=left,mupdf=right)
refuses(lambda:payload(left,right+'x'));passed('exact_bound_and_plus_one',dict(bound=16384,overflow_writer_callbacks=0))
samples=[b'',b'ASCII\n',raw,b'quotes:" backslash:\\ CRLF\r\n']
transport_cases=0
for raw_value in samples:
    framed=display(payload(raw_value.decode('ascii'),'')) if len(raw_value)<100 else display(raw_value)
    obj=dict(exit_code=0,output=framed.decode('ascii'),wall_time_seconds=0.125,chunk_id='OWNED')
    original=ascii_json(obj)
    for step in (1,31,2048):
        parts=[dict(seq=i,total=0,hex=original[k:k+step].hex()) for i,k in enumerate(range(0,len(original),step))]
        for p in parts:p['total']=len(parts)
        assert fragment_check(parts,len(original))==second.assembled(parts,len(original))==original
        assert second.whole_return(original,framed)==obj and exact_return(strict(original),framed)
        failures=[parts[:-1],parts+parts[-1:]]
        if len(parts)>1:failures.append(list(reversed(parts)))
        for badparts in failures:
            refuses(lambda bp=badparts:fragment_check(bp,len(original)))
            refuses(lambda bp=badparts:second.assembled(bp,len(original)))
        mutated=copy.deepcopy(parts);mutated[0]['hex']='ff'+mutated[0]['hex'][2:]
        corrupted=fragment_check(mutated,len(original))
        assert corrupted!=original
        refuses(lambda:second.whole_return(corrupted,framed))
        transport_cases+=1
    for change in ('output','exit_code','session_id'):
        bad=copy.deepcopy(obj);bad[change]={'output':obj['output']+'x','exit_code':True,'session_id':9}[change]
        refuses(lambda:exact_return(bad,framed));refuses(lambda:second.whole_return(ascii_json(bad),framed))
passed('whole_return_and_fragments',dict(positive_matrix=transport_cases,corruptions='missing/duplicate/reversed/corrupt/output/exit_bool/session'))
from tools.E1103_transport import chunk,finish
expected=display(payload('OWNED transport LF\n CRLF\r\n quote\" slash\\ e\u0301 \U0001f642 \ue000','second'))
expected_path=root+'/transport_expected.bin'
with local(expected_path).open('xb') as handle:handle.write(expected)
original=ascii_json(dict(exit_code=0,output=expected.decode('ascii'),wall_time_seconds=0.5))
parts=[original[k:k+100] for k in range(0,len(original),100)]
for i,data in enumerate(parts):
    command=[read(SPEC)['controller'],'-I','-B','-X','utf8',str(R/'tools/E1103_transport_cli.py'),
             'chunk','qualification','CANONICAL_PAIR',str(i),str(len(parts)),str(len(original)),data.hex(),'OWNED_ONLY']
    t=run(root,'chunk_cli_'+str(i),command)
    assert t['returncode']==0 and not t['timeout']
    ack=strict(local(t['stdout']).read_bytes());assert ack==dict(seq=i,total=len(parts),hex=data.hex())
assert finish('qualification','CANONICAL_PAIR',len(original),expected_path)==strict(original)
refuses(lambda:chunk('qualification','CANONICAL_PAIR',0,len(parts),len(original),parts[0].hex()))
refuses(lambda:chunk('qualification','BLANK_PAIR',1,len(parts),len(original),parts[1].hex()))
chunk('qualification','BLANK_PAIR',0,len(parts),len(original),parts[0].hex())
refuses(lambda:finish('qualification','BLANK_PAIR',len(original),expected_path))
refuses(lambda:chunk('qualification','BLANK_PAIR',1,len(parts)+1,len(original),parts[1].hex()))
corrupted=ascii_json(dict(exit_code=0,output=expected.decode('ascii')+'x'))
chunk('qualification','PAYLOAD_EXACT_BOUND',0,1,len(corrupted),corrupted.hex())
refuses(lambda:finish('qualification','PAYLOAD_EXACT_BOUND',len(corrupted),expected_path))
assert not local(BASE+'/qualification/transport/PAYLOAD_EXACT_BOUND/receipt.json').exists()
passed('actual_transport_entry_qualification',dict(cli_children=len(parts),full_function_receipt=True,
       duplicate_reorder_missing_changed_total_and_corrupt_refused=True,not_backend_original_return_test=True))
assert {p:sha(p) for p in INPUTS.values()}==before
write('data/metadata/E1103_qualification_v1.json',dict(utc=now(),status='PASS_OWNED_PREFREEZE_ONLY',
      ledger=ledger,source_hashes_before_after=before,all_children_ended=True,actual_source_budget=0,
      reader_independence='TWO_LIBRARIES_SHARED_INPUT_SPEC_RUNTIME_AND_AUTHORED_VALIDATORS_NOT_EXTERNAL_SEMANTIC_REVIEW',
      no_actual_tool_route_test_yet=True))
print('E1103 owned pre-freeze qualification PASS;',len(ledger),'checks; actual source budget0.')
