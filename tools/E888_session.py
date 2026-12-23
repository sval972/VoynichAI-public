"""Shared fixed-runtime bootstrap/audit; tensor algorithms remain separate."""
from pathlib import Path
import sys,importlib
from tools import E888_io as io
from tools.E883_runtime import fixed_path,metadata,record_primary,module_files
from tools.E880_policy import Policy,redirect
from tools.E877_null_sink import Admission
from tools.E883_adapter import VersionSlot
def begin(reg,inventory,prefix,out,extra_reads):
 sites=reg['ordered_canonical_sites'];environment=redirect(Path(prefix).parent/'runtime_environment');fixed_path(sites);index={r['path'].casefold():r for r in inventory['unique_files']};sink=Admission();root=io.local(out)
 policy=Policy(io.R,[root,Path(prefix),Path(prefix).parent/'runtime_environment'],read_roots=[io.R/'tools',*sites,root,Path(prefix),Path(prefix).parent/'runtime_environment'],read_files=[io.local(p) for p in extra_reads],null_sink=sink,limits=reg);started=io.now();policy.install();platform=importlib.import_module('platform');adapter=VersionSlot(platform,reg,lambda:policy.current_stage)
 return dict(reg=reg,index=index,sites=sites,policy=policy,sink=sink,adapter=adapter,execution_start_utc=started,source_cache_prefix=str(prefix),cache_environment=environment,distribution_metadata=[],primary_imports=[],stage_ledger=[])
def stage(ctx,name):ctx['policy'].current_stage=name;ctx['stage_ledger'].append(dict(stage=name,utc=io.now()))
def imports(ctx):
 stage(ctx,'METADATA');ctx['distribution_metadata']=metadata(ctx['reg']);modules={}
 for target in ctx['reg']['primary_imports']:
  stage(ctx,'IMPORT:'+target['module']);module=importlib.import_module(target['module']);modules[target['module']]=module;record_primary(module,target,ctx['index'],ctx['primary_imports'])
 torch=modules['torch'];torch.set_num_threads(1);torch.set_num_interop_threads(1);return modules
def finish(ctx):
 stage(ctx,'LOADED_MODULE_ENUMERATION');rows=[];diagnostic=None
 try:rows=module_files(ctx['index'],ctx['sites'])
 except (OSError,RuntimeError,ValueError):diagnostic='MODULE_LEDGER_REFUSED'
 policy=ctx['policy'];sink=ctx['sink'];return dict(execution_start_utc=ctx['execution_start_utc'],distribution_metadata=ctx['distribution_metadata'],primary_imports=ctx['primary_imports'],loaded_module_files=rows,module_ledger_diagnostic=diagnostic,stage_ledger=ctx['stage_ledger'],adapter=ctx['adapter'].snapshot(),denied_audit_attempts=policy.denied,process_observations=policy.process_observations,process_observation_overflow_count=policy.process_observation_overflow_count,null_sink_initial=sink.initial,allowed_null_opens=sink.allowed,source_cache_prefix=ctx['source_cache_prefix'],source_cache_pyc_count=len(list(Path(ctx['source_cache_prefix']).rglob('*.pyc'))),cache_environment=ctx['cache_environment'],actual_sys_path=list(sys.path),isolated_no_site_no_bytecode=bool(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode))
