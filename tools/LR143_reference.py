import re
from urllib.parse import urlparse
def text(v):
    if isinstance(v,str):return v,'STRING'
    if isinstance(v,dict):
        if isinstance(v.get('result'),str):return v['result'],'RESULT_STRING'
        blocks=v.get('content')
        if isinstance(blocks,list) and len(blocks)>0 and all(isinstance(b,dict) and b.get('type')=='text' and isinstance(b.get('text'),str) for b in blocks):return '\n'.join(b['text'] for b in blocks),'MCP_TEXT_CONTENT'
    return None,'UNSUPPORTED_TOOL_SHAPE'
def host(u):
    if not isinstance(u,str) or chr(92) in u or any(c in ''.join(chr(i) for i in range(32))+chr(127) for c in u):return None
    try:p=urlparse(u);h=(p.hostname or '').lower()
    except ValueError:return None
    allowed=['archive.org','www.archive.org','books.google.com','biodiversitylibrary.org','www.biodiversitylibrary.org','bmlonline.it','www.bmlonline.it']
    if p.scheme not in ['http','https'] or h not in allowed or p.username is not None or p.password is not None:return None
    return h
def decide(c):
    if not isinstance(c,dict) or any(not isinstance(c.get(k),str) or len(c[k])==0 for k in ['title','excerpt','url']):return dict(domain=None,eligible=False,volume2_priority=False,status='INELIGIBLE_FIELDS')
    h=host(c['url'])
    if h is None:return dict(domain=None,eligible=False,volume2_priority=False,status='INELIGIBLE_URL')
    s=(c['title']+' '+c['excerpt']).casefold();ok=s.find('catalogus')>=0 and s.find('latinorum')>=0 and any(s.find(t)>=0 for t in ['bandini','mediceae','laurentianae'])
    priority=False
    if ok:
        for noun in ['tomus','volume','vol']:
            if re.search(r'\b'+noun+r'[.\s]*(?:ii|2)\b',s):priority=True
    return dict(domain=h,eligible=ok,volume2_priority=priority,status='CATALOGUE_HOLDING_LEAD_ONLY' if ok else 'INELIGIBLE_CONTEXT')
def choose(cs):
    eligible=[i for i,c in enumerate(cs) if decide(c)['eligible']];order=[i for i in eligible if decide(cs[i])['volume2_priority']]+[i for i in eligible if not decide(cs[i])['volume2_priority']];out=[]
    for i in order:
        if all(cs[j]['url']!=cs[i]['url'] for j in out):out.append(i)
        if len(out)==2:break
    return out
def parse(s):
    if not isinstance(s,str):return dict(status='FORMAT_NOT_READY',candidates=[],unparsed_blocks=[],selected=[])
    boundaries=[(m.start(),m.end()) for m in re.finditer(r'-{20,}\r?\n',s)];regions=list(zip([0]+[b for a,b in boundaries],[a for a,b in boundaries]+[len(s)]));rows=[];other=[]
    for a,b in regions:
        piece=s[a:b];header=re.match(r'([\s\S]*?) \((https?://\S+)\)\r?\n',piece)
        if header:
            c=dict(index=len(rows),title=header.group(1),url=header.group(2),excerpt=piece,start=a,end=b);c['decision']=decide(c);rows.append(c)
        elif piece.strip():other.append(dict(start=a,end=b))
    if not rows:status='KNOWN_COMBINED_NO_RESULTS' if 'No results were found for the provided queries' in s else 'FORMAT_NOT_READY'
    else:status='PARTIAL_HEADER_FORMAT' if other else 'COMPLETE_HEADERS'
    return dict(status=status,candidates=rows,unparsed_blocks=other,selected=choose(rows))
def blocked(s):
    if not isinstance(s,str):return True
    s=s.lower()
    if any(s.find(t)>=0 for t in ['captcha','clientchallenge','javascript required','javascript-required','javascript is required','401 unauthorized','403 forbidden','429 too many']):return True
    return bool(re.search(r'\b(http|status|error)\s*[: ]*\s*(401|403|429)\b',s))
def validate(calls,args,urls):
    if not isinstance(calls,list) or len(calls)<1 or len(calls)>3 or len(calls)>len(urls)+1:raise ValueError('budget')
    for i,c in enumerate(calls):
        expected=args if i==0 else {'open':[{'ref_id':urls[i-1]}],'response_length':'long'}
        if c.get('kind')!=('search' if i==0 else 'holding') or c.get('args')!=expected:raise ValueError('arguments')
    return True
def anchor(s,literal,start):
    if not isinstance(s,str) or not isinstance(literal,str) or not literal or type(start)!=int or start<0 or start+len(literal)>len(s):raise ValueError('bounds')
    if s[start:start+len(literal)]!=literal:raise ValueError('literal')
    return {'start':start,'end':start+len(literal),'literal':literal}
