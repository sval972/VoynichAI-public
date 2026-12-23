"""Selector-first taxonomy metadata; only literal quoted default is added.

Earlier image/geometry projectors remain unchanged. Labels are opaque source
strings, never primitive characters or source-language transcriptions.
"""
import re
from src.corpus.copy_text_projection import decode_field
from src.corpus.copy_text_projection_v2 import SKIP_HEADER

TARGET_HEADER=re.compile(rb'^COPY ((?:public\.)?[a-z_][a-z_0-9]*) \(([^\r\n)]+)\) FROM stdin;$')
SIMPLE=re.compile('[a-z_][a-z_0-9]*')

def project(stream,table,columns,allowed_ids):
    if not SIMPLE.fullmatch(table) or not columns or columns[0]!='id' or len(set(columns))!=len(columns) or any(not SIMPLE.fullmatch(c) or c=='default' for c in columns):raise ValueError('Explicit simple table/selected columns required; default never decoded')
    if not allowed_ids or any(type(s) is not str or not s for s in allowed_ids):raise ValueError('Nonempty exact selector ID set required')
    active=None;seen=0;total=0;ordinal=0;rows=[];names=[];indices={}
    while True:
        line=stream.readline(1048577)
        if not line:break
        ordinal+=1;total+=len(line)
        if len(line)>1048576 or total>16777216:raise ValueError('COPY byte bound exceeded')
        value=line.removesuffix(b'\n').removesuffix(b'\r')
        if active is not None:
            if value==b'\\.':active=None;continue
            if active=='SKIP':continue
            fields=value.split(b'\t')
            if len(fields)!=len(names):raise ValueError('Field count mismatch')
            identity=decode_field(fields[indices['id']])
            if identity not in allowed_ids:continue
            projected={'id':identity}
            for c in columns[1:]:projected[c]=decode_field(fields[indices[c]])
            rows.append(dict(source_line_ordinal=ordinal,fields=projected))
            if len(rows)>10000:raise ValueError('Selected row count bound exceeded')
            continue
        if value.startswith(b'COPY '):
            outer=SKIP_HEADER.fullmatch(value)
            if not outer:raise ValueError('Unsupported COPY framing')
            if outer.group(1).decode('ascii').removeprefix('public.')!=table:active='SKIP';continue
            match=TARGET_HEADER.fullmatch(value);assert match is not None
            raw_names=match.group(2).decode('ascii').split(', ');names=[]
            for name in raw_names:
                if name=='"default"':name='default'
                elif not SIMPLE.fullmatch(name):raise ValueError('Only literal quoted default supported')
                names.append(name)
            seen+=1
            if seen!=1 or len(set(names))!=len(names) or not set(columns)<=set(names):raise ValueError('Repeated/malformed target header')
            indices={c:names.index(c) for c in columns};active='TARGET'
    if active is not None or seen!=1:raise ValueError('Target absent or unterminated COPY')
    return dict(table=table,projected_columns=columns,selector_column='id',allowed_ids=sorted(allowed_ids),rows=rows,only_selected_lineage_fields_decoded=True,quoted_default_field_not_decoded=True,no_SQL_execution=True)

def index_exact(projection,expected_ids):
    rows=projection['rows'];ids=[r['fields']['id'] for r in rows]
    if len(ids)!=len(set(ids)) or set(ids)!=set(expected_ids):raise ValueError('Duplicate, missing or unexpected selected identity')
    return {r['fields']['id']:r['fields'] for r in rows}

def references(projection,column):
    values={r['fields'][column] for r in projection['rows']}
    if not values or any(type(v) is not str or not v.isascii() or not v.isdecimal() for v in values):raise ValueError('Explicit source decimal foreign IDs required')
    return values

def join(annotations,projections):
    if not annotations or len({r['id'] for r in annotations})!=len(annotations) or any(r['image_id']!='210' for r in annotations):raise ValueError('Exact selected image210 annotations only')
    graphs=index_exact(projections['digipal_graph'],{r['graph_id'] for r in annotations});idiographs=index_exact(projections['digipal_idiograph'],references(projections['digipal_graph'],'idiograph_id'));allographs=index_exact(projections['digipal_allograph'],references(projections['digipal_idiograph'],'allograph_id'));characters=index_exact(projections['digipal_character'],references(projections['digipal_allograph'],'character_id'));rows=[]
    for annotation in annotations:
        g=graphs[annotation['graph_id']];i=idiographs[g['idiograph_id']];a=allographs[i['allograph_id']];c=characters[a['character_id']]
        if any(type(label) is not str or len(label)>128 for label in [a['name'],c['name']]):raise ValueError('Source label bound/type refusal; no repair')
        rows.append(dict(annotation_id=annotation['id'],image_id='210',graph_id=g['id'],idiograph_id=i['id'],allograph_id=a['id'],allograph_name=a['name'],character_id=c['id'],character_name=c['name'],source_taxonomy_not_primitive_unit_truth=True))
    return rows
