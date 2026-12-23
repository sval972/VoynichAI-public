"""E527v2: skip non-target COPY headers without interpreting their columns.

The target header, selected fields, escape semantics and limits remain v1.
"""
import re
from src.corpus.copy_text_projection import HEADER,decode_field

SKIP_HEADER=re.compile(rb'^COPY ((?:public\.)?[a-z_][a-z_0-9]*) \([^\r\n)]+\) FROM stdin;$')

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
            rows.append(dict(source_line_ordinal=line_number,fields={c:decode_field(fields[indices[c]]) for c in columns}))
            if len(rows)>maximum_rows:raise ValueError('COPY selected row bound exceeded')
            continue
        if value.startswith(b'COPY '):
            outer=SKIP_HEADER.fullmatch(value)
            if not outer:raise ValueError('Unsupported COPY header framing')
            table=outer.group(1).decode('ascii').removeprefix('public.')
            if table!=target_table:active='SKIP';continue
            match=HEADER.fullmatch(value)
            if not match:raise ValueError('Unsupported target COPY header')
            names=match.group(2).decode('ascii').split(', ')
            if len(set(names))!=len(names) or any(not re.fullmatch('[a-z_][a-z_0-9]*',c) for c in names):raise ValueError('Unsupported or duplicate COPY columns')
            seen+=1
            if seen!=1 or not set(columns)<=set(names):raise ValueError('Repeated target table or missing projected columns')
            indices={c:names.index(c) for c in columns};active='TARGET'
    if active is not None or seen!=1:raise ValueError('Unterminated COPY or target table absent')
    return dict(table=target_table,projected_columns=columns,rows=rows,selected_fields_only_decoded=True,no_SQL_execution=True)
