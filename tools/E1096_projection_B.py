"""Static index witness B: lexical event stream then independent ledger reducer."""
import json
from html.parser import HTMLParser
def lexhref(tag):
    i=1;n=len(tag);space=' \t\r\n\f';names='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.:-';first='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_:'
    while i<n and tag[i]not in space+'>/':i+=1
    found=[]
    while i<n:
        while i<n and tag[i]in space:i+=1
        if tag[i:]in ('>','/>'):return found
        start=i
        if i>=n or tag[i]not in first:raise ValueError('Attribute name')
        i+=1
        while i<n and tag[i]in names:i+=1
        name=tag[start:i].lower()
        while i<n and tag[i]in space:i+=1
        if i<n and tag[i]=='=':
            i+=1
            while i<n and tag[i]in space:i+=1
            if i>=n:raise ValueError('Missing attribute')
            if tag[i]in ('"',"'"):
                quote=tag[i];i+=1;start=i
                while i<n and tag[i]!=quote:i+=1
                if i>=n:raise ValueError('Unclosed quote')
                if name=='href':found.append(tag[start:i])
                i+=1
            else:
                start=i
                while i<n and tag[i]not in space+'>':i+=1
                if i==start:raise ValueError('Empty unquoted attribute')
    raise ValueError('Unclosed tag')
def reference(value,hosts):
    if type(value)!=str or not 1<=len(value)<=2048 or not value.isascii():raise ValueError('Href type')
    allowed="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~:/@!$&()*+,;=%-"
    if any(c not in allowed for c in value):raise ValueError('Href characters')
    i=0
    while i<len(value):
        if value[i]=='%':
            if i+2>=len(value)or any(c not in '0123456789ABCDEFabcdef'for c in value[i+1:i+3]):raise ValueError('Percent')
            i+=3
        else:i+=1
    if value.startswith(('https://','http://')):
        prefix=8 if value.startswith('https://') else 7
        authority,sep,path=value[prefix:].partition('/')
        if authority not in hosts or not sep or not path:raise ValueError('Absolute host/nonroot path')
        return 'ABSOLUTE_HTTPS_LITERAL' if prefix==8 else 'ABSOLUTE_HTTP_LITERAL'
    if value.startswith('//') or ':' in value:raise ValueError('Relative profile')
    return 'ROOT_RELATIVE_LITERAL' if value.startswith('/') else 'PATH_RELATIVE_LITERAL'

def inspect(raw,s):
    if type(raw)!=bytes or len(raw)>s['body_cap']:raise ValueError('Source bound')
    if b'\0' in raw:raise ValueError('NUL byte profile')
    if s['byte_projection']!='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY':raise ValueError('Projection profile')
    source=''.join(chr(n) for n in raw)
    if bytes(ord(c) for c in source)!=raw:raise ValueError('Byte roundtrip')
    if any(55296<=ord(c)<=57343 for c in source):raise ValueError('Surrogate')
    events=[]
    class Tokens(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=True)
        def handle_starttag(self,name,attrs):
            if name in ('a','base'):events.append(('start',name,self.get_starttag_text(),[list(v)for v in attrs]))
        def handle_startendtag(self,name,attrs):
            self.handle_starttag(name,attrs)
            if name=='a':events.append(('end','a'))
        def handle_endtag(self,name):
            if name=='a':events.append(('end','a'))
        def handle_data(self,data):events.append(('text',data))
    parser=Tokens();parser.feed(source);parser.close();anchors=[];bases=[];active=None
    for event in events:
        if event[0]=='start':
            _,name,tag,attrs=event;entry={'index':len(anchors)if name=='a'else len(bases),'raw_start_tag':tag,'parsed_attributes':attrs,'raw_quoted_href_lexemes':lexhref(tag),'parsed_href_values':[v for k,v in attrs if k=='href']}
            if name=='a':
                if active is not None:raise ValueError('Nested anchor')
                entry['collected_byte_projection_with_HTML_charrefs']='';active=entry
            else:
                bases.append(entry)
                if len(bases)>s['base_cap']:raise ValueError('Base cap')
        elif event[0]=='text':
            if active is not None:active['collected_byte_projection_with_HTML_charrefs']+=event[1]
        else:
            if active is None:raise ValueError('Unmatched anchor end')
            anchors.append(active);active=None
            if len(anchors)>s['anchor_cap']:raise ValueError('Anchor cap')
    if active is not None:raise ValueError('Unclosed anchor')
    def fold(text):
        chars=[];pending=False
        for c in text:
            if c in ' \t\r\n\f\u00a0':
                if chars:pending=True
            else:
                if pending:chars.append(' ');pending=False
                chars.append(chr(ord(c)+32)if 'A'<=c<='Z'else c)
        return ''.join(chars)
    target=fold(s['target_anchor_text']);matched=[row for row in anchors if fold(row['collected_byte_projection_with_HTML_charrefs'])==target];candidates=[];unsupported=False
    for row in matched:
        rawvalues=row['raw_quoted_href_lexemes'];parsed=row['parsed_href_values']
        try:
            if len(rawvalues)!=1 or len(parsed)!=1 or rawvalues[0]!=parsed[0]:raise ValueError('Quoted exact href')
            candidates.append((rawvalues[0],reference(rawvalues[0],s['allowed_literal_hosts'])))
        except (ValueError,TypeError):unsupported=True
    unique=[]
    for href,kind in candidates:
        if href not in unique:unique.append(href)
    selected=None;answer=None;state='AMBIGUOUS_MATCHED_HREF'
    if len(matched)==0:answer=False;state='NO_FIXED_LABEL_IN_SUPPORTED_BYTE_VIEW'
    elif unsupported:state='UNSUPPORTED_MATCHED_HREF'
    elif len(unique)==1:
        answer=True;state='UNIQUE_LITERAL_DOCUMENTATION_HREF_ONLY';selected={'literal_href':unique[0],'URI_reference_kind':candidates[0][1],'matching_anchor_indices':[row['index']for row in matched],'first_matching_collected_byte_projection_with_HTML_charrefs':matched[0]['collected_byte_projection_with_HTML_charrefs'],'raw_base_elements':bases,'relative_reference_resolved':False,'linked_document_opened':False}
    summary={'known_target_text':s['target_anchor_text'],'anchor_count':len(anchors),'base_count':len(bases),'matching_anchor_count':len(matched),'distinct_supported_literal_hrefs':len(unique),'selected':selected,'index_role':'DOCUMENTATION_NAVIGATION_METADATA_ONLY','HTML_rendering_performed':False,'byte_projection':'LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY','non_ASCII_document_text':'UNASSESSED'}
    if len(json.dumps(summary,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii'))>s['summary_payload_cap']:raise ValueError('Whole summary cap')
    result={'status':state,'primary':answer,'summary':summary,'complete_anchor_ledger':anchors,'complete_base_ledger':bases,'matching_anchor_indices':[row['index']for row in matched]}
    if len(json.dumps(result,ensure_ascii=True,indent=2).encode('ascii'))+4096>s['private_result_cap']:raise ValueError('Whole private ledger budget')
    return result
