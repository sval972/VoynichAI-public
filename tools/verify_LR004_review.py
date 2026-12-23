from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import sys,re
from pypdf import PdfReader
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/LR004/v1');assert not (O/'validation.json').exists();sources=load('data/metadata/LR004_distribution_sources_v1.json')['records'];assert len(sources)==3
for z in sources:assert z['status']==200 and Path(z['path']).stat().st_size==z['bytes'] and sha(z['path'])==z['sha256']
raw=next(z for z in sources if z['name']=='distribution_general_v3');pdf=PdfReader(raw['path']);x=load(O/'extraction.json');assert len(pdf.pages)==len(x['general_pages'])==19
for n,(page,z) in enumerate(zip(pdf.pages,x['general_pages']),1):
 text=page.extract_text();assert z['page']==n and z['characters']==len(text) and Path(z['path']).read_text(encoding='utf-8')==text
class ScopedAbstract(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.parts=[]
 def handle_starttag(self,tag,attrs):
  attr=dict(attrs)
  if self.depth and tag=='div':self.depth+=1
  elif not self.depth and tag=='div' and (attr.get('id')=='abstract' or 'abstract' in attr.get('class','').split()):self.depth=1
 def handle_endtag(self,tag):
  if tag=='div' and self.depth:self.depth-=1
 def handle_data(self,data):
  if self.depth:self.parts.append(data)
v=next(z for z in sources if z['name']=='voynich_2013_primary_HTML');p=ScopedAbstract();p.feed(Path(v['path']).read_text(encoding='utf-8'));abstract=' '.join(' '.join(p.parts).split());assert Path(x['voynich_2013_abstract_only_path']).read_text(encoding='utf-8')==abstract+'\n'
s=load('data/metadata/LR004_consultation_scope_v1.json');assert s['general_text_pages_read']==list(range(1,20)) and not s['general_published_equivalence_verified'] and not s['voynich_fulltext_native_tables_figures_read'] and not s['new_native_corpus_content_parsed'] and not s['method_novelty_claim'];assert not x['native_table_figure_fulltext_consulted'];report=Path(s['review']);assert sha(report)==s['review_sha256'];text=report.read_text(encoding='utf-8-sig');assert '## Plain-language explanation' in text and 'project inferences' in text and 'abstract' in text and 'not a replication' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (report.parent/link).exists(),link
renders=sorted((O/'renders').glob('general-*.png'));assert len(renders)==19 and all(p.read_bytes().startswith(b'\x89PNG\r\n\x1a\n') for p in renders)
dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),raw_responses_verified=3,extracted_general_pages_reconstructed=19,abstracts_reconstructed=1,rendered_pages=19,report_sha256=sha(report),scope='Source bytes, extraction and recorded consultation scope only; not validation of authors conclusions or research synthesis',native_tables_figures_fulltext_consulted=False,method_novelty_claim=False));print(load(O/'validation.json'))
