from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
import re,hashlib,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
OUT=Path('results/E111/v1');OUT.mkdir(parents=True,exist_ok=True);reg=load('data/metadata/E111_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h
p=Path('data/raw/E085_sources/openiti_qanun.txt');b=p.read_bytes();s=b.decode('utf-8');
from src.corpus.structural_spans import inventory
lines,blocks=inventory(b);starts=[l for l in lines if l['kind']=='paragraph']
mm=list(re.finditer(r'(?m)^#.*الكتاب[^\n]*',s));selected=mm[:6]+mm[-6:];samples=[]
for m in selected:
 prefix=m.group()[:150];a=len(s[:m.start()].encode('utf-8'));z=a+len(prefix.encode('utf-8'));samples.append(dict(char_start=m.start(),char_end=m.start()+len(prefix),byte_start=a,byte_end=z,text=prefix,sha256=hashlib.sha256(b[a:z]).hexdigest()))
class Links(HTMLParser):
 def __init__(self):super().__init__();self.rows=[]
 def handle_starttag(self,t,a):
  if t=='a' and dict(a).get('href'):self.rows.append(dict(a)['href'])
h=Links();h.feed(Path('data/raw/E085_sources/alcorpus_identity.html').read_text(encoding='utf-8'))
dump(OUT/'links.json',h.rows);dump(OUT/'line_spans.json',lines);dump(OUT/'paragraph_spans.json',blocks);dump(OUT/'samples.json',samples)
summary=dict(source=p.as_posix(),sha256=sha(p),bytes=len(b),characters=len(s),line_kinds=dict(Counter(l['kind'] for l in lines)),paragraphs=len(blocks),prefix_bytes=starts[0]['byte_start'],named_heading_lines=sum(bool(re.match(r'^###\s*\|',s[l['char_start']:l['char_end']])) for l in lines),book_string_first_line_matches=len(mm),sample_count=len(samples),page_marker_count=s.count('PageV'),continuation_marker_count=s.count('~~'),angle_spans=len(re.findall(r'<[^>]+>',s)),square_spans=len(re.findall(r'\[[^\]]*\]',s)),identity_links=len(h.rows),xml_links=[v for v in h.rows if v.endswith('.xml')],main_holdout_used=False)
dump(OUT/'local_summary.json',summary);print(summary)
