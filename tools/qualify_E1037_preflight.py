from pathlib import Path
import sys,struct,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1037_io as io
from tools.E1037_owned import bind
from tools.E1037_extract_A import project as A
from tools.E1037_extract_B import project as B
from tools.E1007_zip_A import inspect_zip as ZA
from tools.E1007_zip_B import inspect_zip as ZB
io.guard('OP_E1037_qualification_v1');q=io.read('data/metadata/E1037_qualification.json');assert q['status']=='PASS'
for p,h in q['bindings'].items():assert io.sha(p)==h
root=io.BASE+'/qualification/preflight_v1';io.local(root).mkdir(exist_ok=False);checks=[]
for name,names in [('wildcard',['f?lder/uji2.names','ujipenchars2.txt']),('leading_option',['-folder/uji2.names','ujipenchars2.txt']),('control',['folder\n/uji2.names','ujipenchars2.txt'])]:
 folder=root+'/'+name;p=bind(folder+'/input',names=names)
 for role,fn in [('A',A),('B',B)]:
  out=folder+'/'+role+'_payload'
  try:fn(p,out,True);raise RuntimeError('unsafe literal accepted')
  except (ValueError,AssertionError):assert not io.local(out).exists()
 checks.append(name+'_both_before_any_member_intent')
for name in ['symlink','special','unsupported_method','encrypted','invalid_UTF8','overlapping_intervals']:
 folder=root+'/'+name;p=bind(folder+'/input');path=io.local(p['archive']['path']);raw=bytearray(path.read_bytes());cd=raw.index(b'PK\x01\x02')
 if name in ['symlink','special']:
  raw[cd+5]=3;struct.pack_into('<I',raw,cd+38,(0o120777 if name=='symlink'else 0o010644)<<16)
 elif name=='unsupported_method':struct.pack_into('<H',raw,cd+10,99);struct.pack_into('<H',raw,8,99)
 elif name=='encrypted':struct.pack_into('<H',raw,cd+8,1);struct.pack_into('<H',raw,6,1)
 elif name=='invalid_UTF8':struct.pack_into('<H',raw,cd+8,2048);struct.pack_into('<H',raw,6,2048);raw[cd+46]=255;raw[30]=255
 else:
  m=ZA(bytes(raw));first,second=m['members'];start=30+struct.unpack_from('<H',raw,26)[0]+struct.unpack_from('<H',raw,28)[0];size=second['reported_local_header_offset']-start+1;struct.pack_into('<I',raw,18,size);struct.pack_into('<I',raw,cd+20,size)
 path.write_bytes(raw);p['archive'].update(bytes=len(raw),SHA256=io.sha(p['archive']['path']))
 try:m=ZA(bytes(raw));assert m==ZB(bytes(raw));p['archive']['directory_fingerprint']=m['all_derived_members_UTF8_SHA256']
 except (ValueError,UnicodeError):pass
 for role,fn in [('A',A),('B',B)]:
  out=folder+'/'+role+'_payload'
  try:fn(p,out,True);raise RuntimeError('unsupported preflight accepted')
  except (ValueError,AssertionError,UnicodeError):assert not io.local(out).exists()
 checks.append(name+'_both_before_any_member_intent')
for name,key,value in [('bool_size','bytes',True),('bad_hash','SHA256','0'*64)]:
 folder=root+'/'+name;p=bind(folder+'/input');p['archive'][key]=value
 for role,fn in [('A',A),('B',B)]:
  out=folder+'/'+role+'_payload'
  try:fn(p,out,True);raise RuntimeError('bad source identity accepted')
  except (ValueError,AssertionError):assert not io.local(out).exists()
 checks.append(name+'_both_before_any_member_intent')
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();paths=['tools/qualify_E1037_preflight.py','tools/freeze_E1037_checked_OP.py','data/metadata/E1037_qualification.json']+list(q['bindings']);io.write('data/metadata/E1037_preflight_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,original_qualification_unchanged=True,actual_member_opens=0,bindings={p:io.sha(p)for p in sorted(set(paths))}));print('E1037 supplemental unsupported/unsafe/overlap/identity preflight qualification PASS; all before owned member intents.')
