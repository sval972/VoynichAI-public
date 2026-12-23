"""Lossless development manifest index and exact-ID source comparison.

No plaintext correction, Unicode normalization, fuzzy alignment or word claim.
"""
import re
from collections import defaultdict
VIEWS=('RAW_PAYLOAD','ASCII_OUTER_TRIM','NONLAYOUT')

def index_manifest(raw):
    if not isinstance(raw,bytes):raise TypeError('Raw bytes required')
    raw.decode('utf8')
    rows=[];offset=0
    while offset<len(raw):
        lf=raw.find(b'\n',offset);end=len(raw) if lf<0 else lf+1;line=raw[offset:end]
        delim='NONE' if lf<0 else 'CRLF' if line.endswith(b'\r\n') else 'LF'
        payload_end=end-(2 if delim=='CRLF' else 1 if delim=='LF' else 0)
        content=raw[offset:payload_end];tab=content.find(b'\t')
        key=None if tab<0 else content[:tab].decode('utf8');payload=None if tab<0 else content[tab+1:].decode('utf8')
        match=None if key is None else re.fullmatch(r'([1-9][0-9]*)-([1-9][0-9]*)',key,flags=re.ASCII)
        rows.append(dict(row_index=len(rows),start_byte=offset,end_byte=end,newline_kind=delim,raw_utf8_text=line.decode('utf8'),id_text=key,payload_text=payload,payload_byte_interval=None if tab<0 else [offset+tab+1,payload_end],id_valid=bool(match),page_id=None if match is None else match.group(1),page_line_ordinal=None if match is None else int(match.group(2)),status='VALID_ID' if match else 'NO_TAB' if tab<0 else 'INVALID_ID'))
        offset=end
    return dict(rows=rows,indexed_bytes=offset,coordinate_unit='ORIGINAL_UTF8_BYTES',no_content_repair=True)

def project(text,view):
    if view=='RAW_PAYLOAD':return text
    if view=='ASCII_OUTER_TRIM':return text.strip(' \t')
    if view=='NONLAYOUT':return ''.join(c for c in text if not c.isspace())
    raise ValueError('Unknown frozen view')

def compare_exact_ids(old_rows,author_rows):
    old=defaultdict(list);new=defaultdict(list);invalid=[]
    for row in old_rows:old[row['id_text']].append(row)
    for row in author_rows:
        if row['id_valid']:new[row['id_text']].append(row)
        else:invalid.append(row)
    records=[]
    for key in sorted(set(old)|set(new)):
        left=old[key];right=new[key];status='DUPLICATE_ID_BLOCKS_PAIRING' if len(left)>1 or len(right)>1 else 'AUTHOR_ONLY' if not left else 'OLD_ONLY' if not right else 'UNIQUE_PAIR'
        views={}
        if status=='UNIQUE_PAIR':
            for view in VIEWS:
                a=project(left[0]['payload_text'],view);b=project(right[0]['payload_text'],view);views[view]=dict(old=a,author=b,equal=a==b)
        records.append(dict(id_text=key,status=status,old_rows=left,author_rows=right,views=views))
    return dict(records=records,invalid_author_rows=invalid,all_old_rows_retained=sum(len(x['old_rows']) for x in records)==len(old_rows),all_author_rows_retained=sum(len(x['author_rows']) for x in records)+len(invalid)==len(author_rows),no_fuzzy_alignment_or_source_repair=True)
