from tools import E1047_io as io
NAMES=['collection_identity','coordinate_convention','recording_omission']
def exact_return(value,raw):
 if type(value)is not dict or type(value.get('exit_code'))is not int or value['exit_code']!=0 or type(value.get('output'))is not str or value['output'].encode('ascii')!=raw:raise ValueError('exact original whole quoted source return required')
 return True
def prepare():
 io.inputs();io.guard('OP_E1047_mechanical_v1');a=io.read(io.BASE+'/mechanical_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/source_reading';io.local(root).mkdir(exist_ok=False);p=a['projection']
 if p is not None and p['status']=='COMPLETE':
  raw=p['quoted_ascii'].encode('ascii');assert len(raw)<=io.read(io.SPEC)['quoted_view_cap'];path=root+'/whole_source_quoted_ascii.txt';io.local(path).open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),status='READY',path=path,bytes=len(raw),SHA256=io.sha(path),raw_source_SHA256=p['raw_SHA256'],once=True,lossless_quoted_representation_not_plaintext=True));print('E1047 whole quoted source view READY once; no plaintext version permitted.')
 else:
  io.write(root+'/intent.json',dict(utc=io.now(),status='SKIPPED_INELIGIBLE',source_human_views=0));io.write(root+'/return.json',dict(utc=io.now(),status='SKIPPED_INELIGIBLE',source_human_views=0));io.write(io.BASE+'/documentary_assessment.json',dict(documentary_window_available=False,availability_reason='Whole companion prose ineligible under frozen mechanical contract; source not viewed.',support={n:None for n in NAMES},evidence={n:None for n in NAMES}));print('E1047 source view SKIPPED; no document assertion assessed, no source prose displayed.')
def record():
 io.inputs();io.guard('OP_E1047_source_prepare_v1');root=io.BASE+'/source_reading';i=io.read(root+'/intent.json');assert i['status']=='READY';raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=32768 and io.sha(i['path'])==i['SHA256'];exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),whole_exact_quoted_ASCII_received=True,source_human_views=1,unquoted_plaintext_views=0));print('E1047 whole original quoted source return COMPLETE once.')
