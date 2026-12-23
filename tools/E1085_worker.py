from pathlib import Path
import sys,os,importlib,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1085_io as io
role,config,dest=sys.argv[1:4];owned=sys.argv[4:]==['OWNED'];assert role in ['A','B'];c=io.read(config);s=io.read(io.SPEC)
if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
else:io.verify();io.guard('OP_E1085_launch_gate_v1');assert config==io.BASE+'/analysis_config.json'and dest==io.BASE+'/run/'+role+'.json'
fault=c.get('faults',{}).get(role)if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(2)
source=c['source'];assert io.local(source).stat().st_size==c['source_bytes']and io.sha(source)==c['source_SHA256'];io.packages();status='CONTRACT_REFUSAL';common=private=None;err=None
try:
    value=importlib.import_module('tools.E1085_pdf_'+role).inspect(io.local(source),s);common=value['common'];private=value['private'];status='COMPLETE'
except Exception as e:err=type(e).__name__
assert io.sha(source)==c['source_SHA256']
if fault=='private_inventory_mutation'and private is not None:
 private=__import__('copy').deepcopy(private);private['pages'][0]['physical_PDF_page']=999
if fault=='valid_count_disagreement'and common is not None:
 private=__import__('copy').deepcopy(private);extra=__import__('copy').deepcopy(private['pages'][-1]);extra['physical_PDF_page']=common['page_count']+1;private['pages'].append(extra);common=dict(common,page_count=common['page_count']+1)
if fault=='disagreement'and common is not None:common=dict(common,page_count=common['page_count']+1)
payload=dict(status=status,common=common,private=private);assert len(json.dumps(payload,ensure_ascii=True).encode('ascii'))<=s['private_result_cap'];ledger=dest[:-5]+'_ledger.json';io.write(ledger,payload);io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,common=common,private_error_class=err,source_identity_after=True,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
