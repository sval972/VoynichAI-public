import re
from urllib.parse import urlsplit
HOSTS=('archive.org','www.archive.org','books.google.com','biodiversitylibrary.org','www.biodiversitylibrary.org','bmlonline.it','www.bmlonline.it')
def tool_text(v):
    if type(v) is str:return v,'STRING'
    if type(v) is dict and type(v.get('result')) is str:return v['result'],'RESULT_STRING'
    if type(v) is dict and type(v.get('content')) is list and v['content'] and all(type(x) is dict and x.get('type')=='text' and type(x.get('text')) is str for x in v['content']):return '\n'.join(x['text'] for x in v['content']),'MCP_TEXT_CONTENT'
    return None,'UNSUPPORTED_TOOL_SHAPE'
def url_host(u):
    if type(u) is not str or any(ord(c)<32 or ord(c)==127 for c in u) or '\\' in u:return None
    try:p=urlsplit(u);h=(p.hostname or '').casefold()
    except ValueError:return None
    return h if p.scheme in ('http','https') and h in HOSTS and p.username is None and p.password is None else None
def decision(c):
    if type(c) is not dict or any(type(c.get(k)) is not str or not c[k] for k in ['title','excerpt','url']):return dict(domain=None,eligible=False,volume2_priority=False,status='INELIGIBLE_FIELDS')
    h=url_host(c['url'])
    if h is None:return dict(domain=None,eligible=False,volume2_priority=False,status='INELIGIBLE_URL')
    text=(c['title']+' '+c['excerpt']).casefold();good='catalogus' in text and 'latinorum' in text and any(k in text for k in ['bandini','mediceae','laurentianae'])
    priority=good and re.search(r'\b(?:tomus|volume|vol)[.\s]*(?:2|ii)\b',text) is not None
    return dict(domain=h,eligible=good,volume2_priority=priority,status='CATALOGUE_HOLDING_LEAD_ONLY' if good else 'INELIGIBLE_CONTEXT')
def first(cs):
    order=sorted([i for i,c in enumerate(cs) if decision(c)['eligible']],key=lambda i:not decision(cs[i])['volume2_priority']);out=[];seen=set()
    for i in order:
        if cs[i]['url'] not in seen:
            seen.add(cs[i]['url']);out.append(i)
            if len(out)==2:break
    return out
def parse(text):
    if type(text) is not str:return dict(status='FORMAT_NOT_READY',candidates=[],unparsed_blocks=[],selected=[])
    separators=list(re.finditer(r'-{20,}\r?\n',text));starts=[0]+[m.end() for m in separators];ends=[m.start() for m in separators]+[len(text)];cs=[];unparsed=[]
    for start,end in zip(starts,ends):
        block=text[start:end];m=re.match(r'(.*?) \((https?://[^\s]+)\)\r?\n',block,re.S)
        if m:
            c=dict(index=len(cs),title=m[1],url=m[2],excerpt=block,start=start,end=end);c['decision']=decision(c);cs.append(c)
        elif block.strip():unparsed.append(dict(start=start,end=end))
    known='No results were found for the provided queries' in text and not cs
    return dict(status='KNOWN_COMBINED_NO_RESULTS' if known else 'COMPLETE_HEADERS' if cs and not unparsed else 'PARTIAL_HEADER_FORMAT' if cs else 'FORMAT_NOT_READY',candidates=cs,unparsed_blocks=unparsed,selected=first(cs))
def shared_stop(text):
    if type(text) is not str:return True
    t=text.casefold()
    return any(x in t for x in ['captcha','clientchallenge','javascript required','javascript-required','javascript is required','401 unauthorized','403 forbidden','429 too many']) or re.search(r'\b(?:http|status|error)\s*[: ]*\s*(?:401|403|429)\b',t) is not None
def validate(calls,args,urls):
    if type(calls) is not list or not 1<=len(calls)<=3 or len(calls)-1>len(urls):raise ValueError('call budget')
    if calls[0].get('kind')!='search' or calls[0].get('args')!=args:raise ValueError('search')
    for i,c in enumerate(calls[1:]):
        if c.get('kind')!='holding' or c.get('args')!=dict(open=[dict(ref_id=urls[i])],response_length='long'):raise ValueError('literal holding prefix')
    return True
def span(s,literal,start):
    if type(s) is not str or type(literal) is not str or not literal or type(start) is not int or start<0 or s[start:start+len(literal)]!=literal:raise ValueError('source span')
    return dict(start=start,end=start+len(literal),literal=literal)
