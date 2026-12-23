"""Parse resource metadata only; never execute JavaScript or load images."""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
import re
class References(HTMLParser):
    def __init__(self):super().__init__();self.scripts=[];self.images=[];self.inline_scripts=[];self.script_depth=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='script':
            self.script_depth+=1
            if a.get('src'):self.scripts.append(a['src'])
        if tag=='img' and a.get('src'):self.images.append(dict(src=a['src'],width=a.get('width'),height=a.get('height')))
    def handle_endtag(self,tag):
        if tag=='script':self.script_depth=max(0,self.script_depth-1)
    def handle_data(self,data):
        if self.script_depth:self.inline_scripts.append(data)
def candidate_scripts(base,source):
    r=References();r.feed(source);selected=[];rejected=[];b=urlsplit(base)
    for ref in r.scripts:
        url=urljoin(base,ref);u=urlsplit(url)
        if u.scheme=='https' and u.netloc==b.netloc and u.path.endswith('.js') and not u.fragment and url not in selected:selected.append(url)
        else:rejected.append(url)
    return dict(selected=selected[:2],additional_eligible_not_requested=selected[2:],rejected=rejected,HTML_image_references=r.images,inline_script_chunks=len(r.inline_scripts))
def image_literals(source):
    # Literal image paths/URLs only; no token strings, markup content or gloss extraction.
    strings=re.findall(r'''["']([^"'\r\n]+)["']''',source)
    return sorted(set(s for s in strings if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#].*)?$',s,re.I) or (s.startswith('https://') and ('iiif' in s.lower() or 'collections.library.yale.edu' in s))))
