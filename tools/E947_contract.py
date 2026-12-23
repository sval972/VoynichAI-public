"""Fixed wrapper/window and literal locator selection; no source truth inference."""
import json
import hashlib
import re
from datetime import datetime, timezone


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
    window = full[:8000]
    remainder = len(full) - len(window)
    occurrences=[];coverage=[]
    folded=window.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))
    for index,words in enumerate([['gasparis','schotti'],['schola','steganographica']]):
        pat=re.compile(r'(?<![A-Za-z0-9_])'+r'\s+'.join(words)+r'(?![A-Za-z0-9_])')
        found=[]
        for match in pat.finditer(folded):
            if match.end()==len(window) and remainder:continue
            found.append(dict(phrase_index=index,start=match.start(),end=match.end(),literal=window[match.start():match.end()]))
        if len(found)>20:raise ValueError('phrase occurrence cap')
        coverage.append(bool(found));occurrences.extend(found)
    occurrences.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']))
    return dict(representation=mode,full_representation_scalars=len(full),serialized_return_bytes=len(serialized),window_scalars=len(window),unread_remainder_scalars=remainder,window=window,
        full_representation_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(full[8000:].encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),
        literal_occurrences=occurrences,phrase_coverage=coverage,tool_raised=envelope['tool_raised'],prediction_pass=None if envelope['tool_raised']else all(coverage),literal_presence_not_source_authentication=True)
