# V2 admits actual unpadded VERS keys as well as hash-padded keys.
"""Retain exact flat OpenITI VERS field blocks; not a general YAML loader."""
import re,hashlib

def inspect_blocks(blob):
    if not isinstance(blob,bytes) or b'\0' in blob:raise ValueError('Original non-NUL bytes required')
    text=blob.decode('utf8',errors='strict');lines=text.splitlines(keepends=True);records=[];offset=0
    for line in lines:
        if re.match(r'^\d{2}#VERS#[A-Z]+#*:',line):
            key=line.partition(':')[0];records.append(dict(key_literal=key,start_byte=offset,end_byte=offset,raw_text=''))
        elif not records or (line.strip() and not line[0].isspace()):
            raise ValueError('Only explicit flat VERS keys and indented continuations')
        records[-1]['raw_text']+=line;offset+=len(line.encode('utf8'));records[-1]['end_byte']=offset
    if not records:raise ValueError('At least one literal field required')
    assert ''.join(r['raw_text'] for r in records)==text and offset==len(blob)
    return dict(format='OPENITI_LITERAL_VERSION_BLOCKS_V1',bytes=len(blob),source_sha256=hashlib.sha256(blob).hexdigest(),records=records,
                duplicate_keys_preserved=len(records)-len({r['key_literal'] for r in records}),
                yaml_semantic_values_not_constructed=True,no_whitespace_unicode_or_line_ending_normalization=True)
