from pathlib import Path
import sys,json,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E848_io as io,E848_contract as p,E848_reference as q,E848_reader as reader
from tools.E848_verify import check
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]
def fixture(n='README.md'):return dict(id='imageomics/bioclip',sha='a'*40,private=False,gated=False,siblings=[dict(rfilename=n)],cardData={'license':'SYNTHETIC_NOT_TERMS'})
def same(label,b):
 a=p.inspect(b);z=q.inspect(b);assert a==z,(label,a,z);cases.append(label);return a
for name,old,new in [('README.md',True,True),('.gitattributes',False,True),('dir/.hidden',False,True),('dir/a-b_c.1',True,True),('a'*192,True,True),('a'*193,True,False),('',False,False),('.',False,False),('..',False,False),('../a',False,False),('a/../b',False,False),('a//b',False,False),('/a',False,False),('a\\b',False,False),('a:b',False,False),('a b',False,False),('..hidden',False,False),('.-hidden',False,False),('a/./b',False,False),('r\u00e9adme',False,False),('a\x00b',False,False),('-a',False,False),('_a',False,False)]:
 a=same('path-'+str(len(cases)),json.dumps(fixture(name)).encode());assert a['predicates']['ORIGINAL_COMPONENT_RULE']==old and a['predicates']['REVISED_COMPONENT_RULE']==new
for key,value in [('id','OTHER'),('modelId','OTHER'),('private',0),('sha','A'*40),('gated',True),('siblings',[]),('siblings',[{'rfilename':'a'}]*2),('siblings',[False]),('siblings',{'rfilename':'a'})]:
 v=fixture('.gitattributes');v[key]=value;assert same('root-'+key+str(len(cases)),json.dumps(v).encode())['projection']is None
for b in [b'{',b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":1e999}',b'\xff',b'{"x":"\\ud800"}']:
 assert not same('badJSON-'+str(len(cases)),b)['strict_JSON']
v=fixture('.gitattributes');v['cardData']['license']='x'*4096;a=same('card-bound',json.dumps(v).encode());assert a['projection']['selected_card_metadata']['license']=='UNKNOWN_RAW_PRESERVED_FIELD_LIMIT';assert reader.text(a).isascii()
try:reader.text({'SYNTHETIC':'x'*10000})
except ValueError:cases.append('display-bound-refused')
else:raise AssertionError('bound')
# Actual source-free worker pipeline and verifier, with separate child processes.
src=OUT+'/synthetic_source.json';io.write(src,fixture('.gitattributes'));out=OUT+'/worker_run';io.local(out).mkdir();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=120));begin=time.monotonic()
for mode in ['producer','reference']:
 x=io.owned([io.WORKER,'-X','utf8','tools/E848_worker.py',mode,src,out+'/'+mode+'.json'],out+'/'+mode,30);io.write(out+'/'+mode+'_supervisor.json',x);assert x['returncode']==0 and x['child_ended'] and not x['timeout']
io.write(out+'/summary.json',dict(utc=io.now(),seconds=time.monotonic()-begin,complete=True,all_owned_children_ended=True,children=2,network_requests=0));assert check(out,src)['P0']=='PASS_SCOPED_PROVENANCE';cases.append('actual-worker-verifier-positive')
path=out+'/reference.json';v=io.read(path);io.local(path).rename(io.local(out+'/preserved_reference.json'));v['value']['projection']['foreign_model_revision']='b'*40;io.write(path,v)
try:check(out,src)
except AssertionError:cases.append('actual-corrupted-reference-rejected')
else:raise AssertionError('corruption')
# Missing, nonzero and deadline terminal branches are checked with explicitly synthetic receipts.
for mode in ['missing','failed','deadline']:
 base=OUT+'/stage_'+mode;io.local(base).mkdir();io.write(base+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=120));children=0
 if mode=='failed':
  cmd=[io.WORKER,'-X','utf8','tools/E848_worker.py','producer',src,base+'/producer.json'];x=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],base+'/producer',5);l=io.read(base+'/producer_launch.json');io.local(base+'/producer_launch.json').rename(io.local(base+'/original_launch.json'));l.update(command=cmd,SYNTHETIC=True);io.write(base+'/producer_launch.json',l);x.update(command=cmd,SYNTHETIC=True);io.write(base+'/producer_supervisor.json',x);children=1
 io.write(base+'/summary.json',dict(utc=io.now(),seconds=121 if mode=='deadline' else 0,complete=False,all_owned_children_ended=True,children=children,network_requests=0,SYNTHETIC=True));assert check(base,src)['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';cases.append('partial-'+mode)
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',0.1)]:
 x=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(label=='timeout') and (x['returncode']==0)==(label=='success');controls.append(dict(mode=label,returncode=x['returncode'],timeout=x['timeout'],child_ended=True))
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/reading_'+label;io.local(base).mkdir();io.write(base+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=base+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:
  with io.local(path).open('x',encoding='utf8') as f:json.dump(dict(status=label,note='Synthetic العربية 🙂 byte path.'),f,ensure_ascii=False)
 x=io.owned([io.WORKER,'-X','utf8','tools/record_E848_reading.py',base,path],base+'/child',10);io.write(base+'/terminal.json',x);assert x['child_ended'] and (x['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(dict(mode=label,returncode=x['returncode'],child_ended=True))
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_worker_and_corruption_cases=2,partial_branches=3,real_owned_process_controls=controls,actual_reader_cases=readers,real_network_requests=0));print(json.dumps(dict(status='PASS',checks=len(cases))))
