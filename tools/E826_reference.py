"""Separate declarative record checks, no producer import."""
import re

def selection(rows):
    if not isinstance(rows,list) or len(rows)!=2:raise ValueError('selection length')
    for n,expected in enumerate((16,31)):
        x=rows[n]
        if type(x['PDF_page'])!=int or x['PDF_page']!=expected:raise ValueError('page')
        if x['path']!={16: 'results/E820/v1/render/pages/page-016.png', 31: 'results/E824/v1/render/pages/page-031.png'}[expected]:raise ValueError('PNG path')
        if not isinstance(x['sha256'],str) or re.fullmatch('[0-9a-f]{64}',x['sha256']) is None:raise ValueError('hash')
        if not isinstance(x['pixels'],list) or len(x['pixels'])!=2:raise ValueError('dimensions')
        for z in x['pixels']:
            if type(z)!=int or z<1:raise ValueError('dimension value')
    return True

def annotation(o,row):
    if not isinstance(o,dict):return False
    if any(k not in o or o[k]!=row[k] for k in ('PDF_page','path','sha256','pixels')):return False
    if o.get('view_status') not in ('COMPLETE','PARTIAL','UNREADABLE','TRUNCATED'):return False
    if o.get('repeated_known_development') is not True:return False
    for k in ('observations','inferences','unknowns'):
        if not isinstance(o.get(k),list) or any(not isinstance(x,str) for x in o[k]):return False
    a=o.get('transcriptions')
    if not isinstance(a,list):return False
    for t in a:
        if not isinstance(t,dict):return False
        for k in ('subject','text'):
            if not isinstance(t.get(k),str) or not t[k]:return False
        if t.get('confidence') not in ('HIGH','MEDIUM','LOW'):return False
    return True

def sequence(rows,intents,observations,stop):
    selection(rows)
    n=len(observations)
    if n<1 or n>2 or len(intents)!=n:raise ValueError('unpaired or wrong count')
    for j in range(n):
        a,b=intents[j],observations[j]
        if not annotation(b,rows[j]):raise ValueError('annotation')
        if any(a.get(k)!=v for k,v in rows[j].items()):raise ValueError('intent')
        if a['utc']>b['utc'] or (j>0 and observations[j-1]['utc']>a['utc']):raise ValueError('time')
        if j<n-1 and b['view_status']!='COMPLETE':raise ValueError('post-stop')
    last=observations[-1]
    if last['view_status']=='COMPLETE':
        if n!=2 or stop is not None:raise ValueError('incomplete schedule')
        return 'TRANSCRIPTION_PREPARATION_ONLY'
    if not isinstance(stop,dict) or stop.get('reason')!='INCOMPLETE_NO_RETRY' or stop.get('last_PDF_page')!=last['PDF_page'] or stop['utc']<last['utc']:raise ValueError('stop record')
    return 'PARTIAL'

from tools.E826_forms_reference import forms
