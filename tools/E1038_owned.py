import copy
from tools import E1038_io as io
TRAIN=b'WORD A trn_UJI_W01-01\nOWNED TRAIN\n'
TEST=b'WORD \xff tst_UPV_W02-01\n\xff\x00OWNED TEST\n'
def bind(root,raw=None,expected=None):
 io.local(root).mkdir(parents=True,exist_ok=False);raw=TRAIN+TEST if raw is None else raw;p=copy.deepcopy(io.read(io.SPEC));p['inputs']={}
 for role in ['A','B']:
  path=root+'/'+role+'_input.bin';io.local(path).open('xb').write(raw);p['inputs'][role]=dict(source_index=0,path=path,bytes=len(raw),SHA256=io.sha(path))
 p['expected']=dict(headers=2,trn_records=1,tst_records=1,trn_writers=1,tst_writers=1,records_per_writer=1,writer_labels=2)if expected is None else expected;return p
