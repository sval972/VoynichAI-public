from pathlib import Path
import sys,os,subprocess,json,gzip,hashlib,binascii
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E991_ledger_io import equal_complete,canonical
from tools.E1000_frame_A import parse
from tools.E1010_view import stage,document_view
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.verify_inputs();assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'and set(c)=={'problem'}
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';start=io.now();timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1010_worker.py'),role,config,dest],cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.2 if owned and c.get('faults',{}).get(role)=='deadline'else 120)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_deadline_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,started_utc=start,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=child.poll()is not None,owned_tree_cleanup=cleanup));success=code==0 and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=32768;actors.append(dict(role=role,result=dest,terminal=tp,success=success))
  if success:
   v=io.read(dest);assert v['pid']==child.pid and v['parent_pid']==os.getpid()and v['role']==role;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_FIXED_MEMBER_INTEGRITY_CONTRACT';p=None;metadata_equal=manifest_equal=files_equal=doc_equal=None;doc_admitted=False
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   contents=[]
   for v in values:
    f=io.local(v['complete_metadata_path']);expected=canonical(v['projection'])
    if not f.is_file()or f.stat().st_size>8192 or io.sha(v['complete_metadata_path'])!=v['complete_metadata_SHA256']or f.read_bytes()!=expected:raise ValueError('complete metadata identity')
    contents.append(expected)
   if contents[0]!=contents[1]:raise ValueError('metadata equality')
   entries=[v['ledger']for v in values];receipts=[io.read(e['receipt'])for e in entries]
   if not equal_complete(*[io.local(e['path'])for e in entries],*receipts,65536)or any(r['rows']!=16 for r in receipts):raise ValueError('full16member manifest CRC/EOF/identity')
   with gzip.open(io.local(entries[0]['path']),'rb')as f:raw=f.read(65537)
   if len(raw)>65536:raise ValueError('full manifest cap')
   records=[parse(line)for line in raw.splitlines(keepends=True)];expected_ids=[(n,s)for n in range(8)for s in range(2)]
   if [(r['ordinal'],r['slot'])for r in records]!=expected_ids:raise ValueError('full manifest ordinal/slot order')
   payloads=[]
   for v in values:
    if type(v['member_files'])is not list or [(e['ordinal'],e['slot'])for e in v['member_files']]!=expected_ids:raise ValueError('full file set')
    sequence=[]
    for e,r in zip(v['member_files'],records):
     f=io.local(e['path'])
     if not f.is_relative_to(io.local(v['assets']))or not f.is_file()or type(e['bytes'])is not int or not 0<=e['bytes']<=65536 or f.stat().st_size!=e['bytes']or io.sha(e['path'])!=e['SHA256']:raise ValueError('complete byte file')
     b=f.read_bytes()
     if e['bytes']!=r['measured_bytes']or e['SHA256']!=r['measured_SHA256']or binascii.crc32(b)!=r['measured_CRC32']or r['matches_declared_size_CRC']!=(len(b)==r['declared_uncompressed_bytes']and binascii.crc32(b)==r['declared_CRC32']):raise ValueError('file-to-manifest measurement linkage')
     sequence.append(b)
    payloads.append(sequence)
   if payloads[0]!=payloads[1]:raise ValueError('all16full byte files differ')
   documents=[]
   for v in values:
    e=v['document_file'];f=io.local(e['path'])
    if not f.is_file()or f.stat().st_size!=e['bytes']or e['bytes']>32768 or io.sha(e['path'])!=e['SHA256']:raise ValueError('full document artifact')
    doc=parse(f.read_bytes())
    if f.read_bytes()!=canonical(doc)or doc!=records[1]['full_document']:raise ValueError('document-to-manifest identity')
    documents.append(doc)
   if documents[0]!=documents[1]:raise ValueError('document artifact equality')
   candidate=values[0]['projection'];doc=documents[0]
   if candidate['complete_members']!=16 or candidate['measured_total_bytes']!=sum(len(b)for b in payloads[0])or candidate['prediction_pass']!=all(r['matches_declared_size_CRC']for r in records):raise ValueError('full aggregate linkage')
   if doc is not None:
    if doc['bytes']!=len(payloads[0][1])or doc['SHA256']!=hashlib.sha256(payloads[0][1]).hexdigest()or candidate['full_document_status']!={k:v for k,v in doc.items()if k!='ASCII_document'}:raise ValueError('document-source byte linkage')
    if doc['eligible']is True and doc['ASCII_document'].encode('ascii')!=payloads[0][1]:raise ValueError('full document bytes unchanged')
   elif candidate['full_document_status']is not None:raise ValueError('unavailable document metadata')
   _,doc_admitted=document_view(candidate,doc);metadata_equal=manifest_equal=files_equal=doc_equal=True;p=candidate;P1=stage(p)
  except(ValueError,TypeError,KeyError,OSError,EOFError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 # Every retained native terminal, including refusal cases, must show an ended child.
 native=[];native_files_intact=True
 for v in values:
  if io.local(v['assets']).is_dir():
   for f in io.local(v['assets']).glob('*_terminal.json'):
    t=io.read(f.relative_to(R));assert t['child_ended']and t['parent_pid']==v['pid'];native.append(dict(path=f.relative_to(R).as_posix(),parent_pid=t['parent_pid'],child_pid=t['child_pid'],child_ended=True))
    for label,cap in [('stdout',65537),('stderr',8193)]:
     e=t[label];file=io.local(e['path'])
     if not file.is_relative_to(io.local(v['assets']))or not file.is_file()or type(e['bytes'])is not int or not 0<=e['bytes']<=cap or file.stat().st_size!=e['bytes']or io.sha(e['path'])!=e['SHA256']:native_files_intact=False
 if not native_files_intact:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';p=None;metadata_equal=manifest_equal=files_equal=doc_equal=None;doc_admitted=False
 if not owned:io.verify_inputs()
 problem=c['problem'];paths=[config]+[d[k]for d in problem['inputs'].values()for k in ['path','receipt']]+[d['path']for d in problem['archives']]+[f.relative_to(R).as_posix()for f in io.local(out).rglob('*')if f.is_file()];missing=sorted({f for f in paths if not io.local(f).is_file()});bindings={f:io.sha(f)for f in paths if io.local(f).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if p is None else p['prediction_pass'],secondary_format_prediction_pass=None if p is None else p['secondary_format_prediction_pass'],projection=p,complete_selected_metadata_bytes_identical=metadata_equal,complete_member_manifests_identical=manifest_equal,all16_full_member_files_identical=files_equal,complete_document_artifacts_identical=doc_equal,full_document_admitted_for_single_reading=doc_admitted,actors=actors,native_children=native,native_terminal_output_files_intact=native_files_intact,bindings=bindings,missing_bound_input_paths=missing,all_owned_children_ended=True,pixel_decodes=0,trajectory_interpretations=0,no_other_member_or_native_admission=True)
if __name__=='__main__':
 a=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.write(io.BASE+'/independent_audit.json',a);print('E1010 fixed member-byte/format audit ended; no image pixels or trajectory meaning interpreted.')
