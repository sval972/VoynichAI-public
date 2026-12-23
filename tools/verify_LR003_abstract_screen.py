from pathlib import Path
from html.parser import HTMLParser
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.meta={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta' and a.get('name') and a.get('content'):self.meta.setdefault(a['name'],[]).append(a['content'])
O=Path('results/LR003/v1');assert not (O/'validation.json').exists();sources=load('data/metadata/LR003_abstract_sources.json');anchors=load(O/'source_anchors.json');assert len(sources)==len(anchors)==2
for source,a in zip(sources,anchors):
 assert source['status']==200 and sha(source['path'])==source['sha256']==a['sha256'] and source['url']==a['url'] and source['path']==a['path'];raw=Path(source['path']).read_text(encoding='utf-8');p=Meta();p.feed(raw);assert {k:v for k,v in p.meta.items() if k.startswith('citation_')}==a['citation_metadata'] and re.findall(r'\[Submitted on ([^\]]+)\]',raw)==a['displayed_submission_dates'] and re.findall(r'\[v\d+\][\s\S]{0,140}?UTC',raw)==a['version_history_fragments'] and a['identifier_month_not_used_as_date']
assert anchors[0]['displayed_submission_dates']==['6 Jul 2021'] and anchors[1]['displayed_submission_dates']==['28 Jul 2026'] and anchors[1]['citation_metadata']['citation_date']==['2026/07/28'];scope=load(O/'reading_scope.json');assert scope['full_papers_read']==0 and not scope['new_source_corpus_or_figures_acquired'] and not scope['new_native_or_FINAL_analysis'];report=Path('reports/LR003_TOPIC_AND_PASTICHE_ABSTRACT_SCREEN.md');text=report.read_text(encoding='utf-8');assert '## Plain-language explanation' in text and 'not claims that the unread papers omitted them' in text and 'metadata anomaly' in text and 'screened their summaries only' in text;links=0
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (report.parent/link).exists(),link
 links+=1
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),source_responses=2,primary_abstracts=2,full_papers_read=0,metadata_reconstructions=2,dates_preserved=True,report_sha256=sha(report),links_checked=links,prior_unique_hash_checks=len(prior),scope='provenance/extraction/report-scope validation only; not validation of scientific synthesis or authors conclusions',new_native_or_FINAL_corpus_analysis=False));print(load(O/'validation.json'))
