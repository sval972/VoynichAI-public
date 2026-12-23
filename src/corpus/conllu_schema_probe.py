"""Schema-only observations; not a CoNLL-U parser or word representation."""
import re


def inspect_line(text):
    if not isinstance(text,str):raise ValueError('Literal decoded text required')
    line=text.rstrip('\r\n')
    if not line:return dict(kind='BLANK',columns=None,id_kind=None,ten_columns=None)
    if line.startswith('#'):return dict(kind='COMMENT',columns=None,id_kind=None,ten_columns=None)
    fields=line.split('\t');identifier=fields[0]
    kind='INTEGER' if re.fullmatch('[1-9][0-9]*',identifier) else 'MWT_RANGE' if re.fullmatch('[1-9][0-9]*-[1-9][0-9]*',identifier) else 'EMPTY_NODE' if re.fullmatch('[1-9][0-9]*[.][1-9][0-9]*',identifier) else 'UNKNOWN'
    return dict(kind='RECORD',columns=len(fields),id_kind=kind,ten_columns=len(fields)==10)
