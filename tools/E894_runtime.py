from tools import E894_io as io
from tools.E894_contract import projection
from tools.E893_check import worker
def execute(documents,reg,mode,synthetic=False):
 if mode=='producer':from tools.E894_producer import trace
 else:from tools.E894_reference import trace
 config=documents['configuration'];rows=[]
 for role in ['producer','reference']:
  receipt=documents[role];assert receipt['mode']==role;value=receipt['value'];result=trace(lambda:worker(value,config,reg['original_run_root'],role,synthetic),io.local(reg['original_checker_path']),reg['key_whitelist'],reg['trace_event_cap']);rows.append(dict(role=role,**result))
 return dict(ready=True,diagnostic=None,projection=projection(rows,config),original_validator_unmodified=True,no_target_import_model_or_pixel_decode=True)
