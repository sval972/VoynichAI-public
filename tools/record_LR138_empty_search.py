"""Annotate the retained provider no-results notice, without another source call."""
from pathlib import Path
from datetime import datetime,timezone
import re,json
R=Path(__file__).resolve().parents[1];base='literature/notes/LR138'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
source=base+'/01_search_return.json';s=read(source)['result']
literal='No results were found for the provided queries';a=s.index(literal)
assert not re.search(r'(?:^|\n)([^\n]+) \((https?://[^\s]+)\)\n',s)
value=dict(utc=datetime.now(timezone.utc).isoformat(),candidates=[],selected_candidate_indices=[],all_returned_headers_recorded=True,per_query_zero_counts_inferred=False,annotation='Combined managed-provider no-results notice; no institutional absence or shelfmark mapping conclusion',source_anchor=dict(source=source,start=a,end=a+len(literal),literal=literal))
with (R/base/'candidate_decisions.json').open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
print('Retained no-results notice:zero candidate headers/zero selections; no per-query counts inferred')
