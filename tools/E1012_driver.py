from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1012_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==dict(inputs=io.read(io.SPEC)['inputs'],expected=[105,105])
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   args=[sys.executable,'-B','-X','utf8',str(R/'tools/E1012_worker.py'),role,config,dest]+(['OWNED'] if owned else []);child=subprocess.Popen(args,cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if owned and c.get('faults',{}).get(role)=='deadline' else 20)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  terminal=out+'/'+role+'_terminal.json';io.write(terminal,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=32768;actors.append(dict(role=role,result=dest,terminal=terminal,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  fault=c.get('faults',{}).get(role) if owned else None
  if fault in ['plane_missing','plane_mutation']:
   p=io.local(out+'/'+role+'_assets/0_plane.bin')
   if fault=='plane_missing':p.unlink()
   else:
    with p.open('ab') as f:f.write(b'owned')
  if fault=='file_missing':io.local(out+'/'+role+'_ledger.jsonl').unlink()
  if fault=='file_mutation':
   with io.local(out+'/'+role+'_ledger.jsonl').open('ab') as f:f.write(b'owned')
  if fault=='input_mutation':
   with io.local(c['inputs'][role][0]['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';projection=None;equal=None;planes_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT'
 elif values[0]['status']!='COMPLETE':P1='NOT_READY_INPUT_OR_OUTPUT_CONTRACT'
 else:
  try:
   full=[];all_planes=[]
   for v in values:
    e=v['ledger'];p=io.local(e['path']);assert p.is_relative_to(io.local(out)) and p.stat().st_size==e['bytes']<=2**20 and io.sha(e['path'])==e['SHA256'];raw=p.read_bytes();assert raw.endswith(b'\n');rows=[json.loads(b) for b in raw.splitlines(keepends=True)];assert len(rows)==8 and b''.join(io.canonical(r) for r in rows)==raw and rows==v['projection']['documents'];planes=[];total=0
    for ordinal,(r,source) in enumerate(zip(rows,c['inputs'][v['role']])):
     assert r['ordinal']==ordinal==source['ordinal'] and r['source_SHA256']==source['SHA256'] and r['source_bytes']==source['bytes'] and io.sha(source['path'])==source['SHA256'] and io.local(source['path']).stat().st_size==source['bytes'] and (r['condition'] is True or r['condition'] is False or r['condition'] is None)
     if r['condition'] is True:
      if c['expected'] is not None:assert [r['width'],r['height']]==c['expected']
      path=v['assets']+'/'+str(ordinal)+'_plane.bin';f=io.local(path);assert f.is_relative_to(io.local(out)) and f.stat().st_size==r['plane_bytes']==r['width']*r['height']<=16384 and io.sha(path)==r['plane_SHA256'];plane=f.read_bytes();assert set(plane)<={0,1} and plane.count(0)==r['zeros'] and plane.count(1)==r['ones'];planes.append(plane);total+=len(plane)
      detail=v['private_details'][ordinal]
      for suffix,key in [('packed','packed'),('filters','filter')]:
       extra=v['assets']+'/'+str(ordinal)+'_'+suffix+'.bin';assert io.local(extra).stat().st_size==detail[key+'_bytes'] and io.sha(extra)==detail[key+'_SHA256']
     else:planes.append(None)
    assert total<=128*1024;primary=None if any(r['condition'] is None for r in rows) else all(r['condition'] for r in rows);secondary=None if primary is not True else all(r['zeros']>0 and r['ones']>0 for r in rows);assert primary==v['projection']['primary'] and secondary==v['projection']['secondary'];full.append(raw);all_planes.append(planes)
   assert full[0]==full[1] and all_planes[0]==all_planes[1];equal=planes_equal=True;projection=values[0]['projection'];P1='EXACT_BINARY_SAMPLE_PLANES_READY_ONLY' if projection['primary'] is True else 'MEASURED_BINARY_DECODE_FAILURE' if projection['primary'] is False else 'NOT_READY_BINARY_DECODER_CONTRACT'
  except (AssertionError,OSError,ValueError,TypeError,KeyError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[e['path'] for entries in c['inputs'].values() for e in entries]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if projection is None else projection['secondary'],projection=projection,complete_ledgers_identical=equal,complete_valid_sample_planes_identical=planes_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,human_image_views=0,no_ink_physical_native_or_correspondence_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1012 complete pixel-plane audit ended; no source image displayed.')
