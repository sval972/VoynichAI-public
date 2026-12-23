from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def edit(name,fn):
 p=R/'tools'/name;old=p.read_text(encoding='utf8');new=fn(old);assert new!=old;ast.parse(new);p.write_bytes(new.encode('utf8'))
def runtime(s):
 s=s.replace(' try:\n  policy.current_stage'," from tools.E883_adapter import VersionSlot\n adapter=None\n try:\n  import platform\n  adapter=VersionSlot(platform,reg,lambda:policy.current_stage)\n  with adapter:\n   policy.current_stage",1)
 start=s.index('   policy.current_stage');end=s.index('\n except (ImportError',start)
 segment=s[start:end].splitlines();s=s[:start]+'\n'.join([segment[0]]+[' '+line for line in segment[1:]])+s[end:]
 s=s.replace(" policy.current_stage='LOADED_MODULE_ENUMERATION'"," result['adapter']=None if adapter is None else adapter.snapshot()\n policy.current_stage='LOADED_MODULE_ENUMERATION'",1)
 return s
edit('E883_runtime.py',runtime)
edit('E883_worker.py',lambda s:s.replace(" from tools.E883_observe_reference import verify_observations\n value['process_diagnosis']=verify_observations(producer,reg,producer_receipt['pid'],producer_receipt['utc'])"," from tools.E883_adapter_reference import verify\n stages=[('IMPORT:'+x['module']) if x['stage']=='IMPORT_STARTED' else x['stage'] for x in producer['stage_ledger']]\n value['adapter_verification']=verify(producer['adapter'],reg,producer_receipt['pid'],producer['execution_start_utc'],producer_receipt['utc'],stages,synthetic=qualification)"))
edit('E883_verify.py',lambda s:s.replace('BOUNDED_BLOCKED_PROCESS_DIAGNOSIS_COMPLETE','SCOPED_NO_SHELL_ADAPTER_AND_LIMITED_CPU_PROBES_PASS').replace('RUNTIME_NOT_READY_WHILE_PROCESS_DENIALS_REMAIN','CONFIGURED_COMPATIBILITY_VARIANT_NOT_UNMODIFIED_RUNTIME_OR_MODEL_READY'))
edit('audit_E883.py',lambda s:s.replace('diagnosis_is_not_full_runtime_readiness=True','configured_variant_not_unmodified_runtime_or_model_ready=True'))
print('E883 runtime interval and reference integration configured before qualification')
