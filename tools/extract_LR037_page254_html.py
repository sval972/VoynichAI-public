from pathlib import Path
from html.parser import HTMLParser
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR037_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
receipt=load('literature/raw/LR037/ordinary_request2.json');assert sha(receipt['path'])==receipt['sha256']
class Text(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True);self.skip=0;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'): self.skip+=1
        if tag in ('div','p','h1','h2','h3','h4','br'): self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('script','style'): self.skip=max(0,self.skip-1)
        if tag in ('div','p','h1','h2','h3','h4'):self.parts.append('\n')
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)
p=Text();p.feed(Path(receipt['path']).read_text(encoding='utf-8'))
out=Path('literature/raw/LR037/persee_page254_html_text.txt');assert not out.exists()
out.write_text('\n'.join(x.strip() for x in ''.join(p.parts).splitlines() if x.strip())+'\n',encoding='utf-8')
dump(Path('literature/raw/LR037/page254_html_extraction_receipt.json'),dict(source_path=receipt['path'],source_sha256=receipt['sha256'],extracted_path=out.as_posix(),extracted_sha256=sha(out),method='stdlib HTMLParser script/style omitted',not_visual_key_verification=True))
print(out.read_text(encoding='utf-8')[-17000:])
