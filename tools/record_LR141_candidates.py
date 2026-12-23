"""Annotate every complete returned header, preserving multiline titles."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR141_policy import decision,first
source='literature/notes/LR141/01_search_return.json';s=json.loads((R/source).read_text(encoding='utf8'))['result']
separators=list(re.finditer(r'-{20,}\n',s));starts=[0]+[m.end() for m in separators];ends=[m.start() for m in separators]+[len(s)];cs=[]
for a,b in zip(starts,ends):
    block=s[a:b];h=re.match(r'(.*?) \((https?://[^\s]+)\)\n',block,re.S);assert h is not None,(a,block[:100])
    c=dict(title=h[1],url=h[2],excerpt=block,source_note=source,excerpt_start=a,excerpt_end=b);c['decision']=decision(c);cs.append(c)
assert len(cs)==17 and first(cs)==[]
out=dict(utc=datetime.now(timezone.utc).isoformat(),candidates=cs,selected_candidate_indices=first(cs),all_returned_headers_recorded=True,per_query_zero_counts_inferred=False,annotation='Localized OCLC help hosts excluded by frozen exact-host list; remaining exact-host result lacks CONTENTdm in title. No predicate/host repair after source.')
with (R/'literature/notes/LR141/candidate_decisions.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(candidates=len(cs),selected=[],dispositions=[dict(index=i,title=c['title'],status=c['decision']['status']) for i,c in enumerate(cs)]),ensure_ascii=False))
