from pathlib import Path
import sys,re,html,hashlib,json
from html.parser import HTMLParser
from pypdf import PdfReader
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/LR002/v1');O.mkdir(parents=True,exist_ok=True)
assert not (O/'source_anchors.json').exists()
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.meta={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta' and a.get('name') and a.get('content'):self.meta.setdefault(a['name'],[]).append(a['content'])
sources=load('data/metadata/LR002_sources.json');anchors=[]
for s in sources:
 assert sha(s['path'])==s['sha256']
 if s['kind']=='html':
  raw=Path(s['path']).read_text(encoding='utf-8');parser=Meta();parser.feed(raw)
  text=html.unescape(re.sub('<[^>]+>',' ',re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>',' ',raw,flags=re.I)))
  text=re.sub(r'\s+',' ',text).strip();dest=O/(Path(s['path']).stem+'.txt');dest.write_text(text,encoding='utf-8')
  anchors.append(dict(path=s['path'],sha256=s['sha256'],url=s['url'],scope='primary metadata and abstract only',text_path=dest.as_posix(),text_sha256=sha(dest),citation_metadata={k:v for k,v in parser.meta.items() if k.startswith('citation_') or k=='description'}))
 else:
  reader=PdfReader(s['path']);pages=[]
  for i,p in enumerate(reader.pages,1):
   text=p.extract_text();dest=Path('data/processed/LR002_ctc_peaky_reading')/f'page_{i:02d}.txt';assert dest.read_text(encoding='utf-8')==text
   pages.append(dict(page=i,path=dest.as_posix(),sha256=sha(dest)))
  anchors.append(dict(path=s['path'],sha256=s['sha256'],url=s['url'],scope='all ten pages read; rendered pages 3,4,6 visually inspected',pages=pages))
dump(O/'source_anchors.json',anchors)
print([{ 'path':a['path'],'scope':a['scope'],'title':a.get('citation_metadata',{}).get('citation_title')} for a in anchors])
