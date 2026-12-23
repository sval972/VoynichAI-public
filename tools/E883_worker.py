# Set a fresh cache prefix before importing ANY research/target source module.
from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E883/v1/qualification');prefix=(destination.parent/(mode+'_source_cache')) if qualification else R/'cache/E883'/(mode+'_source_cache');assert prefix.is_relative_to(R) and not prefix.exists();prefix.mkdir(parents=True);assert not list(prefix.iterdir());sys.pycache_prefix=str(prefix)
sys.path.insert(0,str(R));from tools import E883_io as io
if qualification:assert io.synthetic(source)
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit()
if qualification:
 inputs=io.read(source)['inputs'];reg=inputs['reg'];inventory=inputs['inventory']
else:reg=io.read(io.REG);inventory=io.inventory()
if mode=='producer':
 if qualification:
  from tools.E883_fixtures import runtime_value
  value=runtime_value(inputs,str(prefix),str(destination.parent.relative_to(R)).replace('\\','/'))
 else:
  from tools.E883_runtime import execute
  value=execute(reg,inventory,str(prefix))
else:
 from tools.E883_reference_checks import verify_value
 folder=str(destination.parent.relative_to(R)).replace('\\','/');producer_receipt=io.read(folder+'/producer.json');producer=producer_receipt['value'];definition=None
 if qualification:
  from tools.E883_reference import table
  definition=table(io.local(inputs['synthetic_BPE_plain']).read_bytes(),0)
 value=verify_value(producer,reg,inventory,folder,definition)
 from tools.E883_adapter_reference import verify
 stages=producer['stage_ledger']
 value['adapter_verification']=verify(producer['adapter'],reg,producer_receipt['pid'],producer['execution_start_utc'],producer_receipt['utc'],stages,synthetic=qualification)
 assert not any(n in sys.modules for n in ['torch','torchvision','open_clip','timm','numpy','PIL','safetensors','sentencepiece'])
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=io.sha(source),value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True));print('E883 '+mode+' receipt complete')
