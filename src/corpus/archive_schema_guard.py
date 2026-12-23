"""Metadata-only archive guards and a conservative SQL-prefix boundary.

No extraction or SQL execution. False early boundaries are deliberate: this
is not a general PostgreSQL parser or a certification of an arbitrary dump.
"""
from pathlib import PurePosixPath
import re

HARMLESS_SETUP=b"SELECT pg_catalog.set_config('search_path', '', false);"
DATA_WORDS=rb'\b(COPY|INSERT|UPDATE|DELETE|MERGE|EXECUTE|VALUES|SELECT)\b'

def member_allowed(name,kind,size,maximum_size=134217728):
    if type(name) is not str or type(size) is not int or size<0 or size>maximum_size:return False
    p=PurePosixPath(name)
    return bool(name) and not p.is_absolute() and '..' not in p.parts and '\\' not in name and ':' not in name and kind in ['REGULAR','DIRECTORY']

def schema_prefix(payload,maximum_prefix=524288):
    if type(payload) is not bytes or type(maximum_prefix) is not int or maximum_prefix<1:raise ValueError('Literal bytes and positive prefix bound required')
    head=payload[:maximum_prefix]
    # Preserve offsets while exempting this one exact pg_dump session setup.
    probe=head.replace(HARMLESS_SETUP,b' '*len(HARMLESS_SETUP))
    match=re.search(DATA_WORDS,probe,re.IGNORECASE|re.ASCII)
    end=match.start() if match else len(head)
    prefix=head[:end]
    prefix.decode('utf8')
    return dict(prefix=prefix,boundary='STOP_BEFORE_SQL_DATA_WORD' if match else 'PREFIX_CAP_OR_EOF',boundary_keyword=match.group(1).decode('ascii').upper() if match else None,source_offset=end,bound=maximum_prefix,not_general_SQL_parser=True,no_data_word_or_following_rows_decoded=True)
