"""Selector-first COPY projection; only image identity precedes the gate."""
import re
from src.corpus.copy_text_projection import HEADER,decode_field
from src.corpus.copy_text_projection_v2 import SKIP_HEADER

def project_training_copy(stream,target_table,columns,identity_column,allowed_identities):
    if identity_column not in columns or not allowed_identities or any(type(x) is not str for x in allowed_identities):raise ValueError('Explicit image identity gate required')
    active=None;names=[];indices={};rows=[];seen=0;total=0;line_number=0
    while True:
        line=stream.readline(1048577)
        if not line:break
        line_number+=1;total+=len(line)
        if len(line)>1048576 or total>16777216:raise ValueError('COPY stream bound exceeded')
        value=line[:-1] if line.endswith(b'\n') else line
        if value.endswith(b'\r'):value=value[:-1]
        if active is not None:
            if value==b'\\.':active=None;continue
            if active=='SKIP':continue
            fields=value.split(b'\t')
            if len(fields)!=len(names):raise ValueError('COPY row field count differs')
            identity=decode_field(fields[indices[identity_column]])
            if identity not in allowed_identities:continue
            projected={c:identity if c==identity_column else decode_field(fields[indices[c]]) for c in columns};rows.append(dict(source_line_ordinal=line_number,fields=projected))
            if len(rows)>10000:raise ValueError('TRAIN row bound exceeded')
            continue
        if value.startswith(b'COPY '):
            outer=SKIP_HEADER.fullmatch(value)
            if not outer:raise ValueError('Unsupported COPY framing')
            table=outer.group(1).decode('ascii').removeprefix('public.')
            if table!=target_table:active='SKIP';continue
            match=HEADER.fullmatch(value)
            if not match:raise ValueError('Unsupported target COPY header')
            names=match.group(2).decode('ascii').split(', ');seen+=1
            if seen!=1 or len(names)!=len(set(names)) or not set(columns)<=set(names):raise ValueError('Repeated/malformed target COPY')
            indices={c:names.index(c) for c in columns};active='TARGET'
    if active is not None or seen!=1:raise ValueError('Unterminated COPY or target absent')
    return dict(table=target_table,projected_columns=columns,selector_column=identity_column,allowed_identities=sorted(allowed_identities),rows=rows,nonTRAIN_geometry_not_decoded=True,no_SQL_execution=True)
