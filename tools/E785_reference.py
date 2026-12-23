"""Independent character-walk locator and source-record selection."""
def reference_lines(text):
    lines=[];cursor=0
    while cursor<len(text):
        start=cursor
        while cursor<len(text) and text[cursor] not in '\r\n':cursor+=1
        end=cursor
        if cursor<len(text):
            first=text[cursor];cursor+=1
            if first=='\r' and cursor<len(text) and text[cursor]=='\n':cursor+=1
        lines.append(dict(line_index=len(lines),start=start,end=end,literal=text[start:end]))
    return lines
def heading(value):
    s=value.strip(' \t')
    if s.endswith('.'):s=s[:-1]
    if not s.isascii():return False
    # Preserve the required nonempty horizontal separator, accepting only ASCII.
    a=s.upper();prefix='ARS';suffix='NOTARIA'
    if not a.startswith(prefix) or not a.endswith(suffix):return False
    middle=a[len(prefix):len(a)-len(suffix)]
    return len(middle)>0 and all(c in ' \t' for c in middle)
def reference_locate(text):
    lines=reference_lines(text);rank=0;anchors=[]
    for index,line in enumerate(lines):
        if any(c not in ' \t' for c in line['literal']):rank+=1
        if rank<=12 and heading(line['literal']):
            anchor=line.copy();anchor['nonblank_rank']=rank;anchor['context']=lines[max(0,index-5):index+7];anchors.append(anchor)
    return anchors
def reference_candidates(rows):
    last=0;found=[]
    for row in rows:
        n=row['PDF_page']
        if type(n)!=int or n<1 or n>516 or n<last:raise ValueError('order/range')
        last=n
        if n>10 and row.get('matches') and n not in found and len(found)<3:found.append(n)
    return found
def reference_encoding(text,remaining):
    import hashlib
    if not isinstance(text,str) or type(remaining)!=int or remaining<0 or remaining>33554432:raise ValueError('inputs')
    valid=True;error=None
    try:whole=text.encode('utf-8')
    except UnicodeEncodeError as exc:
        whole=text[0:exc.start].encode('utf-8');valid=False;error=repr(exc)
    limit=262144 if remaining>=262144 else remaining
    retained=whole[0:limit]
    if not valid:status='ENCODING_ERROR_STOP'
    elif len(whole)>limit:status='BYTE_CAP_STOP'
    elif len(whole)==0:status='EMPTY'
    else:status='COMPLETE'
    return dict(body=retained,status=status,returned_codepoints=len(text),full_UTF8_bytes=len(whole) if valid else None,full_UTF8_sha256=hashlib.sha256(whole).hexdigest() if valid else None,error=error)
