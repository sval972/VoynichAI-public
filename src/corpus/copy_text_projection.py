"""Restricted pg_dump COPY text projection; never execute the dump.

Only explicitly selected fields are unescaped/UTF-8 decoded. Other tables and
columns remain uninterpreted byte framing. Unsupported syntax refuses.
"""
import re

HEADER=re.compile(rb'^COPY ((?:public\.)?[a-z_][a-z_0-9]*) \(([a-z_0-9, ]+)\) FROM stdin;$')

def decode_field(raw):
    if type(raw) is not bytes:raise ValueError('Literal COPY field bytes required')
    if raw==b'\\N':return None
    out=bytearray();i=0;escapes={ord('b'):8,ord('f'):12,ord('n'):10,ord('r'):13,ord('t'):9,ord('v'):11}
    while i<len(raw):
        c=raw[i];i+=1
        if c!=92:out.append(c);continue
        if i==len(raw):raise ValueError('Trailing COPY escape unsupported')
        c=raw[i];i+=1
        if c in escapes:out.append(escapes[c])
        elif 48<=c<=55:
            digits=bytes([c])
            while len(digits)<3 and i<len(raw) and 48<=raw[i]<=55:digits+=bytes([raw[i]]);i+=1
            value=int(digits,8)
            if value>255:raise ValueError('Octal byte out of supported range')
            out.append(value)
        elif c==ord('x'):
            digits=b''
            while len(digits)<2 and i<len(raw) and raw[i] in b'0123456789abcdefABCDEF':digits+=bytes([raw[i]]);i+=1
            if not digits:raise ValueError('Hex escape requires a digit')
            out.append(int(digits,16))
        else:out.append(c)
    return bytes(out).decode('utf8')

def project_copy(stream,target_table,columns,maximum_line_bytes=1048576,maximum_total_bytes=16777216,maximum_rows=10000):
    if not re.fullmatch('[a-z_][a-z_0-9]*',target_table) or not isinstance(columns,list) or not columns or len(set(columns))!=len(columns) or any(not re.fullmatch('[a-z_][a-z_0-9]*',c) for c in columns):raise ValueError('Explicit simple table and distinct column names required')
    active=None;names=[];indices={};rows=[];seen=0;total=0;line_number=0
    while True:
        line=stream.readline(maximum_line_bytes+1)
        if not line:break
        line_number+=1;total+=len(line)
        if len(line)>maximum_line_bytes or total>maximum_total_bytes:raise ValueError('COPY stream bound exceeded')
        value=line[:-1] if line.endswith(b'\n') else line
        if value.endswith(b'\r'):value=value[:-1]
        if active is not None:
            if value==b'\\.':active=None;continue
            if active=='SKIP':continue
            fields=value.split(b'\t')
            if len(fields)!=len(names):raise ValueError('COPY row field count differs')
            projected={c:decode_field(fields[indices[c]]) for c in columns}
            rows.append(dict(source_line_ordinal=line_number,fields=projected))
            if len(rows)>maximum_rows:raise ValueError('COPY selected row bound exceeded')
            continue
        if value.startswith(b'COPY '):
            match=HEADER.fullmatch(value)
            if not match:raise ValueError('Unsupported COPY header')
            table=match.group(1).decode('ascii').removeprefix('public.');names=match.group(2).decode('ascii').split(', ')
            if len(set(names))!=len(names) or any(not re.fullmatch('[a-z_][a-z_0-9]*',c) for c in names):raise ValueError('Unsupported or duplicate COPY columns')
            if table==target_table:
                seen+=1
                if seen!=1 or not set(columns)<=set(names):raise ValueError('Repeated target table or missing projected columns')
                indices={c:names.index(c) for c in columns};active='TARGET'
            else:active='SKIP'
    if active is not None or seen!=1:raise ValueError('Unterminated COPY or target table absent')
    return dict(table=target_table,projected_columns=columns,rows=rows,selected_fields_only_decoded=True,no_SQL_execution=True)
