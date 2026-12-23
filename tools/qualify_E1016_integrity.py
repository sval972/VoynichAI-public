from pathlib import Path
import sys,copy,gzip,hashlib,zipfile,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1016_io as io
from tools.E1016_integrity_A import project as A
from tools.E1016_integrity_B import project as B
from tools.E1016_selection_A import load as SA
from tools.E1016_selection_B import load as SB
from tools.E1016_owned_inputs import bind,clone,body
from tools.E1007_zip_A import inspect_zip
from tools.E1010_local_A import inspect as local
from tools.E991_ledger_io import Writer
Q=io.BASE+'/qualification/integrity_v1'
def rejected(project,p,out):
 try:project(p,out,True);raise RuntimeError('bad owned input passed')
 except (AssertionError,ValueError,zipfile.BadZipFile,zlib.error,OSError,EOFError,KeyError,TypeError):pass
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);checks=[];small=None
 for name,groups,method,stream in [('full52',26,8,False),('stored',2,0,False),('descriptor',2,8,True),('exact_member_cap',2,8,False)]:
  root=Q+'/'+name;p,selected=bind(root,groups=groups,method=method,streaming=stream,last_size=65536 if name=='exact_member_cap' else None);a=A(p,root+'/A',True);b=B(p,root+'/B',True);assert a[0]==b[0] and a[1]==b[1] and a[0]['primary'] is True and a[0]['complete_members']==groups*4
  for records in [a[2],b[2]]:
   for e in records:
    index=selected[e['ordinal']]['image_index' if e['slot']==0 else 'stroke_index'];expected=b'\0'*65536 if name=='exact_member_cap' and e['ordinal']==len(selected)-1 and e['slot']==1 else body(e['slot'],index);assert io.local(e['path']).read_bytes()==expected
  for reader,role in [(SA,'A'),(SB,'B')]:assert reader(p['inputs'][role],p['selection_logical_SHA256'],p['pair_count'],p['group_count'],p['pilot_inputs'][role],p['pilot_logical_SHA256'])==selected
  io.write(root+'/proof.json',dict(status='PASS',metadata=a[0],rows_identical=True,all_files_match_owned_byte_oracle=True));checks.append(name)
  if name=='stored':small=p
 for name,kwargs in [('glob_last',dict(last_suffix='[')),('oversize_last',dict(last_size=65537))]:
  root=Q+'/'+name;p,_=bind(root,**kwargs)
  for project,role in [(A,'A'),(B,'B')]:rejected(project,p,root+'/'+role);assert not io.local(root+'/'+role).exists()
  checks.append(name+'_all_preflight_before_open')
 # Last selected local-name corruption leaves the complete central directory
 # unchanged and must prevent even the first member intent.
 root=Q+'/last_header';p=clone(small,root);d=p['archives'][1];raw=bytearray(io.local(d['path']).read_bytes());listing=inspect_zip(bytes(raw));row=listing['members'][-1];raw[row['reported_local_header_offset']+30]^=1;new=root+'/mutated.zip';io.local(new).open('xb').write(raw);d.update(path=new,bytes=len(raw),SHA256=io.sha(new))
 for project,role in [(A,'A'),(B,'B')]:rejected(project,p,root+'/'+role);assert not io.local(root+'/'+role).exists()
 checks.append('last_local_name_all_preflight_before_open')
 root=Q+'/payload_corruption';p=clone(small,root);d=p['archives'][0];raw=bytearray(io.local(d['path']).read_bytes());listing=inspect_zip(bytes(raw));row=listing['members'][2];proof=local(bytes(raw),row,listing['central_directory_offset']);raw[proof['payload_offset']]^=1;new=root+'/corrupted.zip';io.local(new).open('xb').write(raw);d.update(path=new,bytes=len(raw),SHA256=io.sha(new))
 for project,role in [(A,'A'),(B,'B')]:rejected(project,p,root+'/'+role);assert list(io.local(root+'/'+role).glob('*_byte_receipt.json'))
 checks.append('payload_corruption_not_positive_partials_retained')
 # Rewrite fresh selection witnesses and receipts coherently, so semantic
 # checks, not merely stale checksums, must reject the wrong roles/indices.
 for name,mutate in [('role',lambda rs:rs[0].update(role='WRONG')),('permission',lambda rs:rs[0].update(payload_read_permission='OPEN')),('ordinal',lambda rs:rs[0].update(ordinal=True)),('position',lambda rs:rs[0].update(sample_position=1)),('group',lambda rs:rs[0].update(group_ordinal=1)),('old_overlap',lambda rs:rs[0].update(image_index=0)),('duplicate_index',lambda rs:rs[1].update(image_index=rs[0]['image_index'])),('unsafe',lambda rs:rs[0]['key'].__setitem__(2,'..')),('out_of_range',lambda rs:rs[-1].update(stroke_index=65534))]:
  root=Q+'/selection_'+name;p=clone(small,root)
  for role in ['A','B']:
   d=p['inputs'][role]
   with gzip.open(io.local(d['path']),'rb') as f:rs=[__import__('json').loads(line) for line in f]
   mutate(rs);path=root+'/'+role+'_new.gz';rp=root+'/'+role+'_new_receipt.json';w=Writer(io.local(path),131072)
   for row in rs:w.add(row)
   receipt=w.receipt();io.write(rp,receipt);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp));p['selection_logical_SHA256']=receipt['decoded_SHA256']
  for project,role in [(A,'A'),(B,'B')]:rejected(project,p,root+'/'+role);assert not io.local(root+'/'+role).exists()
  checks.append('selection_'+name+'_before_payload')
 paths=['tools/E1016_io.py','tools/E1016_problem.py','tools/E1016_selection_A.py','tools/E1016_selection_B.py','tools/E1016_integrity_A.py','tools/E1016_integrity_B.py','tools/E1016_owned_inputs.py','tools/qualify_E1016_integrity.py','tools/E1016_native.py','tools/E1007_zip_A.py','tools/E1007_zip_B.py','tools/E1010_local_A.py','tools/E1010_local_B.py','tools/E1010_crc_B.py'];io.write('data/metadata/E1016_integrity_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_new_payload_opens=0,no_pixel_document_or_geometric_analysis=True,bindings={p:io.sha(p) for p in paths}));print('E1016 owned full104/headers/bytes/selection/refusal qualification PASS; real members unopened.')
if __name__=='__main__':main()
