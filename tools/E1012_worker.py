from pathlib import Path
import sys,os,time,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1012_io as io
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==dict(inputs=io.read(io.SPEC)['inputs'],expected=[105,105])
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 decode=import_module('tools.E1012_decode_'+role).decode;assets=dest[:-5]+'_assets';io.local(assets).mkdir();ledger=dest[:-5]+'_ledger.jsonl';records=[];private=[];total=0;status='COMPLETE';error=None
 try:
  with io.local(ledger).open('xb') as output:
   for ordinal,e in enumerate(c['inputs'][role]):
    assert e['ordinal']==ordinal and e['slot']==0 and io.local(e['path']).stat().st_size==e['bytes']<=65536 and io.sha(e['path'])==e['SHA256'];raw=io.local(e['path']).read_bytes();expected=None if c['expected'] is None else tuple(c['expected']);v=decode(raw,expected);assert io.sha(e['path'])==e['SHA256'];row=dict(ordinal=ordinal,source_bytes=e['bytes'],source_SHA256=e['SHA256'],condition=v['condition'],width=None,height=None,zeros=None,ones=None,plane_SHA256=None,plane_bytes=None);detail=dict(ordinal=ordinal,error=v['error'])
    if v['condition'] is True:
     plane=v['plane'];assert len(plane)==v['width']*v['height'] and set(plane)<={0,1};total+=len(plane)
     if total>128*1024:raise io.Unsupported('total_sample_bytes')
     for suffix,key in [('plane','plane'),('packed','packed'),('filters','filters')]:io.local(assets+'/'+str(ordinal)+'_'+suffix+'.bin').open('xb').write(v[key])
     row.update(width=v['width'],height=v['height'],zeros=plane.count(0),ones=plane.count(1),plane_SHA256=hashlib.sha256(plane).hexdigest(),plane_bytes=len(plane));detail.update(packed_bytes=len(v['packed']),packed_SHA256=hashlib.sha256(v['packed']).hexdigest(),filter_bytes=len(v['filters']),filter_SHA256=hashlib.sha256(v['filters']).hexdigest())
    b=io.canonical(row)
    if output.tell()+len(b)>2**20:output.write(b[:2**20+1-output.tell()]);raise io.Unsupported('ledger_bytes')
    output.write(b);records.append(row);private.append(detail)
  assert len(records)==8
 except (AssertionError,OSError,ValueError,io.Unsupported) as e:status='UNAVAILABLE';error=dict(kind=type(e).__name__,detail=str(e))
 if fault=='ledger_mutation':
  with io.local(ledger).open('ab') as f:f.write(b'owned')
 if fault=='ledger_truncation':
  with io.local(ledger).open('r+b') as f:f.truncate(max(0,io.local(ledger).stat().st_size-1))
 if fault=='ledger_cap':
  with io.local(ledger).open('ab') as f:f.write(b'X'*(2**20+1-io.local(ledger).stat().st_size))
 flags=[r['condition'] for r in records];primary=None if status!='COMPLETE' or None in flags else all(flags);secondary=None if primary is not True else all(r['zeros']>0 and r['ones']>0 for r in records)
 projection=dict(primary=primary,secondary=secondary,documents=records)
 if fault=='disagreement':projection['secondary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=ledger,bytes=io.local(ledger).stat().st_size,SHA256=io.sha(ledger)),assets=assets,private_details=private,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
