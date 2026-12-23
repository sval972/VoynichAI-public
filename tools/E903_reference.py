"""Separate window/URI implementation; no producer interpretation import."""
import json
import hashlib
import string
import datetime

def project(raw, expected):
    if type(raw) != dict or type(raw.get('index')) != int or raw['index'] != 0:
        raise ValueError('identity')
    if raw.get('call_args') != expected or type(raw.get('tool_raised')) != bool:
        raise ValueError('call')
    instants = []
    for field in ('started_utc', 'finished_utc'):
        if type(raw.get(field)) != str:
            raise ValueError('time')
        t = datetime.datetime.fromisoformat(raw[field].replace('Z', '+00:00'))
        if t.tzinfo is None or t.utcoffset() != datetime.timedelta(0):
            raise ValueError('timezone')
        instants.append(t)
    if instants[0] > instants[1]:
        raise ValueError('order')
    result = raw['return_value']
    length = len(json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode('utf-8'))
    if length > 2097152:
        raise ValueError('cap')
    if isinstance(result, str):
        kind, text = 'STRING', result
    elif isinstance(result, dict) and type(result.get('content')) == list:
        seq = []
        for block in result['content']:
            if type(block) == dict and block.get('type') == 'text' and type(block.get('text')) == str:
                seq.append(block['text'])
        kind, text = 'ORDERED_TEXT_BLOCKS', '\n'.join(seq)
    else:
        kind = 'CANONICAL_JSON'
        text = json.dumps(result, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    win = text[0:8000]
    tail = len(text) - len(win)
    prefix = 'https://library.si.edu/digital-library/book/'
    alnum = set(string.ascii_letters + string.digits)
    slugchars = alnum | set('._~-')
    bad_before = alnum | set('_:/.-')
    bad_after = alnum | set('._~/?#%&=+-')
    hits = []
    unique = []
    cursor = 0
    while True:
        first = win.find(prefix, cursor)
        if first < 0:
            break
        cursor = first + 1
        if first and win[first-1] in bad_before:
            continue
        pos = first + len(prefix)
        if pos == len(win) or win[pos] not in alnum:
            continue
        end = pos
        while end < len(win) and win[end] in slugchars:
            end += 1
        if end-pos > 150 or (end < len(win) and win[end] in bad_after):
            continue
        if end == len(win) and tail:
            continue
        uri = win[first:end]
        hits.append({'start': first, 'end': end, 'URL': uri})
        if uri not in unique:
            unique.append(uri)
    if len(hits) > 20:
        raise ValueError('count')
    return {'representation': kind, 'full_representation_scalars': len(text),
        'serialized_return_bytes': length, 'window_scalars': len(win),
        'unread_remainder_scalars': tail, 'window': win,
        'window_UTF8_SHA256': hashlib.sha256(win.encode('utf-8')).hexdigest(),
        'literal_occurrences': hits, 'unique_candidate_URLs': unique,
        'selected_URL': unique[0] if unique else None, 'tool_raised': raw['tool_raised'],
        'prediction_pass': None if raw['tool_raised'] else bool(unique),
        'candidate_is_literal_locator_not_verified_holding': True}
