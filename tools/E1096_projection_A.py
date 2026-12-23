"""Static index witness A: streaming anchor records and regex attribute tokens."""
import json,re,urllib.parse
from html.parser import HTMLParser
WS=' \t\r\n\f\u00a0'
def rawhref(tag):
    m=re.match(r'<[A-Za-z][A-Za-z0-9:-]*',tag);assert m is not None;pos=m.end();values=[]
    token=re.compile(r'''[ \t\r\n\f]*([A-Za-z_:][A-Za-z0-9_.:-]*)(?:[ \t\r\n\f]*=[ \t\r\n\f]*(?:"([^"]*)"|'([^']*)'|([^ \t\r\n\f>]+)))?''')
    while True:
        tail=tag[pos:].lstrip(' \t\r\n\f')
        if tail in ['>','/>']:return values
        m=token.match(tag,pos);assert m is not None and m.end()>pos
        if m[1].lower()=='href':
            if m[2]is not None:values.append(m[2])
            elif m[3]is not None:values.append(m[3])
        pos=m.end()
def kind(href,hosts):
    assert type(href)is str and 0<len(href)<=2048 and href.isascii()
    assert all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~:/@!$&()*+,;=%-"for c in href)
    assert re.search(r'%(?![0-9A-Fa-f]{2})',href)is None
    u=urllib.parse.urlsplit(href);assert not u.query and not u.fragment
    if href.startswith(('https://','http://')):
        assert u.netloc in hosts and u.scheme in ['http','https'] and u.username is None and u.password is None and u.port is None and u.path not in ['', '/']
        return 'ABSOLUTE_HTTPS_LITERAL' if u.scheme=='https' else 'ABSOLUTE_HTTP_LITERAL'
    assert not href.startswith('//') and not u.scheme and not u.netloc and ':' not in href
    return 'ROOT_RELATIVE_LITERAL' if href.startswith('/') else 'PATH_RELATIVE_LITERAL'

def inspect(raw,s):
    assert type(raw)is bytes and len(raw)<=s['body_cap'];assert b'\0' not in raw;assert s['byte_projection']=='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY';text=raw.decode('latin1');assert text.encode('latin1')==raw
    class Collect(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=True);self.anchors=[];self.bases=[];self.active=None
        def handle_starttag(self,tag,attrs):
            if tag not in ['a','base']:return
            start=self.get_starttag_text();entry=dict(index=len(self.anchors)if tag=='a'else len(self.bases),raw_start_tag=start,parsed_attributes=[list(v)for v in attrs],raw_quoted_href_lexemes=rawhref(start),parsed_href_values=[v for k,v in attrs if k=='href'])
            if tag=='a':
                assert self.active is None;entry['collected_byte_projection_with_HTML_charrefs']='';self.active=entry
            else:self.bases.append(entry);assert len(self.bases)<=s['base_cap']
        def handle_startendtag(self,tag,attrs):
            self.handle_starttag(tag,attrs)
            if tag=='a':self.handle_endtag('a')
        def handle_endtag(self,tag):
            if tag=='a':assert self.active is not None;self.anchors.append(self.active);self.active=None;assert len(self.anchors)<=s['anchor_cap']
        def handle_data(self,data):
            if self.active is not None:self.active['collected_byte_projection_with_HTML_charrefs']+=data
    p=Collect();p.feed(text);p.close();assert p.active is None
    def normal(t):return re.sub('[ \t\r\n\f\u00a0]+',' ',t).strip(WS)
    matches=[]
    for row in p.anchors:
        if re.fullmatch(re.escape(s['target_anchor_text']),normal(row['collected_byte_projection_with_HTML_charrefs']),re.I|re.ASCII):matches.append(row)
    selected=None;primary=None;status='AMBIGUOUS_MATCHED_HREF';supported=[];bad=False
    for row in matches:
        try:
            assert len(row['raw_quoted_href_lexemes'])==len(row['parsed_href_values'])==1
            rawhref_value=row['raw_quoted_href_lexemes'][0];assert rawhref_value==row['parsed_href_values'][0]
            supported.append((rawhref_value,kind(rawhref_value,s['allowed_literal_hosts'])))
        except (AssertionError,ValueError,TypeError):bad=True
    distinct=list(dict.fromkeys(h for h,k in supported))
    if not matches:primary=False;status='NO_FIXED_LABEL_IN_SUPPORTED_BYTE_VIEW'
    elif bad:status='UNSUPPORTED_MATCHED_HREF'
    elif len(distinct)==1:
        primary=True;status='UNIQUE_LITERAL_DOCUMENTATION_HREF_ONLY';selected=dict(literal_href=distinct[0],URI_reference_kind=supported[0][1],matching_anchor_indices=[r['index']for r in matches],first_matching_collected_byte_projection_with_HTML_charrefs=matches[0]['collected_byte_projection_with_HTML_charrefs'],raw_base_elements=p.bases,relative_reference_resolved=False,linked_document_opened=False)
    summary=dict(known_target_text=s['target_anchor_text'],anchor_count=len(p.anchors),base_count=len(p.bases),matching_anchor_count=len(matches),distinct_supported_literal_hrefs=len(distinct),selected=selected,index_role='DOCUMENTATION_NAVIGATION_METADATA_ONLY',HTML_rendering_performed=False,byte_projection='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY',non_ASCII_document_text='UNASSESSED')
    assert len(json.dumps(summary,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii'))<=s['summary_payload_cap']
    result=dict(status=status,primary=primary,summary=summary,complete_anchor_ledger=p.anchors,complete_base_ledger=p.bases,matching_anchor_indices=[r['index']for r in matches])
    assert len(json.dumps(result,ensure_ascii=True,indent=2).encode('ascii'))+4096<=s['private_result_cap']
    return result
