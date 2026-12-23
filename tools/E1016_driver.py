from pathlib import Path
import sys,os,subprocess,json,gzip,binascii
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1016_io as io
from tools.E991_ledger_io import equal_complete
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==dict(problem=io.read(io.SPEC))
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1016_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if owned and c.get('faults',{}).get(role)=='deadline' else 180)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  fault=c.get('faults',{}).get(role) if owned else None
  for typ in ['manifest','receipt','body','native_capture','native_terminal']:
   suffix={'manifest':'_members.jsonl.gz','receipt':'_receipt.json','body':'_assets/000_0.bin' if role=='A' else '_assets/000_0_stdout.bin','native_capture':'_assets/000_0_stderr.bin','native_terminal':'_assets/000_0_terminal.json'}[typ];path=io.local(out+'/'+role+suffix)
   if fault==typ+'_missing':path.unlink()
   if fault==typ+'_mutation':
    with path.open('ab') as f:f.write(b'owned')
  if fault=='input_mutation':
   with io.local(c['problem']['inputs'][role]['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_OPAQUE_INTEGRITY_CONTRACT';projection=None;manifest_equal=None;files_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif any(v['source_archives_identity_after'] is not True for v in values):P0='NOT_READY_SOURCE_IDENTITY';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   ds=[v['ledger'] for v in values];receipts=[io.read(d['receipt']) for d in ds];assert equal_complete(*[io.local(d['path']) for d in ds],*receipts,512*1024)
   with gzip.open(io.local(ds[0]['path']),'rb') as f:raw=f.read(512*1024+1)
   assert len(raw)<=512*1024;rows=[json.loads(line) for line in raw.splitlines(keepends=True)];ids=[(i,s) for i in range(c['problem']['pair_count']) for s in [0,1]];assert len(rows)==len(ids)==receipts[0]['rows'] and [(r['ordinal'],r['slot']) for r in rows]==ids and b''.join(io.canonical(r) for r in rows)==raw;all_bytes=[]
   for v in values:
    assert [(r['ordinal'],r['slot']) for r in v['member_files']]==ids;parts=[]
    for e,r in zip(v['member_files'],rows):
     path=io.local(e['path']);assert path.is_relative_to(io.local(v['assets'])) and path.stat().st_size==e['bytes']==r['measured_bytes']<=65536 and io.sha(e['path'])==e['SHA256']==r['measured_SHA256'];b=path.read_bytes();assert binascii.crc32(b)==r['measured_CRC32'] and r['matches_declared_size_CRC']==(len(b)==r['declared_uncompressed_bytes'] and binascii.crc32(b)==r['declared_CRC32']) and r['opaque_only'] is True;parts.append(b)
    all_bytes.append(parts)
   assert all_bytes[0]==all_bytes[1];candidate=values[0]['projection'];assert candidate['primary']==all(r['matches_declared_size_CRC'] for r in rows) and candidate['complete_members']==len(ids) and candidate['measured_total_bytes']==sum(map(len,all_bytes[0])) and candidate['pixel_decodes']==candidate['document_or_grammar_parses']==candidate['geometry_or_scores']==0 and candidate['later_model_predictions_not_executed'] is True
   for role in ['A','B']:
    d=c['problem']['inputs'][role];assert io.sha(d['path'])==d['path_SHA256'] and io.sha(d['receipt'])==d['receipt_SHA256']
   projection=candidate;manifest_equal=files_equal=True;P1='EXACT_REPLICATION_MEMBER_BYTES_READY_ONLY' if candidate['primary'] else 'MEASURED_MEMBER_DECLARATION_FAILURE'
  except (AssertionError,OSError,ValueError,EOFError,TypeError,KeyError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 native=[];native_intact=True;attempts=[]
 for v in values:
  root=io.local(v['assets']);intents=[];receipts=[];terminals=[]
  if root.is_dir():
   for file in root.glob('*_intent.json'):intents.append(io.read(file.relative_to(R)))
   for file in root.glob('*_byte_receipt.json'):receipts.append(io.read(file.relative_to(R)))
   terminals=list(root.glob('*_terminal.json'))
   if v['role']=='B' and len(terminals)!=len(intents) or v['role']=='A' and terminals:native_intact=False
   selected=None
   if intents:
    try:
     from importlib import import_module
     load=import_module('tools.E1016_selection_'+v['role']).load;p=c['problem'];selected=load(p['inputs'][v['role']],p['selection_logical_SHA256'],p['pair_count'],p['group_count'],p['pilot_inputs'][v['role']],p['pilot_logical_SHA256'])
     for intent in intents:
      ordinal,slot=intent['ordinal'],intent['slot'];assert type(ordinal)is int and ordinal in range(p['pair_count']) and type(slot)is int and slot in [0,1] and intent['source_member_index']==selected[ordinal]['image_index' if slot==0 else 'stroke_index']
    except (AssertionError,ValueError,OSError,EOFError,KeyError,TypeError):native_intact=False
   for file in terminals:
    try:t=io.read(file.relative_to(R));assert t['child_ended'] is True and t['parent_pid']==v['pid'];native.append(dict(path=file.relative_to(R).as_posix(),child_pid=t['child_pid'],child_ended=True,parent_pid=t['parent_pid']))
    except (AssertionError,ValueError,OSError,KeyError,TypeError):native_intact=False;continue
    try:
     from tools.E1016_problem import exact_name
     ordinal,slot=map(int,file.name.removesuffix('_terminal.json').split('_'));assert selected is not None and v['role']=='B' and 0<=ordinal<c['problem']['pair_count'] and slot in [0,1] and t['command']==[c['problem']['native_executable'],'-xOf',str(io.local(c['problem']['archives'][slot]['path'])),'--',exact_name(selected[ordinal]['key'],slot)]
     for label in ['stdout','stderr']:assert t[label]['path']==v['assets']+'/'+str(ordinal).zfill(3)+'_'+str(slot)+'_'+label+'.bin'
    except (AssertionError,ValueError,KeyError,TypeError):native_intact=False
    for label,cap in [('stdout',65537),('stderr',8193)]:
     e=t[label];path=io.local(e['path'])
     if not path.is_relative_to(root) or not path.is_file() or type(e['bytes'])is not int or path.stat().st_size!=e['bytes'] or not 0<=e['bytes']<=cap or io.sha(e['path'])!=e['SHA256']:native_intact=False
  assert len({(i['ordinal'],i['slot']) for i in intents})==len(intents) and all(i['opaque_only'] is True and i['all_selected_preflight_completed'] is True for i in intents);attempts.append(dict(role=v['role'],attempted_member_opens=len(intents),retained_byte_receipts=len(receipts),complete_EOF_size_CRC_receipts=sum(r['complete_EOF_size_CRC_verified'] is True for r in receipts)))
 if not native_intact:P0='NOT_READY_NATIVE_CAPTURE_IDENTITY';P1='UNASSESSED';projection=None;manifest_equal=files_equal=None
 if not owned:io.inputs()
 paths=[config]+[d[k] for name in ['inputs','pilot_inputs'] for d in c['problem'][name].values() for k in ['path','receipt']]+[d['path'] for d in c['problem']['archives']]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],projection=projection,complete_member_manifests_identical=manifest_equal,all_full_member_files_identical=files_equal,actors=actors,native_children=native,native_terminal_output_files_intact=native_intact,attempts=attempts,bindings=bindings,all_owned_children_ended=True,pixel_or_document_or_grammar_or_geometric_analyses=0,later_model_predictions_not_executed=True,no_physical_native_or_data_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1016 opaque member-byte audit ended; no pixel/document/grammar or geometric interpretation.')
