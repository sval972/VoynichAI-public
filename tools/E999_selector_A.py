"""Fixed wrapper/window and literal locator selection; no source truth inference."""
import json
import hashlib
import re
from datetime import datetime, timezone

CLOSED='UNUSED_NO_OLD_ROUTE_IN_THIS_NEW_NAMESPACE'
PATTERN=re.compile(r'(?<![^\s"\x27()\[\]{}<>`,])https://ufal\.mff\.cuni\.cz/[A-Za-z0-9][A-Za-z0-9._~+/-]{0,239}(?=$|[\s"\x27()\[\]{}<>`,])')

def _literal_project(envelope, call):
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
    if len(full)>16384:raise ValueError('complete representation cap')
    window = full
    remainder = len(full) - len(window)
    occurrences = []
    candidates = []
    for match in PATTERN.finditer(window):
        if match.end() == len(window) and remainder:
            continue
        url = match.group()
        if 'muscima'not in url.split('/',3)[3].lower():continue
        eligible=True
        occurrences.append(dict(start=match.start(), end=match.end(),URL=url,eligible=eligible,reason='PROPOSED_LITERAL_LOCATOR_ONLY'if eligible else'CLOSED_ROUTE_INELIGIBLE'))
        if eligible and url not in candidates:
            candidates.append(url)
    if len(occurrences)>20 or len(candidates)>5:
        raise ValueError('qualified occurrence cap')
    return dict(representation=mode, full_representation_scalars=len(full),
        serialized_return_bytes=len(serialized), window_scalars=len(window),
        unread_remainder_scalars=remainder, window=window,
        full_representation_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),
        unread_remainder_UTF8_SHA256=hashlib.sha256(full[len(full):].encode('utf8')).hexdigest(),
        window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),
        literal_occurrences=occurrences, unique_candidate_URLs=candidates,
        selected_URL=candidates[0] if candidates else None,
        tool_raised=envelope['tool_raised'],
        prediction_pass=None if envelope['tool_raised'] else bool(candidates),
        candidate_is_literal_locator_not_verified_provider_or_annotations=True)


def project(envelope,call):
 if type(envelope)is not dict or set(envelope)!={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}:raise ValueError('exact envelope')
 value=envelope['return_value'];flag=value.get('isError',False)if type(value)is dict else False
 if type(flag)is not bool:raise ValueError('explicit service flag type')
 size=len(json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8'))
 if size>2**21:raise ValueError('serialized return cap')
 error=envelope['tool_raised']is True or flag
 safe=dict(envelope)
 if error:safe['return_value']=''
 p=_literal_project(safe,call);p.pop('window',None);p['serialized_return_bytes']=size;p['explicit_tool_or_service_error']=error;p['complete_admitted_representation']=not error
 if error:
  p['prediction_pass']=None;p['selected_URL']=None;p['unique_candidate_URLs']=[];p['literal_occurrences']=[]
  for key in ['full_representation_scalars','window_scalars','unread_remainder_scalars','full_representation_UTF8_SHA256','unread_remainder_UTF8_SHA256','window_UTF8_SHA256']:p[key]=None
 return p
