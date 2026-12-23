"""Manual byte/character scanner, no heading-line producer import."""
import hashlib
def verify_lines(data,boundary,rows):
    pos=0
    for i,row in enumerate(rows):
        stop=data.find(b'\n',pos);end=len(data) if stop<0 else stop+1;raw=data[pos:end];text=raw.decode('utf8')
        assert raw and row['line_index']==i and row['physical_line_number']==i+1 and row['start_byte']==pos and row['end_byte']==end and row['raw_utf8_text'].encode('utf8')==raw and row['raw_sha256']==hashlib.sha256(raw).hexdigest()
        if raw[-2:]==b'\r\n':kind='CRLF';payload=text[:-2]
        elif raw[-1:]==b'\n':kind='LF';payload=text[:-1]
        else:kind='NONE';payload=text
        region='HEADER' if end<=boundary else 'BODY' if pos>=boundary else 'CROSSES_BODY_BOUNDARY'
        like=region=='BODY' and payload[:3]=='###';parse=None
        if like:
            j=3
            while j<len(payload) and payload[j] in ' \t':j+=1
            k=j
            while k<len(payload) and payload[k] in '|$':k+=1
            if j>3 and k>j:
                z=k
                while z<len(payload) and payload[z] in ' \t':z+=1
                marks=payload[j:k];cls='PIPE_ONLY' if all(c=='|' for c in marks) else 'DOLLAR_ONLY' if all(c=='$' for c in marks) else 'MIXED_MARKERS'
                parse=dict(marker_class=cls,gap_before_marker=payload[3:j],marker_run=marks,gap_after_marker=payload[k:z],title_original=payload[z:],title_start_byte=pos+len(payload[:z].encode('utf8')),title_end_byte=pos+len(payload.encode('utf8')))
            else:parse=dict(marker_class='UNPARSED',gap_before_marker=None,marker_run=None,gap_after_marker=None,title_original=None,title_start_byte=None,title_end_byte=None)
        assert row['newline_kind']==kind and row['region']==region and row['is_heading_like']==like and row['heading_parse']==parse
        pos=end
    assert pos==len(data) and ''.join(r['raw_utf8_text'] for r in rows).encode('utf8')==data
