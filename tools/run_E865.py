from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E865_io as io,E865_contract as p
from tools.E865_item import item

def validate_batch(assets,out,raw):
 if len(assets)!=6 or [(a['URL'],a['filename'],a['cap']) for a in assets]!=[(a['URL'],a['filename'],a['cap']) for a in p.ASSETS]:raise ValueError('fixed six unique source order')
 if not io.synthetic(out):
  if out!=io.BASE+'/run' or raw!=io.RAW or assets!=p.ASSETS:raise ValueError('actual batch scope')
 else:
  if not io.synthetic(raw):raise ValueError('synthetic raw scope')
 for i,a in enumerate(assets):p.plan(dict(asset=a,max_GETs=1,no_redirect_retry=True,SYNTHETIC=io.synthetic(out)),out+f'/{i:02}',raw+f'/{i:02}')

def pipeline(out,raw,assets=p.ASSETS,owner=io.owned,clock=time.monotonic):
 validate_batch(assets,out,raw)
 if not io.synthetic(out):io.verify();io.assert_launch_permit()
 io.local(out).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=720));io.write(out+'/plan.json',dict(assets=assets,max_GETs=6,no_redirect_retry_substitution=True));done=[];reason='ALL_SIX_READY';complete=True
 for i,a in enumerate(assets):
  left=720-(clock()-begin)
  if left<=0:complete=False;reason='DEADLINE';break
  ready=item(out+f'/{i:02}',raw+f'/{i:02}',a,owner=owner,budget=min(120,left));done.append(i)
  if not ready:complete=False;reason='PARTIAL_REQUIRED_ITEM_STAGE';break
  if not io.read(out+f'/{i:02}/byte_result.json')['value']['ready']:reason='COMPLETE_SOURCE_REFUSAL';break
 seconds=clock()-begin
 if seconds>720:complete=False;reason='DEADLINE'
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,required_stages_complete=complete,items=done,stop_reason=reason,unrequested=list(range(len(done),6)),all_owned_children_ended=all(io.read(out+f'/{i:02}/summary.json')['all_owned_children_ended'] for i in done),request_redirect_retry_substitution_archive_parse_install_model_native=0))
 return complete

if __name__=='__main__':raise RuntimeError('actual GETs require explicit scoped authorized launcher')
