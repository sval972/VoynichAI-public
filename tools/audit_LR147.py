from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR147_reference import text,plan,assess,anchor
def main():
 read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
 sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
 bindings={}
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/LR147_'+name+'.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
 b='literature/notes/LR147';o='results/LR147/v1';reg=read('data/metadata/LR147_preregistration.json');freeze=read('data/metadata/LR147_code_freeze.json')
 i=read(b+'/00_intent.json');r=read(b+'/00_return.json');d=read(b+'/observations.json');e=read(o+'/evidence_freeze.json')
 assert plan(i['args']) and i['args']==r['args']==reg['args'] and i['kind']==r['kind']=='click' and r['source_tool']=='web.run'
 assert freeze['utc']<i['utc']<=r['utc']<=d['utc']<e['utc'] and e['closed']
 s,w=text(r['tool_result']);a=assess(s);assert d['decision']==a and d['wrapper']==w
 assert d['no_followup'] is True and d['source_admitted'] is False and d['rules_evaluated'] is False
 assert d['single_observer'] is True
 for c in a['candidate_occurrences']:assert anchor(s,c['literal'],c['start'])==c
 for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
 for tag in ['LR147_registration_v1','LR147_qualification_v2','LR147_freeze_v1','LR147_prepare_v1','OP_LR147_evidence_freeze_v1']:
  g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
  for suffix in ['.log','_guard.json']:
   p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
 assert len(list((R/b).glob('*_intent.json')))==len(list((R/b).glob('*_return.json')))==1
 out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_LITERAL_KASSEL_POINTER',P0='PASS_SCOPED_PROVENANCE',decision=a,managed_calls=1,followups=0,source_admitted=False,external_review=False,bindings=bindings,checked_bindings=len(bindings))
 with (R/o/'independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
 print(json.dumps(dict(status=out['status'],P1=a['P1'],checked_bindings=len(bindings))))
if __name__=='__main__':main()
