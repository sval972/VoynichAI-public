from pathlib import Path
import sys,copy,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E844_io import owned,WORKER,decode
from tools.OP008_policy_A import plan as A
from tools.OP008_policy_B import plan as B
reg=read('data/metadata/OP008_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
paths=['tools/OP008_policy_A.py','tools/OP008_policy_B.py','tools/OP008_close_owned_v2.py','tools/qualify_OP008_v2.py']
for p in paths:ast.parse((R/p).read_bytes().decode())
write('data/metadata/OP008_code_freeze_v2.json',dict(utc=now(),before_owned_execution=True,bindings={p:sha(p)for p in paths},preregistration_SHA256=sha('data/metadata/OP008_preregistration.json')))
root='results/OP008/v1/qualification_v2';(R/root).mkdir(parents=True,exist_ok=False)
text='Owned document boundary.';notes=dict(source_SHA256=hashlib.sha256(text.encode()).hexdigest(),claims=[],observations=['Owned source.'],inferences=[],unknowns=['No semantic claim.'],public_native_example_or_membership_unclear=False,explicit_missing_record_explanation_supported=None,document_boundary_rule_visible=False,output_identifier_rule_visible=False)
base=dict(P0='PASS_SCOPED_PROVENANCE',prediction_pass=None,document_tail=None,reading_status='COMPLETE_WINDOW',notes_present=False)
cases=[]
def test(name,d,want=None,bad=False,note=notes):
 values=[]
 for fn in [A,B]:
  try:values.append(fn(copy.deepcopy(d),lambda:copy.deepcopy(note)))
  except(ValueError,TypeError,KeyError,UnicodeError):values.append(None)
 assert values[0]==values[1],name
 if bad:assert values[0]is None,name
 else:assert values[0]['kind']==want,name
 cases.append(dict(name=name,expected='REFUSED'if bad else want))
test('no source',base,'COMPLETE_SOURCE_NONPASS_NO_DOCUMENT')
empty=dict(base,prediction_pass=False,document_tail='');positive=dict(base,prediction_pass=True,document_tail=text,notes_present=True)
mp=dict(base,P0='PARTIAL_REQUIRED_METADATA_ACTOR');rp=dict(base,reading_status='TRUNCATED')
for name,d,want in [('empty',empty,'COMPLETE_EMPTY_DOCUMENT_NONPASS'),('nonempty',positive,'COMPLETE_DOCUMENTARY_TAIL_ONLY'),('metadata partial',mp,'PRESERVE_ORIGINAL_METADATA_PARTIAL'),('reading partial',rp,'PRESERVE_ORIGINAL_READING_PARTIAL'),('actor disagreement',dict(mp,P0='NOT_READY_ACTOR_DISAGREEMENT'),'PRESERVE_ORIGINAL_METADATA_PARTIAL')]:test(name,d,want)
for name,d in [('missing field',{k:v for k,v in base.items()if k!='P0'}),('extra field',dict(base,extra=True)),('bad P0',dict(base,P0='UNKNOWN')),('bad reading',dict(base,reading_status='ASSUMED')),('bool status',dict(base,reading_status=True)),('int predicate',dict(base,prediction_pass=0)),('int notes',dict(base,notes_present=0)),('no source false',dict(base,prediction_pass=False)),('no source true',dict(base,prediction_pass=True)),('no source notes',dict(base,notes_present=True)),('empty None',dict(empty,prediction_pass=None)),('empty True',dict(empty,prediction_pass=True)),('empty notes',dict(empty,notes_present=True)),('nonempty None',dict(positive,prediction_pass=None)),('nonempty False',dict(positive,prediction_pass=False)),('nonempty missingnotes',dict(positive,notes_present=False)),('long tail',dict(positive,document_tail='x'*4097)),('surrogate',dict(positive,document_tail='\ud800')),('partial ready',dict(mp,prediction_pass=True)),('partial text',dict(mp,document_tail=text)),('partial notes',dict(mp,notes_present=True)),('unread notes',dict(positive,reading_status='PARTIAL'))]:test(name,d,bad=True)
badnotes=copy.deepcopy(notes);badnotes['source_SHA256']='0'*64;test('mismatched note text',positive,bad=True,note=badnotes)
skips=[]
def denied_notes():raise AssertionError('Notes loader must not run')
for name,d in [('none',base),('empty',empty),('metadata partial',mp),('reading partial',rp)]:
 assert A(d,denied_notes)==B(d,denied_notes);skips.append(name)
flows=[]
for name,d in [('none',base),('empty',empty),('positive',positive),('metadata_partial',mp),('reading_partial',rp)]:
 folder=root+'/'+name;(R/folder).mkdir();src=folder+'/descriptor.json';write(src,d)
 if d['notes_present']:write(folder+'/notes.json',notes)
 write(folder+'/owned_reading_intent.json',dict(descriptor_SHA256=sha(src),OWNED_SYNTHETIC_NOT_REAL_HUMAN_TOOL_RECEIPT=True));write(folder+'/owned_reading_receipt.json',dict(status=d['reading_status'],intent_SHA256=sha(folder+'/owned_reading_intent.json'),OWNED_SYNTHETIC_NOT_REAL_HUMAN_TOOL_RECEIPT=True))
 before={p.relative_to(R).as_posix():sha(p.relative_to(R))for p in(R/folder).iterdir()if p.is_file()};plans=[]
 for role in ['A','B']:
  dest=folder+'/closed_'+role;stem=folder+'/worker_'+role;t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/OP008_close_owned_v2.py',role,src,dest],stem,10);write(stem+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];plan=read(dest+'/plan.json');plans.append(plan)
  owner=read(dest+'/terminal_owner.json');assert owner['pid']==t['child_pid']and owner['parent_pid']==t['parent_pid']
  normal=plan['normal_outputs_permitted'];assert(R/(dest+'/report.md')).exists()is normal and(R/(dest+'/outcome.json')).exists()is normal
  assert(R/(dest+'/partial_report.md')).exists()is(not normal)and(R/(dest+'/partial_outcome.json')).exists()is(not normal)
  assert read(dest+'/exposure.json')['notes_loader_calls']==(1 if name=='positive'else 0)
 for p,h in before.items():assert sha(p)==h,p
 assert plans[0]==plans[1];flows.append(name)
faults=[]
for role in ['A','B']:
 for kind,code,limit in [('failure','raise SystemExit(7)',10),('missing','pass',10),('deadline','import time;time.sleep(5)',.1)]:
  stem=root+'/fault_'+role+'_'+kind;t=owned([WORKER,'-I','-S','-B','-c',code],stem,limit);write(stem+'_terminal.json',t);assert t['child_ended']and t['timeout']==(kind=='deadline')and(t['returncode']==0 if kind=='missing'else t['returncode']!=0);faults.append(role+'_'+kind)
badflows=[]
for name,d,raw in [('missing_notes',positive,None),('malformed_json',base,b'{"P0":1,"P0":2}'),('preexisting_output',base,None),('wrong_receipt_status',base,None),('wrong_intent_hash',base,None),('missing_receipt',base,None)]:
 folder=root+'/refused_'+name;(R/folder).mkdir();src=folder+'/descriptor.json';dest=folder+'/closed'
 if raw is None:write(src,d)
 else:(R/src).open('xb').write(raw)
 write(folder+'/owned_reading_intent.json',dict(descriptor_SHA256=sha(src),OWNED_SYNTHETIC_NOT_REAL_HUMAN_TOOL_RECEIPT=True))
 if name!='missing_receipt':write(folder+'/owned_reading_receipt.json',dict(status='TRUNCATED'if name=='wrong_receipt_status'else d['reading_status'],intent_SHA256='0'*64 if name=='wrong_intent_hash'else sha(folder+'/owned_reading_intent.json'),OWNED_SYNTHETIC_NOT_REAL_HUMAN_TOOL_RECEIPT=True))
 if name=='preexisting_output':(R/dest).mkdir();write(dest+'/marker.json',dict(owned=True));marker=sha(dest+'/marker.json')
 before=sha(src);t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/OP008_close_owned_v2.py','A',src,dest],folder+'/worker',10);write(folder+'/worker_terminal.json',t);assert t['returncode']!=0 and t['child_ended']and sha(src)==before
 if name=='preexisting_output':assert sha(dest+'/marker.json')==marker and len(list((R/dest).iterdir()))==1
 else:assert not(R/dest).exists()
 badflows.append(name)
for p,h in read('data/metadata/OP008_code_freeze_v2.json')['bindings'].items():assert sha(p)==h,p
for p,h in reg['bindings'].items():assert sha(p)==h,p
for p,h in read('data/metadata/OP008_code_freeze.json')['bindings'].items():assert sha(p)==h,p
old=read('data/metadata/E983_process_partial.json');assert all(not(R/p).exists()for p in old['original_missing_paths'])
write('results/OP008/v1/qualification_v2.json',dict(utc=now(),status='PASS',descriptor_cases=cases,notes_access_denied_controls=skips,real_owned_closure_flows=flows,refused_entry_flows=badflows,ended_fault_children=faults,all_owned_children_ended=True,input_hashes_unchanged=True,E983_original_absences_preserved=True,no_source_native_holdout_network_or_actual_human_reading=True,not_full_live_acquisition_pipeline_qualification=True))
print('OP008 prospective source-none/empty/positive/partial closure paths qualified; E983 originals untouched.')
