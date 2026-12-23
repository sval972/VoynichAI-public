from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1097_io as io
from tools.E1097_process_contract import check
assert io.verify(io.OWNED);check('OWNED');root=io.BASE+'/OWNED';g='logs/storage_resume_2026_10_03/OP_E1097_owned_whole_worker_v1_guard.json';cases=1;ledger=[]
changes=[(root+'/result.json',['pid'],True),(root+'/result.json',['primary'],1),(root+'/result.json',['complete'],1),(root+'/result.json',['manifest_SHA256'],'0'*64),(root+'/result.json',['profile_SHA256'],'0'*64),(root+'/result.json',['gate','callback_entries'],True),(root+'/result.json',['gate','value','real_source_GETs'],True),(root+'/result.json',['gate','selected_file_trace'],[]),(root+'/worker_terminal.json',['normal_worker_end'],1),(root+'/worker_terminal.json',['result_SHA256'],'0'*64),(root+'/worker_terminal.json',['record_SHA256'],'0'*64),(root+'_intent.json',['pid'],1),(root+'_intent.json',['parent_pid'],True),(g,['worker_returncode'],True),(g,['worker_returncode'],1),(g,['worker_pid'],True),(g,['finished_utc'],'2020-01-01T00:00:00+00:00'),(g,['script'],'OTHER'),(root+'/original_tool_chain.json',['invocations'],[]),(root+'/record.json',['uncertainty','integer_count'],True),(root+'/record.json',['retention','header_pairs'],[])]
for path,keys,val in changes:
    z=copy.deepcopy(io.read(path));q=z
    for k in keys[:-1]:q=q[k]
    q[keys[-1]]=val
    try:check('OWNED',{path:z});accepted=True
    except Exception:accepted=False
    assert not accepted,(path,keys);cases+=1;ledger.append(dict(path=path,keys=keys,refused=True))
io.write('data/metadata/E1097_process_qualification.json',dict(utc=io.now(),status='PASS',checks=cases,actual_whole_worker_pass=True,full_mutation_ledger=ledger,no_measured_trial_yet=True,bindings={p:io.sha(p) for p in ['tools/E1097_process_contract.py','tools/qualify_E1097_process_OP.py',root+'/result.json',root+'/record.json',root+'/worker_terminal.json',root+'/original_tool_chain.json',root+'_intent.json',g]}));print('E1097 complete fresh worker/terminal plus strict process mutations PASS',cases,'checks; measured trial pending.')
