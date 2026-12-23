from pathlib import Path
from html.parser import HTMLParser
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
r=load('literature/raw/LR038/metadata_request1.json');assert r['status']==200 and sha(r['path'])==r['sha256']
class Anchors(HTMLParser):
    def __init__(self):super().__init__();self.anchors=[];self.current=None;self.images=[]
    def handle_starttag(self,t,a):
        d=dict(a)
        if t=='a':self.current={'attributes':d,'text':''}
        if t=='img':self.images.append(d)
    def handle_data(self,d):
        if self.current is not None:self.current['text']+=d
    def handle_endtag(self,t):
        if t=='a' and self.current is not None:self.anchors.append(self.current);self.current=None
p=Anchors();p.feed(Path(r['path']).read_text(encoding='utf-8'))
selected=[a for a in p.anchors if a['text'].strip() in ('253','254') or any(s in a['attributes'].get('href','') for s in ('commons.wikimedia.org/wiki/File:','archive.org/details/','gallica.bnf.fr/'))]
images=[x for x in p.images if '.djvu' in x.get('src','')]
out=Path('literature/raw/LR038/index_metadata_extraction.json');assert not out.exists()
dump(out,dict(source_path=r['path'],source_sha256=r['sha256'],selected_anchors=selected,advertised_djvu_images=images,not_pixel_observation=True))
print(dict(selected_anchors=selected,advertised_djvu_images=images))
