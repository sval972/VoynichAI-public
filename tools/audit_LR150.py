from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR150_reference import text,plan,assess
def main():
 read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
 sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
 bindings={}
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/LR150_'+name+'.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
 b='literature/notes/LR150';o='results/LR150/v1';reg=read('data/metadata/LR150_preregistration.json');freeze=read('data/metadata/LR150_code_freeze.json')
 i=read(b+'/00_intent.json');r=read(b+'/00_return.json');d=read(b+'/observations.json');e=read(o+'/evidence_freeze.json')
 assert plan(i['args']) and i['args']==r['args']==reg['args'] and i['kind']==r['kind']=='search' and r['source_tool']=='web.run'
 assert freeze['utc']<i['utc']<=r['utc']<=d['utc']<e['utc'] and e['closed']
 s,w=text(r['tool_result']);a=assess(s,d);assert d['decision']==a and d['wrapper']==w
 assert d['zero_opens'] is True and d['single_observer'] is True and d['source_or_rules_admitted'] is False
 for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
 for tag in ['LR150_registration_v1','LR150_qualification_v1','LR150_freeze_v1','LR150_prepare_v1','OP_LR150_evidence_freeze_v1']:
  g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
  for suffix in ['.log','_guard.json']:
   p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
 assert len(list((R/b).glob('*_intent.json')))==len(list((R/b).glob('*_return.json')))==1
 out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_MENTZ_CATALOGUE_SEARCH_RECORDS',P0='PASS_SCOPED_PROVENANCE',decision=a,managed_calls=1,queries=2,opens=0,source_or_rules_admitted=False,external_review=False,bindings=bindings,checked_bindings=len(bindings))
 with (R/o/'independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
 print(json.dumps(dict(status=out['status'],P1=a['P1'],selected=a['selected'],checked_bindings=len(bindings))))
if __name__=='__main__':main()
