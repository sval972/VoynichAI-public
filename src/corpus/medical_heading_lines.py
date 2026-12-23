"""Literal byte-preserving line/markup inventory; no semantic name assignment."""
import re,hashlib
PATTERN=re.compile(r'^###([ \t]+)([|$]+)([ \t]*)(.*)$')
def heading_lines(data,body_start_byte):
    if not isinstance(data,bytes) or not 0<=body_start_byte<=len(data):raise ValueError('UTF8 bytes and in-source body boundary required')
    data.decode('utf8');parts=data.split(b'\n');offset=0
    for i,part in enumerate(parts):
        if i==len(parts)-1 and not part:break
        raw=part+(b'\n' if i<len(parts)-1 else b'');end=offset+len(raw);text=raw.decode('utf8')
        newline='CRLF' if raw.endswith(b'\r\n') else 'LF' if raw.endswith(b'\n') else 'NONE'
        payload=raw[:-2] if newline=='CRLF' else raw[:-1] if newline=='LF' else raw;payload=payload.decode('utf8')
        region='HEADER' if end<=body_start_byte else 'BODY' if offset>=body_start_byte else 'CROSSES_BODY_BOUNDARY'
        like=region=='BODY' and payload.startswith('###');parse=None
        if like:
            m=PATTERN.fullmatch(payload)
            if m:
                gap,marks,gap2,title=m.groups();kind='PIPE_ONLY' if set(marks)=={'|'} else 'DOLLAR_ONLY' if set(marks)=={'$'} else 'MIXED_MARKERS';a=offset+len(payload[:m.start(4)].encode('utf8'))
                parse=dict(marker_class=kind,gap_before_marker=gap,marker_run=marks,gap_after_marker=gap2,title_original=title,title_start_byte=a,title_end_byte=offset+len(payload.encode('utf8')))
            else:parse=dict(marker_class='UNPARSED',gap_before_marker=None,marker_run=None,gap_after_marker=None,title_original=None,title_start_byte=None,title_end_byte=None)
        yield dict(line_index=i,physical_line_number=i+1,start_byte=offset,end_byte=end,raw_utf8_text=text,raw_sha256=hashlib.sha256(raw).hexdigest(),newline_kind=newline,region=region,is_heading_like=like,heading_parse=parse)
        offset=end
