"""Annotation of the one retained search return; frozen policy remains unchanged."""
from pathlib import Path
from datetime import datetime,timezone
import re,json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR137_policy import decision,first
source='literature/notes/LR137/01_search_return.json';t=json.loads((R/source).read_text(encoding='utf8'))['result']
headers=list(re.finditer(r'(?:^|\n)([^\n]+) \((https?://[^\s]+)\)\n',t));assert len(headers)==5
cs=[]
for i,m in enumerate(headers):
    a=m.start();b=headers[i+1].start() if i+1<len(headers) else len(t)
    c=dict(title=m.group(1),url=m.group(2),excerpt=t[a:b],excerpt_start=a,excerpt_end=b,source_note=source)
    c['decision']=decision(c);cs.append(c)
v=dict(utc=datetime.now(timezone.utc).isoformat(),candidates=cs,selected_candidate_indices=first(cs),all_returned_headers_recorded=True,per_query_zero_counts_inferred=False,annotation='Old Persee document/page-query variant excluded; DMLBS bibliography is a lexical lead, not an identified witness. No predicate changed after source.')
with (R/'literature/notes/LR137/candidate_decisions.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(candidates=len(cs),selected=v['selected_candidate_indices'],dispositions=[dict(title=c['title'],decision=c['decision']) for c in cs]),ensure_ascii=False))
