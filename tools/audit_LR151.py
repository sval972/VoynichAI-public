from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR151_reference import text,plan,observation
def main():
 read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest();bindings={}
 for label in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/LR151_'+label+'.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
 b='literature/notes/LR151';o='results/LR151/v1';reg=read('data/metadata/LR151_preregistration.json');f=read('data/metadata/LR151_code_freeze.json')
 i=read(b+'/00_intent.json');r=read(b+'/00_return.json');d=read(b+'/observations.json');e=read(o+'/evidence_freeze.json')
 assert plan(i['args']) and i['args']==r['args']==reg['open_arguments'] and i['kind']==r['kind']=='version-record' and r['source_tool']=='web.run'
 assert f['utc']<i['utc']<=r['utc']<=d['utc']<e['utc'] and e['closed']
 s,w=text(r['tool_result']);g=observation(s,d);assert d['gates']==e['gates']==g and d['wrapper']==w
 for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
 for tag in ['LR151_registration_v1','LR151_qualification_v1','LR151_freeze_v1','LR151_prepare_v1','OP_LR151_evidence_freeze_v1']:
  guard=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert guard['worker_returncode']==0 and not guard['storage_events'] and not guard['stop_reason']
  for suffix in ['.log','_guard.json']:
   p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
 assert len(list((R/b).glob('*_intent.json')))==len(list((R/b).glob('*_return.json')))==1
 out=dict(utc=datetime.now(timezone.utc).isoformat(),P0='PASS_SCOPED_PROVENANCE',gates=g,managed_calls=1,queries=0,followups=0,baseline_version=1,recorded_versions=[x['number'] for x in d['versions']],live_currency_not_certified=True,source_or_code_or_rules_admitted=False,semantic_observers=1,external_review=False,bindings=bindings,checked_bindings=len(bindings))
 with (R/o/'independent_audit.json').open('x',encoding='utf8') as stream:json.dump(out,stream,indent=2);stream.write('\n')
 print(json.dumps(dict(P0=out['P0'],gates=g,recorded_versions=out['recorded_versions'],checked_bindings=len(bindings))))
if __name__=='__main__':main()
