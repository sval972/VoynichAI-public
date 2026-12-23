import copy
from tools import E1039_io as io
def document(ending=b'\n',final_ending=True,no_duplicates=False,zero_counts=False):
 records=[]
 for writer,site in [(1,'UJI'),(2,'UPV')]:
  for label in ['A','é']:
   for repetition in [1,2]:
    header=('WORD '+label+' trn_'+site+'_W'+str(writer).zfill(2)+'-'+str(repetition).zfill(2)).encode('utf8');count=b'0002'if zero_counts else b'2';points=b'0003'if zero_counts else b'3';pair=b'1 0'if no_duplicates else b'00 0';lines=[header,b'NUMSTROKES '+count,b'POINTS '+points+b' # -0 +00 '+pair+b' -1 +2',b'POINTS 1 # 3 -4'];records.append(ending.join(lines)+ending)
 raw=b''.join(records)
 return raw if final_ending else raw[:-len(ending)]
def bind(root,raw=None):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));raw=document()if raw is None else raw;p['inputs']={}
 for role in ['A','B']:
  path=root+'/'+role+'_input.bin';io.local(path).open('xb').write(raw);p['inputs'][role]=dict(path=path,bytes=len(raw),SHA256=io.sha(path))
 p.update(TRAIN_writer_declaration=[dict(writer_number=1,site='UJI'),dict(writer_number=2,site='UPV')],expected_records=8,expected_characters=2);return p
