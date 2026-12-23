"""One bounded repository evidence frame; never imports legacy code or opens corpus."""
from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
from tools.E960_identity_A import resolve as A
from tools.E960_identity_B import resolve as B
CODE=['src/corpus/ivtff.py','src/statistics/baselines.py','tools/run_baselines.py']
def make(config):
 c=io.read(config);assert set(c)=={'version','mode','spec_path','out','fixture_inputs'}and c['version']=='E960_FRAME_CONFIG_V1'and c['mode']in ['actual','qualification'];fixture=c['mode']=='qualification';out=c['out'];before=io.sha(config)
 if fixture:
  assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,c['spec_path'],out,c['fixture_inputs']]);paths=io.read(c['fixture_inputs']);assert set(paths)=={'mapping','aggregate','artifact','current','historical','fail_git_index'}
  assert len(paths['current'])==len(paths['historical'])==3 and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [paths['mapping'],paths['aggregate'],paths['artifact'],*paths['current'],*paths['historical']])
 else:
  io.permit();assert config==io.BASE+'/frame_config.json'and c==dict(version='E960_FRAME_CONFIG_V1',mode='actual',spec_path='data/metadata/E960_main_spec.json',out=io.BASE+'/raw',fixture_inputs=None);s=io.read(c['spec_path']);assert s['code_paths']==CODE and s['old_prefix']=='4205e51'and s['maximum_map_rows']==490 and s['maximum_blob_bytes']==2**20 and s['maximum_frame_bytes']==8*2**20;paths=dict(mapping=s['mapping_path'],aggregate=s['aggregate_path'],artifact=s['artifact_manifest_path'],current=CODE)
 io.local(out).mkdir(exist_ok=False);origin=dict(utc=io.now(),preparation_pid=os.getpid(),parent_pid=os.getppid(),mode=c['mode'],config_SHA256=before,source_hashes={},Git_calls=0,provenance_is_derived_JSON_projection_not_original_source_bytes=True,not_independent_documentary_witnesses=True)
 def copyraw(source,dest):
  p=io.local(source);assert p.stat().st_size<=2**20;data=p.read_bytes();io.local(out+'/'+dest).open('xb').write(data);origin['source_hashes'][source]=io.sha(source);return data
 mapping=copyraw(paths['mapping'],'map.csv');resolved=None;status='CONTRACT_REFUSAL';aggregate_hash=None
 try:resolved=A(mapping);assert resolved==B(mapping)
 except(ValueError,TypeError,UnicodeError):pass
 else:
  if resolved['selected']is None:status='MAP_UNASSESSED'
  else:
   aggregate=io.local(paths['aggregate']).read_bytes();assert len(aggregate)<=2**20;value=io.decode(aggregate);io.write(out+'/provenance.json',value['provenance']);aggregate_hash=io.sha(paths['aggregate']);origin['source_hashes'][paths['aggregate']]=aggregate_hash;copyraw(paths['artifact'],'artifact.json')
   pair=resolved['selected']
   for i,path in enumerate(CODE):
    copyraw(paths['current'][i],f'current_{i}.bin');stem=out+f'/git_{i}'
    if fixture:
     command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E960_fixture_git_worker.py',paths['historical'][i]]
     if paths['fail_git_index']==i:command=[io.WORKER,'-I','-S','-B','-c','raise SystemExit(7)']
    else:command=[io.read(io.FREEZE)['git_executable'],'show',pair['new_commit']+':'+path]
    t=io.owned(command,stem,20);io.write(stem+'_terminal.json',t);origin['Git_calls']+=1;assert t['returncode']==0 and t['child_ended']and not t['timeout']and io.local(t['stdout_raw']['path']).stat().st_size<=2**20
   status='READY'
 io.write(out+'/origin.json',origin);files={p.name:io.sha(p.relative_to(R))for p in io.local(out).iterdir()if p.is_file()};assert sum(p.stat().st_size for p in io.local(out).iterdir())<8*2**20
 frame=dict(version='E960_FRAME_V1',status=status,resolution=resolved,aggregate_SHA256=aggregate_hash,code_paths=CODE,bindings=files);io.write(out+'/frame.json',frame);assert io.sha(config)==before;return frame
if __name__=='__main__':make(sys.argv[1]);print('E960 one local repository evidence frame retained; no legacy execution or corpus open.')
