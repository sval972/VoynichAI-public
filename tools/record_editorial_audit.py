from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,timezone
import hashlib,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
OUT=Path('results/E114/v1')
class Read(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.links=[]
 def handle_data(self,t):
  if t.strip():self.parts.append(t.strip())
 def handle_starttag(self,t,a):
  if t=='a' and dict(a).get('href'):self.links.append(dict(a)['href'])
p=Read();p.feed(Path('data/raw/E114_sources/about.html').read_text(encoding='utf-8'));dump(OUT/'about_reading.json',dict(source='data/raw/E114_sources/about.html',sha256=sha('data/raw/E114_sources/about.html'),text_parts=p.parts,links=p.links))
web=load((OUT/'web_searches.json').as_posix());web['second_batch']='Returned unrelated or secondary results; no qualifying primary editorial guidance located or opened.';web['locators_not_used_as_evidence']=['https://revistas.ucm.es/index.php/DMAE/es/article/view/103210','https://sites.google.com/view/conference-saint-petersburg-19/english/abstracts','https://closingthegap.github.io/'];dump(OUT/'web_searches.json',web)
anchors=[]
for key,needle in [('LICENCE','Creative Commons Attribution-ShareAlike 4.0 International License'),('VERSION','Version: 0.4.0')]:
 i=next(i for i,t in enumerate(p.parts) if needle in t);t=p.parts[i];anchors.append(dict(id=key,path=(OUT/'about_reading.json').as_posix(),selector=['text_parts',i],text_sha256=hashlib.sha256(t.encode()).hexdigest()))
dump(OUT/'anchors.json',anchors)
dump(OUT/'decision.json',dict(status='documentary_gap_retained',observations=['About identifies corpus/version and CC-BY-SA licence but inspected text gives no project-specific literal-bracket convention.','Bounded search did not locate qualifying primary guidance.','Linked schema route failed DNS; no schema content read.'],unknown=['literal square-bracket semantics','literal angle-bracket semantics','quotation-span convention','project-specific rationale for add and choice/sic/corr'],historical_pristine_control_ready=False,qualified_electronic_control_possible=True,proposal='Separate newly registered electronic-text view can support finite representation/prediction diagnostics if unknown editorial notation is flagged and sensitivity views reported; it cannot establish medieval manuscript behavior.',http_attempts=2,search_queries=6,page_opens=0,acquisition_closed=True,main_holdout_used=False))
dump(Path('data/metadata/E114_exposure.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),scope='Public primary About metadata and search locators only; no new native text or control lexical features.',main_holdout_used=False,source_versions_merged=False))
dump(OUT/'operations.json',dict(notes=['Initial registration halted by four prior checksum mismatches; exact restoration and preserved damage recorded separately.','Fetch preflight called before registration process completed, failed without network access; rerun only after registration existed.','Only bibliographic response headers retained; cookie/header credentials omitted.'],integrity_recovery='logs/integrity_audit_2026_10_01/recovery.json',acquisition_closed=True))
