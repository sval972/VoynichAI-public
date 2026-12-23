from pathlib import Path
import sys,os,time,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1045_io as io
from tools import E1045_data as data
from tools.E1039_writer import Writer

def desc(path,receipt):return dict(path=path,receipt=receipt,path_SHA256=io.sha(path),receipt_SHA256=io.sha(receipt))
def terminal(writer,path,status):
 r=writer.receipt()
 if r['status']=='INCOMPLETE_CONTAINER':status='CONTRACT_REFUSAL'
 elif status!='COMPLETE':r['status']='INCOMPLETE_SOURCE_PARSE'
 io.write(path,r);return desc(writer.path if hasattr(writer,'path')else'',path),status
def ledger_end(writer,path,receipt_path,status):
 r=writer.receipt()
 if r['status']=='INCOMPLETE_CONTAINER':status='CONTRACT_REFUSAL'
 elif status!='COMPLETE':r['status']='INCOMPLETE_SOURCE_PARSE'
 io.write(receipt_path,r);return desc(path,receipt_path),status

def run(role,config,dest,owned=False):
 c=io.read(config);p=c['problem'];fault=c.get('faults',{}).get(role)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and dest==io.BASE+'/run/'+role+'.json'
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 io.validate(p,owned);from importlib import import_module
 model=import_module('tools.E1045_geometry_'+role);stem=dest[:-5];pref=data.empty_preflight();headers=[];status='COMPLETE';error=None;descriptors={};domain=totals=second=None;feature_runs=prediction_runs=0
 path=stem+'_preflight.jsonl.gz';w=Writer(path,p)
 try:
  for row,groups in data.records(p,role):
   d=model.describe(groups);w.add(data.preflight_row(row,d));headers.append(data.header(row));pref['records']+=1;pref['groups']+=d['group_count'];pref['model_segments']+=d['model_segments'];pref['logical_cells']+=d['logical_cells']
  data.finish_preflight(pref,headers,owned)
 except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e))
 descriptors['preflight'],status=ledger_end(w,path,stem+'_preflight_receipt.json',status)
 if status=='COMPLETE'and(pref['logical_cells']>p['logical_cell_cap']or pref['logical_distances']>p['logical_distance_cap']):status='CENSORED_LOGICAL_BUDGET'
 if status=='COMPLETE':
  path=stem+'_features.jsonl.gz';w=Writer(path,p);domain=dict(supported=0,unsupported=0)
  try:
   io.after(p)
   for row,groups in data.records(p,role):
    bits=model.feature(groups);f=data.feature_row(row,bits);w.add(f);domain['supported'if bits is not None else'unsupported']+=1;feature_runs+=1
  except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e))
  descriptors['features'],status=ledger_end(w,path,stem+'_features_receipt.json',status)
 if status=='COMPLETE':
  path=stem+'_predictions.jsonl.gz';w=Writer(path,p);totals=data.empty_predictions()
  try:
   features=data.load_features(descriptors['features']['path'],io.read(descriptors['features']['receipt']),p);labels=sorted({r['header'][0]for r in features});cycle={label:labels[(i+1)%len(labels)]for i,label in enumerate(labels)}
   for i in range(len(features)):
    row=model.prediction(i,features,cycle)
    if fault=='minimum_self'and i==0:row['minimum_mask_hex']=(1).to_bytes((len(features)+7)//8,'little').hex()
    w.add(row);data.add_prediction(totals,row,features[i]['domain']);prediction_runs+=1
   second=data.secondary(p,role,features,model)
  except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e))
  descriptors['predictions'],status=ledger_end(w,path,stem+'_predictions_receipt.json',status)
 try:io.after(p);unchanged=True
 except Exception:unchanged=False
 value=None if status=='CONTRACT_REFUSAL'else data.projection(pref,domain if status=='COMPLETE'else None,totals if status=='COMPLETE'else None,second if status=='COMPLETE'else None)
 if fault=='disagreement'and value is not None:value=dict(value,primary='OWNED_FAULT')
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=value,ledgers=descriptors,feature_records_evaluated=feature_runs,prediction_records_evaluated=prediction_runs,inputs_identity_after=unchanged,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
