from pathlib import Path
from html.parser import HTMLParser
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR037_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
receipt=load('literature/raw/LR037/ordinary_request1.json')
assert receipt['status']==200 and sha(receipt['path'])==receipt['sha256']
class RetainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack=[];self.skip=0;self.ids=[];self.parts=[];self.meta={};self.pages=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d: self.ids.append(d['id'])
        if tag=='meta' and ('name' in d or 'itemprop' in d): self.meta[d.get('name',d.get('itemprop'))]=d.get('content')
        if tag in ('script','style'): self.skip+=1
        if tag in ('div','p','h1','h2','h3','h4','br'): self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('script','style'): self.skip=max(0,self.skip-1)
        if tag in ('div','p','h1','h2','h3','h4'): self.parts.append('\n')
    def handle_data(self,data):
        if not self.skip: self.parts.append(data)
p=RetainText();p.feed(Path(receipt['path']).read_text(encoding='utf-8'))
out=Path('literature/raw/LR037/persee_article_html_text.txt');assert not out.exists()
out.write_text('\n'.join(x.strip() for x in ''.join(p.parts).splitlines() if x.strip())+'\n',encoding='utf-8')
audit=Path('literature/raw/LR037/html_extraction_receipt.json');assert not audit.exists()
dump(audit,dict(source_path=receipt['path'],source_sha256=receipt['sha256'],extracted_path=out.as_posix(),extracted_sha256=sha(out),metadata=p.meta,element_ids=p.ids,method='stdlib HTMLParser, script/style omitted, source body unchanged',not_visual_key_verification=True))
print(dict(path=out.as_posix(),metadata={k:v for k,v in p.meta.items() if k.startswith('citation_')},page_related_ids=[x for x in p.ids if 'page' in x.lower() or 'text' in x.lower()]))
