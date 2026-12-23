from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E957_io as io
POS='HORAE_LSv2 10.5281/zenodo.16919911\nCurrent physical paragraphs are annotated. Current eligible training subset.'
NEG='HORAE-LSv2 10.5281/zenodo.16919911\nCurrent text regions and model training.'
def envelope(body=POS):return dict(index=0,call_args=io.read('data/metadata/E957_tool_plan.json')['calls'][0],tool_raised=False,started_utc='2026-10-21T00:00:00+00:00',finished_utc='2026-10-21T00:00:01+00:00',return_value=body)
def decisions(kind='positive'):
 d=dict(assessable=kind!='unassessed',claims=[],observations=['Owned artificial fixture only.'],inferences=[],unknowns=['Owned unassessed control.']if kind=='unassessed'else[],public_native_text_example_observed=kind=='quarantine')
 if kind!='unassessed':
  for field,lit,ab,scope in [('ANNOTATION_MEANING','text regions'if kind=='negative'else'physical paragraphs','LAYOUT_REGIONS'if kind=='negative'else'PHYSICAL_PARAGRAPHS','CURRENT_HORAE_ANNOTATIONS'),('ROLE_TRAIN','model training'if kind=='negative'else'eligible training','UNKNOWN','CURRENT_RECORD_GENERAL'if kind=='negative'else'CURRENT_HORAE_ANNOTATIONS')]:d['claims'].append(dict(field=field,literal=lit,abstraction=ab,scope=scope,interpretation='Owned control interpretation.',confidence='HIGH'))
 return d
def window_inputs(stem,kind='positive'):
 io.local(stem).mkdir(parents=True,exist_ok=False);e=envelope(NEG if kind=='negative'else POS)
 if kind=='refusal':e['index']=True
 if kind=='tool_exception':e['tool_raised']=True
 io.write(stem+'/source.json',e);c=stem+'/window_config.json';io.write(c,dict(source_path=stem+'/source.json',tool_plan_path='data/metadata/E957_tool_plan.json'));return c,stem+'/window',stem+'/window_audit.json'
def reading_and_static(stem,audit,kind='positive'):
 a=io.read(audit);assert a['window_ready'];p=a['metadata']['projection'];proj=stem+'/owned_projection.txt';io.local(proj).open('xb').write(json.dumps(p,ensure_ascii=True).encode('ascii'))
 intent=stem+'/reading_intent.json';ret=stem+'/reading_return.json';n=len(io.local(proj).read_bytes().decode('ascii'));io.write(intent,dict(window_audit_SHA256=io.sha(audit),projection_path=proj,projection_SHA256=io.sha(proj),projection_scalars=n,source_window_scalars=p['window_scalars'],one_common_window=True,original_once=True,owned_reading_surrogate=True));io.write(ret,dict(status='COMPLETE_WINDOW',original_once=True,intent_SHA256=io.sha(intent),projection_SHA256=io.sha(proj),projection_scalars=n,source_window_scalars=p['window_scalars'],owned_reading_surrogate=True))
 dec=stem+'/decisions.json';io.write(dec,decisions('unassessed'if kind=='tool_exception'else kind));c=dict(window_audit_path=audit,reading_intent_path=intent,reading_return_path=ret,decisions_path=dec,ledger_path=stem+'/ledger.json',runtime_config_path=stem+'/claim_config.json',out=stem+'/claims',dest=stem+'/final.json');static=stem+'/static.json';io.write(static,c);return static,c
def fresh(script,args,stem,expect=0):
 t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/'+script,*args],stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and (t['returncode']==0 if expect==0 else t['returncode']!=0);return t
