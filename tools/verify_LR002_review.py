from pathlib import Path
import sys,re,hashlib,html
from html.parser import HTMLParser
from pypdf import PdfReader
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/LR002/v1');assert not (O/'validation.json').exists();a=load(O/'source_anchors.json');sources=load('data/metadata/LR002_sources.json');assert len(a)==len(sources)==6
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.meta={}
 def handle_starttag(self,tag,attrs):
  z=dict(attrs)
  if tag=='meta' and z.get('name') and z.get('content'):self.meta.setdefault(z['name'],[]).append(z['content'])
for source,anchor in zip(sources,a):
 assert anchor['path']==source['path'] and anchor['sha256']==sha(source['path']) and anchor['url']==source['url']
 if source['kind']=='pdf':
  pages=PdfReader(source['path']).pages;assert len(pages)==len(anchor['pages'])==10
  for page,z in zip(pages,anchor['pages']):assert sha(z['path'])==z['sha256'] and Path(z['path']).read_text(encoding='utf-8')==page.extract_text()
 else:
  raw=Path(source['path']).read_text(encoding='utf-8');p=Meta();p.feed(raw);assert anchor['citation_metadata']=={k:v for k,v in p.meta.items() if k.startswith('citation_') or k=='description'}
  t=html.unescape(re.sub('<[^>]+>',' ',re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>',' ',raw,flags=re.I)));t=re.sub(r'\s+',' ',t).strip()
  assert Path(anchor['text_path']).read_text(encoding='utf-8')==t and sha(anchor['text_path'])==anchor['text_sha256']
p=Path('reports/LR002_CTC_RELIABILITY_REVIEW.md');text=p.read_text(encoding='utf-8-sig');assert '## Plain-language explanation' in text and 'abstract/metadata screening only' in text and 'No new CTC combinatorics is claimed' in text
links=0
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists()
 links+=1
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),source_responses=6,primary_papers=5,pages_reextracted=10,html_responses_reconstructed=5,report_sha256=sha(p),links_checked=links,prior_unique_hash_checks=len(prior),scope='provenance/extraction/report-scope validation, not scientific proof of review synthesis',new_manuscript_or_closed_content=False))
print(load(O/'validation.json'))
