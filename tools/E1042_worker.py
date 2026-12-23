from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1042_io as io
from tools.E1039_writer import Writer
from tools.E1042_data import records,preflight_row,empty_preflight,add_preflight,empty_geometry,add_geometry,projection
def finish_writer(writer,status):
 r=writer.receipt()
 if r['status']=='INCOMPLETE_CONTAINER':return r,'CONTRACT_REFUSAL'
 if status=='CONTRACT_REFUSAL':r['status']='INCOMPLETE_SOURCE_PARSE'
 return r,status
def run(role,config,dest,owned=False):
 c=io.read(config);p=c['problem'];fault=c.get('faults',{}).get(role)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and dest==io.BASE+'/run/'+role+'.json'
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 io.validate(p,owned);from importlib import import_module
 model=import_module('tools.E1042_geometry_'+role);stem=dest[:-5];pp=stem+'_preflight.jsonl.gz';pw=Writer(pp,p);status='COMPLETE';error=None;preflight=empty_preflight();geometry=None;gp=gr=None;executed=0;selected=None;construction=None
 try:
  for row,groups in records(p,role):d=model.describe(groups);pw.add(preflight_row(row,d));add_preflight(preflight,d)
 except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e))
 pr,status=finish_writer(pw,status);prp=stem+'_preflight_receipt.json';io.write(prp,pr);pd=dict(path=pp,receipt=prp,path_SHA256=io.sha(pp),receipt_SHA256=io.sha(prp))
 if pr['status']=='INCOMPLETE_CONTAINER':error=dict(type='CompressedCap',phase='preflight',condition='compressed_ledger_cap')
 if status=='COMPLETE':
  if preflight['logical_pairs']>p['logical_pair_cap']:status='CENSORED_LOGICAL_PAIR_BUDGET'
  else:
   gp=stem+'_graphs.jsonl.gz';gw=Writer(gp,p);totals=empty_geometry()
   try:
    io.after(p)
    for row,groups in records(p,role):
     g=model.incidence(groups);gw.add(dict(ordinal=row['ordinal'],source_record_SHA256=preflight_row(row,model.describe(groups))['source_record_SHA256'],**g));add_geometry(totals,g);executed+=1
     if selected is None and g['first_witness']is not None:selected=(row,groups,g['first_witness'])
    assert executed==p['expected_records'];geometry=totals
   except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e));geometry=None
   gr,status=finish_writer(gw,status)
   if gr['status']=='INCOMPLETE_CONTAINER':error=dict(type='CompressedCap',phase='geometry',condition='compressed_ledger_cap')
   if status!='COMPLETE':geometry=None
   grp=stem+'_graphs_receipt.json';io.write(grp,gr);gd=dict(path=gp,receipt=grp,path_SHA256=io.sha(gp),receipt_SHA256=io.sha(grp))
   if status=='COMPLETE'and selected is not None:
    from tools.E1042_control import execute
    try:construction=execute(*selected,p,stem,role)
    except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e));geometry=None
 try:io.after(p);unchanged=True
 except Exception:unchanged=False
 value=None if status=='CONTRACT_REFUSAL'else projection(preflight,geometry,construction)
 if fault=='disagreement'and value is not None:value=dict(value,primary='OWNED_FAULT')
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=value,preflight=pd,graphs=None if gp is None else gd,construction=construction,geometry_records_evaluated=executed,inputs_identity_after=unchanged,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
