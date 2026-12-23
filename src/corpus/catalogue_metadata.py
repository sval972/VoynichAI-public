"""Inert Oxford catalogue identity/inventory; not manuscript/rule admission."""
import html,re
from src.corpus.inert_html_document import decode_document,parse_inert

def inventory_catalogue(body,header_charset=None):
    decoded=decode_document(body,header_charset);text=decoded['text']
    match=re.search(r'<title\b[^>]*>(.*?)</title>',text,re.I|re.S)
    title=' '.join(html.unescape(match[1]).split()) if match else ''
    canonical=' '.join(title.casefold().replace('&',' and ').split())
    identity=all(term in canonical for term in ['catalogues and special collections','corpus christi college oxford'])
    return dict(decoded=decoded,derived=parse_inert(text),title=title,identity_title=canonical,
                identity_qualified=identity,source_execution=False,
                identity_scope='Catalogue gateway only; no MS233/treatise/author/rule proof')
