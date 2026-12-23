"""Keep LR003 strictly at primary abstract/metadata depth."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.meta={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta' and a.get('name') and a.get('content'):self.meta.setdefault(a['name'],[]).append(a['content'])
O=Path('results/LR003/v1');assert not O.exists();O.mkdir(parents=True);sources=load('data/metadata/LR003_abstract_sources.json');anchors=[]
for source in sources:
 assert sha(source['path'])==source['sha256'];raw=Path(source['path']).read_text(encoding='utf-8');p=Meta();p.feed(raw);metadata={k:v for k,v in p.meta.items() if k.startswith('citation_')};assert metadata['citation_title'] and metadata['citation_author'] and metadata['citation_abstract'];submission=re.findall(r'\[Submitted on ([^\]]+)\]',raw);version_history=re.findall(r'\[v\d+\][\s\S]{0,140}?UTC',raw);anchors.append(dict(path=source['path'],sha256=source['sha256'],url=source['url'],scope='primary abstract/metadata only; no full text, figures or source corpus read',citation_metadata=metadata,displayed_submission_dates=submission,version_history_fragments=version_history,identifier_month_not_used_as_date=True))
dump(O/'source_anchors.json',anchors);dump(O/'reading_scope.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),primary_abstracts=2,full_papers_read=0,new_source_corpus_or_figures_acquired=False,new_native_or_FINAL_analysis=False,semantic_language_botanical_claims_not_accepted=True));print([dict(title=z['citation_metadata']['citation_title'][0],dates=z['displayed_submission_dates']) for z in anchors])
