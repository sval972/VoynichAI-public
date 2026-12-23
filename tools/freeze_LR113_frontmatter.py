"""Inert front-page parsing after acquisition audit; no linked requests."""
from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
from urllib.parse import urljoin
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
audit=load('results/LR113/v1/acquisition_audit.json');assert audit['qualified']
r=load('results/LR113/v1/acquisition_freeze.json')['records'][-1]
body=(root/r['body_path']).read_bytes()
charset=r['declared_charset'] or 'utf-8';text=body.decode(charset,errors='strict')
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.assets=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a' and 'href' in a:self.links.append(dict(literal_href=a['href'],resolved_url=urljoin(r['url'],a['href'])))
        if tag in ['img','link']:self.assets.append(dict(tag=tag,attrs=a))
p=Parser();p.feed(text)
claims=[]
for cid,literal in [('author','Incipit Martini Hellmann'),('resource','SVPERTEXTVS NOTARVM TIRONIANARVM'),
                    ('lexicon_role','Hypertext-Lexikon der tironischen Noten'),('basis_link','href="basis.htm"'),
                    ('word_index','href="../notae/capita.htm"'),('ending_index','href="../termini/capita.htm"')]:
    assert text.count(literal)==1
    start=text.index(literal);claims.append(dict(id=cid,literal=literal,start=start,end=start+len(literal)))
f=dict(utc=datetime.now(timezone.utc).isoformat(),P0='PENDING_AUDIT',P1='NOT_READY_MISSING_SOURCE_BASIS',
       resource_author_identity='QUALIFIED_FRONTMATTER_ATTRIBUTION',P2='NOT_READY',
       source_basis='LINK_PRESENT_TARGET_UNREAD',complete_word_composition='ABSENT_IN_THIS_FRONTMATTER',
       encoding=dict(policy='header_declared_else_strict_UTF8',selected=charset,raw_line_endings_preserved=True),
       entity_sha256=hashlib.sha256(body).hexdigest(),claims=claims,links=p.links,unfetched_assets=p.assets,
       linked_page_reads=0,asset_requests=0,source_execution=False,no_native_body=True,scope_closed=True)
with (root/'results/LR113/v1/frontmatter_freeze.json').open('x',encoding='utf-8') as o:json.dump(f,o,indent=2);o.write('\n')
print(json.dumps(f,indent=2))
