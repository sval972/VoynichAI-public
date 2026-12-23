from pathlib import Path
import sys,copy,struct,binascii
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1037_io as io
from tools.E1037_owned import bind,mutate
from tools.E1037_extract_A import project as A
from tools.E1037_extract_B import project as B
from tools.E1037_driver import run
from tools.E1037_native import run as native
from tools.E1037_lifecycle import runtime,render,exact_return
from tools.E1010_crc_B import crc32
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]
 assert io.local('tools/E1016_native.py').read_text().replace('E1016','E1037')==io.local('tools/E1037_native.py').read_text();checks.append('exact_namespace_native_runner')
 for mode in ['normal','failure','stdout','stderr','deadline']:
  stem=root+'/native_'+mode;t=native([sys.executable,'-B','-X','utf8',str(R/'tools/E1037_native_probe.py'),mode],stem,16,16,.05 if mode=='deadline'else 5);assert t['child_ended']and not t['capture_errors']
  if mode=='normal':assert t['returncode']==0 and io.local(t['stdout']['path']).read_bytes()==b'\0OWNED\xff'and io.local(t['stderr']['path']).read_bytes()==b'\0ERR'
  if mode=='failure':assert t['returncode']==17 and io.local(t['stdout']['path']).read_bytes()==b'\0PARTIAL'
  if mode in ['stdout','stderr']:assert t[mode+'_overflow']and t[mode]['bytes']==17
  if mode=='deadline':assert t['timeout']
  checks.append('native_'+mode)
 try:native([str(R/'tmp/E1037_absent_native.exe')],root+'/native_missing',16,16,1);raise RuntimeError('missing native accepted')
 except FileNotFoundError:assert not io.local(root+'/native_missing_terminal.json').exists()
 checks.append('native_missing_no_process_or_terminal')
 for raw in [b'',b'123456789',bytes(range(256)),bytes(range(256))*32]:assert crc32(raw)==binascii.crc32(raw)
 assert crc32(b'123456789')==0xcbf43926;checks.append('independent_CRC_known_vectors')
 for name,kw in [('stored',dict(method=0)),('deflated',{}),('nested',dict(names=['folder/uji2.names','folder/ujipenchars2.txt'])),('descriptor',dict(streaming=True)),('path with spaces',{})]:
  folder=root+'/'+name;p=bind(folder+'/input',**kw);ra,fa,ta=A(p,folder+'/A_payload',True);rb,fb,tb=B(p,folder+'/B_payload',True);assert ra==rb and len(ra)==2 and ta==[]and len(tb)==2 and all(io.local(a['path']).read_bytes()==io.local(b['path']).read_bytes()for a,b in zip(fa,fb));checks.append('full_extraction_'+name)
 for name,names in [('missing',['uji2.names']),('extra',['uji2.names','ujipenchars2.txt','other']),('duplicate',['uji2.names','uji2.names']),('unsafe',['../uji2.names','ujipenchars2.txt']),('Unicode',['é/uji2.names','ujipenchars2.txt'])]:
  folder=root+'/bad_'+name;p=bind(folder+'/input',names=names)
  for role,fn in [('A',A),('B',B)]:
   out=folder+'/'+role+'_payload'
   try:fn(p,out,True);raise RuntimeError('bad preflight accepted')
   except (ValueError,AssertionError):assert not io.local(out).exists()
  checks.append('preflight_'+name+'_no_member_intent')
 for name,kind in [('local_name','name'),('local_CRC','CRC'),('local_size','size'),('local_method','method'),('local_flags','flags'),('local_signature','signature')]:
  folder=root+'/'+name;p=bind(folder+'/input');raw=io.local(p['archive']['path']).read_bytes()
  offset,data={'name':(30,b'X'),'CRC':(14,b'\xff\xff\xff\xff'),'size':(22,b'\0\0\0\0'),'method':(8,b'\x63\0'),'flags':(6,b'\x01\0'),'signature':(0,b'NOPE')}[kind];mutate(p,offset,data)
  for role,fn in [('A',A),('B',B)]:
   out=folder+'/'+role+'_payload'
   try:fn(p,out,True);raise RuntimeError('bad local preflight accepted')
   except (ValueError,AssertionError):assert not io.local(out).exists()
  checks.append(name+'_no_member_intent')
 for name,kw,corrupt in [('positive',{},False),('corrupt',{},True),('reported_member_cap',dict(large=True),False)]:
  folder=root+'/pipeline_'+name;p=bind(folder+'/input',**kw)
  if corrupt:
   raw=io.local(p['archive']['path']).read_bytes();off=30+int.from_bytes(raw[26:28],'little')+int.from_bytes(raw[28:30],'little');mutate(p,off,bytes([raw[off]^255]))
  cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['all_owned_children_ended']
  if name=='positive':assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['all_full_member_files_identical']is True
  else:assert a['prediction_pass']is None
  raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
  for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad aggregate accepted')
   except ValueError:pass
  checks.append(name+'_pipeline_and_whole_aggregate')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','file_missing','file_mutation','file_truncation']:
   folder=root+'/'+role+'_'+fault;p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=3 and len({v['path']for v in r})==len(r);checks.append('actual_members_unopened_and_runtime_fingerprinted')
 paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1037*.py')]+['tools/E1007_zip_A.py','tools/E1007_zip_B.py','tools/E1010_local_A.py','tools/E1010_local_B.py','tools/E1010_crc_B.py','tools/E1010_process_tree_v2.py','tools/E1016_native.py'];io.write('data/metadata/E1037_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_member_opens=0,runtime_files=r,bindings={p:io.sha(p)for p in paths}));print('E1037 owned native/caps/ZIP/local/CRC/full-bytes/process/whole-return qualification PASS; actual members unopened.')
if __name__=='__main__':main()
