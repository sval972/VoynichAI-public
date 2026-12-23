"""Fixed wrapper/window and literal locator selection; no source truth inference."""
import json
import hashlib
import re
from datetime import datetime, timezone


def project(envelope, call):
    if type(envelope) is not dict or type(envelope.get('index')) is not int or envelope['index'] != 0:
        raise ValueError('index')
    if envelope.get('call_args') != call or json.dumps(envelope.get('call_args'),sort_keys=True,separators=(',',':'),allow_nan=False)!=json.dumps(call,sort_keys=True,separators=(',',':'),allow_nan=False) or type(envelope.get('tool_raised')) is not bool:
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
    window=full[:16000];remainder=len(full)-len(window)
    folded=window.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))
    patterns=[re.compile(r'(?<![A-Za-z0-9_])(?:horae\-lsv2|horae_lsv2)(?![A-Za-z0-9_])'),re.compile(r'(?<![A-Za-z0-9_])10\.5281/zenodo\.16919911(?=$|[\s"\x27\[\](){}<>,`])')]
    occurrences=[];coverage=[]
    for group,pattern in enumerate(patterns):
        matches=[]
        for match in pattern.finditer(folded):
            if match.end()==len(window) and remainder:continue
            matches.append(dict(phrase_index=group,start=match.start(),end=match.end(),literal=window[match.start():match.end()]))
        if len(matches)>64:raise ValueError('identity occurrence cap')
        coverage.append(bool(matches));occurrences.extend(matches)
    occurrences.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']))
    return dict(representation=mode,full_representation_scalars=len(full),serialized_return_bytes=len(serialized),window_scalars=len(window),unread_remainder_scalars=remainder,window=window,
        full_representation_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(full[16000:].encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),literal_occurrences=occurrences,phrase_coverage=coverage,record_identity_literals_pass=not envelope['tool_raised']and all(coverage),tool_raised=envelope['tool_raised'],prediction_pass=None if envelope['tool_raised']else all(coverage),literal_presence_not_source_authentication=True)
