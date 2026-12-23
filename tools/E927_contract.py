"""Fixed wrapper/window and literal locator selection; no source truth inference."""
import json
import hashlib
import re
from datetime import datetime, timezone

CLOSED='https://diuf.unifr.ch/main/hisdoc/diva-hisdb'
PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&=.-])https://(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)*unifr\.ch/[A-Za-z0-9][A-Za-z0-9._~/-]{0,239}(?=$|[\s"\x27()\[\]{}<>`,])')

def project(envelope, call):
    if type(envelope) is not dict or type(envelope.get('index')) is not int or envelope['index'] != 0:
        raise ValueError('index')
    if envelope.get('call_args') != call or type(envelope.get('tool_raised')) is not bool:
        raise ValueError('arguments/exception flag')
    dates = []
    for key in ['started_utc', 'finished_utc']:
        value = envelope.get(key)
        if type(value) is not str:
            raise ValueError('time type')
        date = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if date.tzinfo is None or date.utcoffset() != timezone.utc.utcoffset(date):
            raise ValueError('UTC time')
        dates.append(date)
    if dates[1] < dates[0]:
        raise ValueError('chronology')
    value = envelope['return_value']
    serialized = json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf8')
    if len(serialized) > 2**21:
        raise ValueError('serialized return cap')
    if type(value) is str:
        mode, full = 'STRING', value
    elif type(value) is dict and type(value.get('content')) is list:
        mode = 'ORDERED_TEXT_BLOCKS'
        full = '\n'.join(x['text'] for x in value['content'] if type(x) is dict and x.get('type') == 'text' and type(x.get('text')) is str)
    else:
        mode = 'CANONICAL_JSON'
        full = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    window = full[:16000]
    remainder = len(full) - len(window)
    return dict(representation=mode, full_representation_scalars=len(full),
        serialized_return_bytes=len(serialized), window_scalars=len(window), unread_remainder_scalars=remainder,
        window=window,full_representation_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),
        unread_remainder_UTF8_SHA256=hashlib.sha256(full[16000:].encode('utf8')).hexdigest(),
        window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),tool_raised=envelope['tool_raised'])
