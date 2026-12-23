"""Literal embedded-layer locator; no OCR repair or historical interpretation."""
import re,hashlib
HEADER=re.compile(r'[ \t]*ARS[ \t]+NOTARIA[.]?[ \t]*',re.I|re.ASCII)
def physical_lines(text):
    rows=[]
    for m in re.finditer(r'[^\r\n]*(?:\r\n|\r|\n|$)',text):
        if m.start()==m.end():continue
        value=m.group().rstrip('\r\n')
        rows.append(dict(line_index=len(rows),start=m.start(),end=m.start()+len(value),literal=value))
    return rows
def locate(text):
    rows=physical_lines(text);rank=0;found=[]
    for i,row in enumerate(rows):
        if row['literal'].strip(' \t'):rank+=1
        if rank>12:break
        if HEADER.fullmatch(row['literal']):
            found.append(dict(**row,nonblank_rank=rank,context=rows[max(0,i-5):i+7]))
    return found
def select_candidates(rows):
    numbers=[r['PDF_page'] for r in rows]
    if any(type(n) is not int or not 1<=n<=516 for n in numbers) or numbers!=sorted(numbers):raise ValueError('page order/range')
    result=[]
    for r in rows:
        n=r['PDF_page']
        if n>10 and r.get('matches') and n not in result:
            result.append(n)
            if len(result)==3:break
    return result
def walk_pages(count,action):
    if type(count) is not int or count<1:raise ValueError('count')
    visited=[]
    for number in range(1,count+1):
        visited.append(number)
        if action(number) is False:break
    return visited
def encode_page(text,remaining):
    if type(text) is not str or type(remaining) is not int or not 0<=remaining<=33554432:raise ValueError('text/remaining')
    error=None;status='COMPLETE';full_bytes=None;full_sha=None
    try:body=text.encode('utf8');full_bytes=len(body);full_sha=hashlib.sha256(body).hexdigest()
    except UnicodeEncodeError as e:body=text[:e.start].encode('utf8');error=repr(e);status='ENCODING_ERROR_STOP'
    keep=min(262144,remaining)
    if len(body)>keep:
        body=body[:keep]
        if status=='COMPLETE':status='BYTE_CAP_STOP'
    if status=='COMPLETE' and not body:status='EMPTY'
    return dict(body=body,status=status,returned_codepoints=len(text),full_UTF8_bytes=full_bytes,full_UTF8_sha256=full_sha,error=error)
