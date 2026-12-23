from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];BASE='literature/notes/LR144'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    x=(R/p).resolve();assert x.is_relative_to(R)
    with x.open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=True);f.write('\n')
def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/LR144_'+name+'.json')['bindings'].items():assert sha(p)==h,p
def prepare(record=False):
    from tools.LR144_policy import tool_text,parse,stop
    verify()
    if not record:
        (R/BASE).mkdir(exist_ok=False);args=read('data/metadata/LR144_preregistration.json')['search_arguments'];kind='search';name='00_search'
    else:
        g=read('logs/storage_resume_2026_10_03/LR144_candidate_record_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
        x=read(BASE+'/00_search_return.json');s,_=tool_text(x['tool_result']);p=parse(s);assert p['selected'] and not stop(s) and p['status']=='COMPLETE_HEADERS'
        old=read(BASE+'/candidate_decisions.json');assert all(old[k]==v for k,v in p.items());url=p['candidates'][p['selected'][0]]['url'];args=dict(open=[dict(ref_id=url)],response_length='long');kind='record';name='01_record'
    write(BASE+'/'+name+'_intent.json',dict(utc=now(),kind=kind,args=args));print(json.dumps(dict(kind=kind,args=args)))
