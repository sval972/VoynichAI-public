"""Complete fresh byte-check entry; fixed raw/fixture paths only."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E907_io import read,write,local,BASE,RAW
role,source,dest=sys.argv[1:];assert role in ['producer','reference']
src=local(source);out=local(dest)
assert src==local(BASE+'/run/byte_check_input.json')or src.is_relative_to(local(BASE+'/qualification'))
assert out.is_relative_to(local(BASE))and not out.exists()
if role=='producer':from tools.E907_producer import inspect,digest
else:from tools.E907_reference import inspect,digest
x=read(source);expected=x['expected'];receipts=x['receipts'];records=[]
assert type(expected)is list and type(receipts)is list and len(expected)==len(receipts)==2
is_fixture=src.is_relative_to(local(BASE+'/qualification'))
root=src.parent if is_fixture else local(RAW)
try:
 for i in [0,1]:
  d=digest(root/(str(i)+'_entity.bin'))
  if receipts[i]is None and d is not None:raise ValueError('unstarted asset bytes')
  if i==1 and receipts[i]is not None and(receipts[0]is None or receipts[0].get('success')is not True):raise ValueError('sequence')
  records.append(inspect(expected[i],receipts[i],d,i))
 status='BYTE_LEDGER';error=None
except (ValueError,TypeError,KeyError,OverflowError)as e:
 records=None;status='NOT_READY';error=type(e).__name__
write(dest,dict(role=role,status=status,error_type=error,records=records))
