"""Static institutional manifest URI extraction; no endpoint guessing."""
import html,re
from urllib.parse import urljoin,urlparse
def manifest_routes(text,base_url):
    # Each transformation is recorded. Never execute embedded JavaScript.
    decoded=html.unescape(text).replace('\\/','/');decoded=re.sub(r'\\u00([0-9a-fA-F]{2})',lambda m:chr(int(m.group(1),16)),decoded)
    found=[]
    pattern=r'''(?:https?://|/)[^\s<>"'`\\]+'''
    for match in re.finditer(pattern,decoded):
        literal=match.group(0);url=urljoin(base_url,literal);p=urlparse(url)
        if p.scheme!='https' or p.username or p.password or p.port not in [None,443]:continue
        if not(p.hostname=='bodleian.ox.ac.uk' or (p.hostname or '').endswith('.bodleian.ox.ac.uk')):continue
        if 'manifest' not in p.path.lower() or not p.path.lower().endswith('.json'):continue
        found.append(dict(decoded_span=list(match.span()),literal=literal,url=url))
    return dict(transformations=['HTML_ENTITY_UNESCAPE','ESCAPED_SLASH_DECODE','ASCII_U00_ESCAPE_DECODE'],matches=found,distinct_urls=sorted(set(r['url'] for r in found)),status='UNIQUE' if len(set(r['url'] for r in found))==1 else 'ABSENT' if not found else 'AMBIGUOUS')
