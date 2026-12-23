from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','version_page_request_freeze','parent_environment_repair']:verify_bindings(load('data/metadata/LR078_'+n+'.json')['bindings'])
check_guard('LR078_EXACT_VERSION_METADATA_PAGE_V2');r=load('results/LR078_version_page_fetch.json');assert r['status']==200 and r['state']=='COMPLETE_HTTP_BODY'
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a' and 'href' in a:self.links.append(a['href'])
html=Path(r['body']).read_text(encoding='utf8');parser=Links();parser.feed(html);name=Path(urlsplit(r['url']).path).name;selected=[]
for href in parser.links:
    url=urljoin(r['url'],href);parts=urlsplit(url)
    if parts.scheme=='https' and parts.hostname in ['github.com','raw.githubusercontent.com'] and Path(parts.path).name==name and (parts.hostname=='raw.githubusercontent.com' or '/raw/' in parts.path) and url not in selected:selected.append(url)
dump(Path('results/LR078_explicit_raw_links.json'),dict(source=r['body'],advertised_urls=selected,all_hrefs=parser.links))
assert selected,'No explicit exact Raw link; do not guess a route'
oldpath='tools/fetch_LR077_text.py';old=Path(oldpath).read_text(encoding='utf8');verify_bindings({oldpath:load('results/LR077/report_artifact_manifest.json')['hashes'][oldpath]})
replacements=[('LR077_text_request_freeze','LR078_raw_metadata_request_freeze'),('data/raw/external_medical/LR077/text','literature/raw/LR078/version_metadata_fetch'),('results/LR077_text_fetch.json','results/LR078_raw_metadata_fetch.json'),('COMPLETE_TEXT_BODY','COMPLETE_METADATA_BODY')]
new=old
for a,b in replacements:assert new.count(a)==1;new=new.replace(a,b)
dest=Path('tools/fetch_LR078_raw_metadata.py');assert not dest.exists();dest.write_text(new,encoding='utf8')
paths=['tools/prepare_LR078_raw_metadata.py',dest.as_posix(),r['body'],'results/LR078_version_page_fetch.json','results/LR078_explicit_raw_links.json',oldpath]
p=Path('data/metadata/LR078_raw_metadata_request_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_metadata_fetch=True,advertised_url=selected[0],exact_filename=name,max_HTTP_GET_hops=2,max_bytes=1048576,max_seconds=60,allowed_redirect_hosts=['github.com','raw.githubusercontent.com'],derivation_replacements=replacements,bindings={x:sha(x) for x in paths}))
print(dict(exact_raw_metadata_url=selected[0]))
