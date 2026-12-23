from tools import E1010_io as io
from tools.E1010_view import render,document_view
def build(a,doc,phase):
 if type(phase)is not int or phase not in [0,1]:raise ValueError('exact reading phase')
 if phase==0:return render(a['projection'],a['P0'],a['P1']).encode('ascii'),False
 raw,contains=document_view(a['projection'],doc)
 if contains and(a['P0']!='PASS_SCOPED_PROVENANCE'or a['all16_full_member_files_identical']is not True or a['complete_member_manifests_identical']is not True or a['complete_document_artifacts_identical']is not True or a['full_document_admitted_for_single_reading']is not True):raise ValueError('complete byte/manifest/document agreement before source reading')
 if contains!=a['full_document_admitted_for_single_reading']:raise ValueError('source document admission equality')
 if not 0<len(raw)<=3072:raise ValueError('whole original reading bound')
 return raw,contains
def exact_return(value,raw):
 if type(value)is not dict or type(value.get('exit_code'))is not int or value['exit_code']!=0 or type(value.get('output'))is not str or value['output'].encode('ascii')!=raw or len(raw)>3072:raise ValueError('original whole tool return must exactly equal intended bytes; no rescue')
 return True
def prepare(phase):
 io.verify_inputs();io.guard('OP_E1010_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 if phase==1:io.guard('OP_E1010_reading0_return_v1');assert io.read(io.BASE+'/reading/0/return.json')['status']=='COMPLETE'
 doc=None
 if a['projection']is not None:
  assert a['complete_document_artifacts_identical']is True;doc=io.read(io.read(a['actors'][0]['result'])['document_file']['path'])
 raw,contains=build(a,doc,phase);root=io.BASE+'/reading/'+str(phase);io.local(root).mkdir(parents=True,exist_ok=False);path=root+'/common_ascii.txt';io.local(path).open('xb').write(raw)
 io.write(root+'/intent.json',dict(utc=io.now(),phase=phase,path=path,SHA256=io.sha(path),ASCII_bytes=len(raw),once=True,contains_source_document=contains,source_ordinal=0 if contains else None,source_slot=1 if contains else None,whole_document_no_prefix=True,original_aggregate_receipt_SHA256=io.sha(io.BASE+'/reading/0/return.json')if phase==1 else None))
 print('E1010 original reading phase prepared:',phase,'source_document',contains)
def record(phase):
 io.verify_inputs();io.guard('OP_E1010_reading'+str(phase)+'_prepare_v1');root=io.BASE+'/reading/'+str(phase);i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert io.sha(i['path'])==i['SHA256']and len(raw)==i['ASCII_bytes']<=3072;v=io.read(root+'/original_tool_return.json');exact_return(v,raw)
 if phase==1:io.guard('OP_E1010_reading0_return_v1');assert i['original_aggregate_receipt_SHA256']==io.sha(io.BASE+'/reading/0/return.json')
 io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',phase=phase,intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),exact_whole_bytes_received=True,contains_source_document=i['contains_source_document'],no_rerender_prefix_or_substitution=True));print('E1010 original whole reading phase COMPLETE:',phase)
