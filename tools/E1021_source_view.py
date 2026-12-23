from tools import E1021_io as io
def exact_return(v,raw):
 if type(v)is not dict or type(v.get('exit_code'))is not int or v['exit_code']!=0 or type(v.get('output'))is not str or v['output'].encode('utf8')!=raw:raise ValueError('exact whole source return required')
 return True
def prepare():
 io.source();io.guard('OP_E1021_mechanical_v1');a=io.read(io.BASE+'/mechanical_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 p=a['projection'];ready=p is not None and p['complete_admitted_representation'] is True and p['explicit_tool_or_service_error'] is False and type(p['window'])is str
 root=io.BASE+'/source_reading';io.local(root).mkdir(exist_ok=False)
 if ready:
  raw=p['window'].encode('utf8');assert len(raw)<=16384 and p['omitted_scalars']==0;path=root+'/whole_source_utf8.txt';io.local(path).open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),status='READY',path=path,bytes=len(raw),SHA256=io.sha(path),once=True,whole_managed_representation_not_full_provider_file=True));print('E1021 whole source view READY; exact one complete source reading permitted.')
 else:
  io.write(root+'/intent.json',dict(utc=io.now(),status='SKIPPED_INELIGIBLE',source_human_views=0));io.write(root+'/return.json',dict(utc=io.now(),status='SKIPPED_INELIGIBLE',source_human_views=0));names=['recorded_strokes','known_symbols_in_expressions','explicit_trace_symbol_assignments'];io.write(io.BASE+'/documentary_assessment.json',dict(documentary_window_available=False,availability_reason='Whole source view ineligible under frozen machine contract; no documentary semantics assessed.',support={n:None for n in names},evidence={n:None for n in names}));print('E1021 source view SKIPPED as ineligible; source remains human-closed.')
def record():
 io.source();io.guard('OP_E1021_source_prepare_v1');root=io.BASE+'/source_reading';i=io.read(root+'/intent.json');assert i['status']=='READY';raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=16384 and io.sha(i['path'])==i['SHA256'];exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),whole_exact_UTF8_received=True,source_human_views=1));print('E1021 whole original source view consumed COMPLETE once.')
