"""Require complete original managed and console receipts plus full actor/anchor identity."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
from tools.E1105_candidate_B import check
verify()
for tag in ('registration','runtime','qualification','extra_qualification','freeze','launch','authorize','capture_managed','actual'):
    guard('OP_E1105_'+tag+'_v1')
prep=read(BASE+'/run/preparation.json');assert prep['creator_pid']==guard('OP_E1105_actual_v1')['worker_pid']
for kind in ('managed','console'):
    r=read(BASE+'/capture/'+kind+'/receipt.json');assert r['status']=='COMPLETE_ORIGINAL_RETAINED'
    assert sha(BASE+'/capture/'+kind+'/original_typed_return.json')==r['original_SHA256']
t=read(BASE+'/capture/console/display_terminal.json');assert t['exit_code']==0 and t['complete_exact_output_received'] is True
raw=local(BASE+'/run/display.bin').read_bytes()
original=local(BASE+'/capture/console/original_typed_return.json').read_bytes()
exact_return(strict(original),raw);whole_return(original,raw)
e=read(BASE+'/raw/envelope.json');assert encode_A(e['return_value'])==encode_A(read(BASE+'/capture/managed/original_typed_return.json'))
assert render(encode_A(e['return_value']))==render(encode_B(e['return_value']))==raw
pair=read(BASE+'/run/pair.json')
for role,item in zip(('A','B'),pair['actors']):
    r=item['record'];t=item['terminal']
    assert t['returncode']==0 and not t['timeout'] and t['child_ended'] is True
    assert r['pid']==t['pid'] and r['parent_pid']==t['parent_pid']==prep['creator_pid'] and r['role']==role
    assert strict(local(t['stdout']).read_bytes())==r and sha(t['stdout'])==t['stdout_SHA256'] and sha(t['stderr'])==t['stderr_SHA256']
    assert r['input_SHA256']==sha(BASE+'/raw/envelope.json') and r['value']['view'].encode()==raw
a=read(BASE+'/assessment.json');window=raw.decode('ascii')
primary=candidate_check(a,window);assert check(a,window) is primary
if envelope(e):assert primary is None and a['usable'] is False
pins=dict(read(FREEZE)['bindings']);pins[FREEZE]=sha(FREEZE)
for folder in ('raw','capture/managed','capture/console','run'):
    for p in local(BASE+'/'+folder).rglob('*'):
        if p.is_file():pins[p.relative_to(R).as_posix()]=sha(p.relative_to(R).as_posix())
for p in [BASE+'/assessment.json','tools/final_E1105_OP.py','data/metadata/E1105_qualification_v1.json']:
    pins[p]=sha(p)
write(BASE+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1='COMPLETE_PRIMARY_REGISTRY_LOCATOR_WINDOW',
      prediction_pass=primary,assessment=a,bindings=pins,creator_pid=os.getpid(),all_owned_children_ended=True,
      managed_calls=1,source_followups=0,semantic_observers=1,independent_semantic_verification=False,
      candidate_only=True,no_native_or_record_document_admission=True))
print('E1105 complete original/whole-value/terminal/anchor audit; candidate-only primary',primary)
