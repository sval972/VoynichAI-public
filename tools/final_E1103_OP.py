"""Require original whole receipts, completed actors, guards and unchanged owned inputs."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_transport import *
freeze=freeze_check();guard('OP_E1103_actual_preparation_v1')
receipts=[]
for flow in FLOWS[:3]:
    root=BASE+'/actual/transport/'+flow
    receipt=read(root+'/receipt.json')
    assert receipt['status']=='COMPLETE_EXACT_WHOLE_RECEIPT' and receipt['validators_agree'] is True
    original=local(root+'/original_typed_return.json').read_bytes()
    expected=local(BASE+'/actual/prepared/'+flow+'.display.bin').read_bytes()
    exact_return(strict(original),expected);second.whole_return(original,expected)
    assert sha(root+'/original_typed_return.json')==receipt['original_SHA256']
    assert receipt['display_SHA256']==hashlib.sha256(expected).hexdigest()
    assert read(root+'/once_display_intent.json')['whole'] is True
    # Completed real-tool receipt for the once-display command is stored separately by controller.
    terminal=read(root+'/display_command_terminal.json')
    assert terminal['exit_code']==0 and terminal['complete_exact_output_received'] is True
    receipts.append(receipt)
overflow=read(BASE+'/actual/prepared/PAYLOAD_OVERFLOW_REFUSAL.json')
assert overflow['writer_callbacks']==0 and overflow['status']=='REFUSED_WHOLE_OVERFLOW'
for name in ('canonical','blank'):
    pair=read(BASE+'/actual/'+name+'_pair.json');records=[]
    for a in pair['actors']:
        t=a['terminal'];r=a['record']
        assert t['returncode']==0 and not t['timeout'] and t['child_ended'] is True
        assert r['pid']==t['pid'] and r['parent_pid']==t['parent_pid']
        assert sha(t['stdout'])==t['stdout_SHA256'] and sha(t['stderr'])==t['stderr_SHA256']
        assert strict(local(t['stdout']).read_bytes())==r
        records.append(r)
    raw=validate_pair(records,name)
    assert raw==local(BASE+'/actual/prepared/'+('CANONICAL_PAIR' if name=='canonical' else 'BLANK_PAIR')+'.payload.bin').read_bytes()
for p,h in read('data/metadata/E1103_owned_fixture_manifest_v1.json')['inputs'].items():assert sha(p)==h
bindings=dict(freeze['bindings'])
for folder in ('actual','context_capture','authoring','bootstrap'):
    for path in local(BASE+'/'+folder).rglob('*'):
        if path.is_file():bindings[path.relative_to(R).as_posix()]=sha(path.relative_to(R).as_posix())
bindings['data/metadata/E1103_code_freeze.json']=sha('data/metadata/E1103_code_freeze.json')
write(BASE+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1='COMPLETE_OWNED_PDF_AND_TOOL_CONTRACT',
      prediction_pass=True,all_owned_children_ended=True,bindings=bindings,
      complete_original_receipts=len(receipts),actual_source_budget=0,creator_pid=os.getpid(),
      reader_witnesses_preserved_separately=True,not_external_semantic_verification=True))
print('E1103 final owned contract True; three complete original tool receipts; external source budget0.')
