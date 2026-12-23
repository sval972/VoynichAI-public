from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
BASE='literature/notes/LR143'
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def write(p,v):
    path=(R/p).resolve()
    if not path.is_relative_to(R):raise ValueError('outside project')
    with path.open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=True);f.write('\n')
def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR143_{name}.json')['bindings'].items():assert sha(p)==h,p
def prepare(index):
    from tools.LR143_policy import shared_stop,tool_text
    verify()
    if index==-1:
        (R/BASE).mkdir(exist_ok=False);args=read('data/metadata/LR143_preregistration.json')['search_arguments'];kind='search';name='00_search'
    else:
        search=read(BASE+'/00_search_return.json');st,_=tool_text(search['tool_result']);assert not shared_stop(st)
        selected=read(BASE+'/candidate_decisions.json');urls=[selected['candidates'][i]['url'] for i in selected['selected']];assert index in range(len(urls))
        if index:
            prior=read(BASE+'/01_holding_return.json');t,_=tool_text(prior['tool_result']);assert not shared_stop(t) and not read(BASE+'/01_holding_decision.json')['shared_block']
        args=dict(open=[dict(ref_id=urls[index])],response_length='long');kind='holding';name=f'{index+1:02d}_holding'
    write(BASE+'/'+name+'_intent.json',dict(utc=now(),kind=kind,index=index,args=args))
    print(json.dumps(dict(kind=kind,index=index,args=args)))
