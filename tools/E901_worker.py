"""Fresh stdlib actor, finite admitted reads and one own JSON output."""
from pathlib import Path
import sys,os,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_read_policy import make_policy
role=sys.argv[1]
assert role in ['producer','reference']
reg_path=R/'data/metadata/E901_preregistration.json'
reg=json.loads(reg_path.read_bytes())
output=R/('results/E901/v1/run/'+role+'.json')
assert not output.exists()
implementation=R/('tools/E901_'+role+'.py')
allowed={reg_path.resolve(),implementation.resolve(),Path(__file__).resolve()}
allowed.update((R/p).resolve() for p in reg['metadata_inputs'])
stdlib=Path(sys.base_prefix).resolve()/'Lib'
audit,denied,opened=make_policy(allowed,output,stdlib)
sys.addaudithook(audit)
if role=='producer':from tools.E901_producer import evaluate
else:from tools.E901_reference import evaluate
inputs={};hashes={}
for key,p in zip(['split','yale','registration','exposure','reuse','acquisition','validation','seal'],reg['metadata_inputs']):
    b=(R/p).read_bytes();h=hashlib.sha256(b).hexdigest();assert h==reg['bindings'][p]
    hashes[p]=h;inputs[key]=json.loads(b)
result=evaluate(inputs,hashes)
for p,h in hashes.items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h
result.update(role=role,pid=os.getpid(),metadata_hashes=hashes,denied_events=denied,
    admitted_project_reads=sorted({p.relative_to(R).as_posix() for p in opened}),raw_image_or_corpus_reads=0,
    read_policy_is_python_audit_not_OS_isolation=True)
with output.open('x',encoding='utf8',newline='\n') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
