# LR076 v2: literal tabs/newlines; quotes are retained cell data.
"""Bounded TSV metadata matching, retaining exact cells and duplicate records."""
import csv,io

def match_metadata_tsv(text,patterns=('Baytar','بيطار')):
    if type(text) is not str or len(text)>26214400:raise ValueError('Bounded decoded metadata required')
    if not isinstance(patterns,(list,tuple)) or not patterns or any(type(p) is not str or not p for p in patterns):raise ValueError('Literal nonempty patterns required')
    reader=csv.reader(io.StringIO(text,newline=''),delimiter='\t',strict=True,quoting=csv.QUOTE_NONE);headers=next(reader,None)
    if not headers or any(not h for h in headers) or len(set(headers))!=len(headers):raise ValueError('Distinct nonempty metadata headers required')
    matches=[];n=0
    for values in reader:
        if len(values)!=len(headers):raise ValueError('Metadata field count mismatch at record '+str(n+1))
        n+=1;found={p:[h for h,v in zip(headers,values) if p.casefold() in v.casefold()] for p in patterns};found={p:cols for p,cols in found.items() if cols}
        if found:matches.append(dict(record_index=n,source_line_end=reader.line_num,matching_columns=found,fields=dict(zip(headers,values))))
    return dict(headers=headers,metadata_records=n,patterns=list(patterns),matches=matches,case_insensitive_literal_matching=True,no_cell_normalization_or_deduplication=True)
