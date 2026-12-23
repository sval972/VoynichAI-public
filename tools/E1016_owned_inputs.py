import io as buffers,zipfile,copy,hashlib
from tools import E1016_io as io
from tools.E991_ledger_io import Writer
from tools.E1007_zip_A import inspect_zip as ZA
from tools.E1007_zip_B import inspect_zip as ZB
from tools.E1016_problem import exact_name
class Stream(buffers.BytesIO):
 def seekable(self):return False
 def seek(self,*args):raise buffers.UnsupportedOperation('owned streaming descriptor fixture')
def body(slot,index):return b'\0OWNED:'+bytes([slot])+index.to_bytes(2,'little')+b'\xff\n'
def bind(root,groups=2,method=8,streaming=False,last_suffix='',last_size=None):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));p.update(pair_count=groups*2,group_count=groups);keys=[['Latin','owned_character%02d'%g,'owned_sample%02d'%s] for g in range(groups) for s in range(4)];selected=[]
 for group in range(groups):
  for sample in [2,3]:
   index=4*group+sample;selected.append(dict(ordinal=len(selected),group_ordinal=group,sample_position=sample,key=keys[index],pair_record_index=index,image_index=index,stroke_index=index,role=io.ROLE,payload_read_permission='CLOSED',no_writer_identity_inferred=True))
 if last_suffix:keys[-1][2]+=last_suffix
 pilot=[]
 for group in range(4):
  for sample in [0,1]:
   index=4*group+sample;pilot.append(dict(ordinal=len(pilot),key=['Latin','owned_character%02d'%group,'owned_sample%02d'%sample],pair_record_index=index,image_index=index,stroke_index=index,role='EXTERNAL_CONTROL_DEVELOPMENT_PILOT',payload_read_permission='CLOSED',no_writer_identity_inferred=True))
 archives=[]
 for slot in [0,1]:
  buffer=Stream() if streaming else buffers.BytesIO()
  with zipfile.ZipFile(buffer,'w',compression=method) as z:
   for index,key in enumerate(keys):
    info=zipfile.ZipInfo(exact_name(key,slot),date_time=(2026,1,1,0,0,0));info.compress_type=method;info.create_system=3;info.external_attr=0o100644<<16;payload=b'\0'*last_size if last_size is not None and index==len(keys)-1 and slot==1 else body(slot,index);z.writestr(info,payload)
  path=root+'/archive'+str(slot)+'.zip';io.local(path).open('xb').write(buffer.getvalue());raw=io.local(path).read_bytes();a=ZA(raw);b=ZB(raw);assert a==b;archives.append(dict(path=path,bytes=len(raw),SHA256=io.sha(path),expected_directory_count=a['directory_member_count'],expected_derived_metadata_SHA256=a['all_derived_members_UTF8_SHA256']))
 p['archives']=archives;p['inputs']={};p['pilot_inputs']={}
 for role in ['A','B']:
  for name,rows in [('inputs',selected),('pilot_inputs',pilot)]:
   path=root+'/'+role+'_'+name+'.jsonl.gz';rp=root+'/'+role+'_'+name+'_receipt.json';w=Writer(io.local(path),131072)
   for row in rows:w.add(row)
   receipt=w.receipt();io.write(rp,receipt);p[name][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp))
   p['selection_logical_SHA256' if name=='inputs' else 'pilot_logical_SHA256']=receipt['decoded_SHA256']
 return p,selected
def clone(problem,root):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(problem)
 for slot,d in enumerate(p['archives']):
  new=root+'/archive'+str(slot)+'.zip';io.local(new).open('xb').write(io.local(d['path']).read_bytes());d['path']=new
 for name in ['inputs','pilot_inputs']:
  for role,d in p[name].items():
   for key in ['path','receipt']:
    new=root+'/'+role+'_'+name+('_nodes.gz' if key=='path' else '_receipt.json');io.local(new).open('xb').write(io.local(d[key]).read_bytes());d[key]=new
 return p
