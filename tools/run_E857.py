from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E857_io as io,E857_contract as p
def pipeline(out,raw,asset=p.ASSET,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):assert out==io.BASE+'/run' and raw==io.RAW;io.verify();io.assert_launch_permit()
 profile=dict(asset=asset,max_GETs=1,no_redirect_retry=True,SYNTHETIC=io.synthetic(out));p.plan(profile,out,raw);io.local(out).mkdir();io.local(raw).mkdir(parents=True);begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=120));io.write(out+'/plan.json',profile);children=[];complete=False;pre=None;native=None
 left=120-(clock()-begin)
 if left>0:
  s=owner([io.WORKER,'-X','utf8','tools/E857_request.py',out,raw],out+'/network_00',min(90,left));io.write(out+'/network_00_supervisor.json',s);children.append('network_00')
  if s['returncode']==0 and not s['timeout'] and s['child_ended'] and io.local(out+'/receipt_00.json').is_file():
   r=io.read(out+'/receipt_00.json');b=io.local(r['body_path']).read_bytes() if r['body_path']is not None else b'';pre=p.precheck(r,b,asset);io.write(out+'/producer_bytecheck.json',dict(utc=io.now(),value=pre));complete=True
   if pre['eligible_for_native']:
    left=120-(clock()-begin);complete=False
    if left>0:
     t=owner([p.CERTUTIL,'-hashfile',str(io.local(raw+'/00_entity.bin')),'SHA256'],out+'/native_SHA256',min(10,left));io.write(out+'/native_SHA256_supervisor.json',t);children.append('native_SHA256')
     if t['returncode']==0 and not t['timeout'] and t['child_ended']:
      try:native=p.parse_native(io.local(t['stdout_raw']['path']).read_bytes())
      except ValueError:pass
      else:complete=True
   if complete:
    edition=raw+'/'+asset['filename'];result=p.finish(pre,native,asset,edition)
    if result['ready']:io.local(edition).open('xb').write(b)
    io.write(out+'/byte_result.json',dict(utc=io.now(),value=result))
 seconds=clock()-begin;complete=complete and seconds<=120
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,required_stages_complete=complete,children=children,all_owned_children_ended=all(io.read(out+'/'+n+'_supervisor.json')['child_ended'] for n in children),max_GETs=1,redirects_retries_ZIP_parse_code_install_model_native=0));return complete
if __name__=='__main__':print(json.dumps(dict(complete=pipeline(io.BASE+'/run',io.RAW))))
