PAGES=[16,31]
PATHS={16: 'results/E820/v1/render/pages/page-016.png', 31: 'results/E824/v1/render/pages/page-031.png'}
STATUSES=['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED']

def selection(rows):
    if type(rows) is not list or len(rows)!=2:raise ValueError('two rows')
    if [r.get('PDF_page') for r in rows]!=PAGES:raise ValueError('order')
    for r in rows:
        if type(r.get('PDF_page')) is not int:raise ValueError('integer page')
        if r.get('path')!=PATHS[r['PDF_page']]:raise ValueError('original path')
        h=r.get('sha256');p=r.get('pixels')
        if type(h) is not str or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('digest')
        if type(p) is not list or len(p)!=2 or any(type(x) is not int or x<=0 for x in p):raise ValueError('pixels')
    return True

def annotation(o,row):
    if type(o) is not dict or any(o.get(k)!=row[k] for k in ['PDF_page','path','sha256','pixels']):return False
    if o.get('view_status') not in STATUSES or o.get('repeated_known_development') is not True:return False
    for key in ['observations','inferences','unknowns']:
        if type(o.get(key)) is not list or any(type(s) is not str for s in o[key]):return False
    if type(o.get('transcriptions')) is not list:return False
    return all(type(t) is dict and type(t.get('subject')) is str and bool(t['subject']) and type(t.get('text')) is str and bool(t['text']) and t.get('confidence') in ['HIGH','MEDIUM','LOW'] for t in o['transcriptions'])

def sequence(rows,intents,observations,stop):
    selection(rows)
    if len(intents)!=len(observations) or not 1<=len(observations)<=2:raise ValueError('pending/count')
    incomplete=False
    for i,o in enumerate(observations):
        r=rows[i];v=intents[i]
        if not annotation(o,r) or any(v.get(k)!=r[k] for k in r):raise ValueError('row mismatch')
        if incomplete or not v['utc']<=o['utc'] or (i and observations[i-1]['utc']>v['utc']):raise ValueError('order')
        incomplete=o['view_status']!='COMPLETE'
    if incomplete:
        if not stop or stop.get('last_PDF_page')!=observations[-1]['PDF_page'] or stop.get('reason')!='INCOMPLETE_NO_RETRY' or stop['utc']<observations[-1]['utc']:raise ValueError('stop')
    elif len(observations)!=2 or stop is not None:raise ValueError('unfinished')
    return 'PARTIAL' if incomplete else 'TRANSCRIPTION_PREPARATION_ONLY'

from tools.E826_forms import forms
