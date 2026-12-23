from pathlib import Path
import sys,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
CODE=['src/corpus/ivtff.py','src/statistics/baselines.py','tools/run_baselines.py'];OTHER=['data/metadata/folio_split.json','data/processed/loci.jsonl','experiments/E002_line_position_protocol.md'];OLD='4205e51'+'1'*33;NEW='2'*40
def fixtures(stem,kind='positive'):
 io.local(stem).mkdir(parents=True,exist_ok=False);base=stem+'/inputs';io.local(base).mkdir();codes=[b'# owned parser\n',b'# owned baseline\n',b'# owned runner\n'];current=codes[:];historical=codes[:]
 if kind=='mismatch':historical[1]+=b'# changed snapshot\n'
 if kind=='current_changed':current[0]=current[0].replace(b'\n',b'\r\n')
 if kind=='CRLF_mismatch':historical=[v.replace(b'\n',b'\r\n')for v in historical]
 mapping=('old_commit,new_commit\n'+OLD+','+NEW+'\n').encode('ascii')
 if kind=='unmatched':mapping=mapping.replace(OLD.encode(),('a'*40).encode())
 if kind=='ambiguous':mapping+=('4205e51'+'3'*33+','+'4'*40+'\n').encode()
 if kind=='malformed_map':mapping=b'new_commit,old_commit\n'+mapping.split(b'\n',1)[1]
 io.local(base+'/map.csv').open('xb').write(mapping);p=dict(created_at='2026-01-01T00:00:00Z',python='owned fixture',split='train',seed={'opaque':'not interpreted'},protocol=OTHER[2],hashes={**{path:hashlib.sha256(raw).hexdigest()for path,raw in zip(CODE,codes)},**{path:'0'*64 for path in OTHER}})
 if kind=='bad_split':p['split']='validation'
 if kind=='unknown_hash_path':p['hashes']['data/raw/never_open_native.txt']=p['hashes'].pop(CODE[0])
 if kind=='bad_hash':p['hashes'][CODE[0]]='x'*64
 aggregate=base+'/aggregate.json';io.write(aggregate,dict(provenance=p,unexposed_owned_payload='This is invented metadata; no manuscript words.'));artifact=base+'/artifact.json';m=dict(source_result='results/E002_training_baselines.json',source_result_sha256=io.sha(aggregate),line_metrics_file='results/E002_training_line_metrics.csv',line_metrics_sha256='0'*64,rows=3,controls='results/E002_controls.json',unit_test_log='logs/pipeline_tests.log',note='Owned marker-presence fixture.')
 if kind=='artifact_link':m['source_result_sha256']='f'*64
 io.write(artifact,m);cur=[];hist=[]
 for i in range(3):
  a=base+f'/current_{i}.bin';b=base+f'/historical_{i}.bin';io.local(a).open('xb').write(current[i]);io.local(b).open('xb').write(historical[i]);cur.append(a);hist.append(b)
 manifest=base+'/fixture_inputs.json';io.write(manifest,dict(mapping=base+'/map.csv',aggregate=aggregate,artifact=artifact,current=cur,historical=hist,fail_git_index=1 if kind=='git_failure'else None));spec=base+'/spec.json';io.write(spec,dict(owned=True));config=stem+'/frame_config.json';raw=stem+'/raw';io.write(config,dict(version='E960_FRAME_CONFIG_V1',mode='qualification',spec_path=spec,out=raw,fixture_inputs=manifest));final=stem+'/final_config.json';out=stem+'/run';dest=stem+'/final.json';io.write(final,dict(version='E960_IMMUTABLE_OUTER_V1',source=raw+'/frame.json',out=out,dest=dest));return dict(frame_config=config,final_config=final,frame=raw+'/frame.json',raw=raw,out=out,dest=dest)
def fresh(script,args,stem,success=True):
 t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/'+script,*args],stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0 if success else t['returncode']!=0);return t
