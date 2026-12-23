from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
for old,new,replacements in [('qualify_E883_adapter.py','qualify_E883_adapter_v3.py',[('qualification_adapter.json','qualification_adapter_v3.json')]),('qualify_E883_stages.py','qualify_E883_stages_v2.py',[("qualification/stages'","qualification/stages_v2'"),('qualification_stages.json','qualification_stages_v2.json')])]:
 s=(R/'tools'/old).read_text(encoding='utf8')
 for a,b in replacements:s=s.replace(a,b)
 if old=='qualify_E883_adapter.py':
  at=s.index('assert \'SECRET_SENTINEL\'')
  s=s[:at]+"ledger=[dict(stage='SYNTHETIC_ORCHESTRATION_ONLY',utc=start)]\nassert verify(state,spec,os.getpid(),start,end,ledger,True)['valid'];cases.append('timestamped_stage_link_positive')\nwrong=[dict(stage='SYNTHETIC_OTHER',utc=start)]\nassert not verify(state,spec,os.getpid(),start,end,wrong,True)['valid'];cases.append('timestamped_wrong_stage_refused')\nlate=[dict(stage='SYNTHETIC_ORCHESTRATION_ONLY',utc=end)]\nassert not verify(state,spec,os.getpid(),start,end,late,True)['valid'];cases.append('stage_after_event_refused')\n"+s[at:]
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('Additive E883 stage-link qualification editions created')
