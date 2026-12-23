"""Independent declarative checks; no producer imports or historical certification."""
import re
def selection(rows):
    if not isinstance(rows,list) or len(rows)!=12:raise ValueError('length')
    expected=(5,6,7,8,98,99,100,101,102,103,104,105)
    for n in range(12):
        x=rows[n];i=expected[n]
        if type(x['PDF_page']) is not int or x['PDF_page']!=i:raise ValueError('page')
        if x['path']!='results/E815/v1/render/pages/page-%03d.png'%i:raise ValueError('path')
        if not isinstance(x['sha256'],str) or not re.fullmatch('[0-9a-f]{64}',x['sha256']):raise ValueError('hash')
        if not isinstance(x['pixels'],list) or len(x['pixels'])!=2:raise ValueError('shape')
        if any(type(v) is not int or v<1 for v in x['pixels']):raise ValueError('dimension')
    return True
def annotation(o,r):
    if not isinstance(o,dict):return False
    for k in ('PDF_page','path','sha256','pixels'):
        if k not in o or type(o[k]) is not type(r[k]) or o[k]!=r[k]:return False
    if o.get('prior_rendered_unviewed') is not True or o.get('view_status') not in ('COMPLETE','PARTIAL','UNREADABLE','TRUNCATED'):return False
    if not isinstance(o.get('section_id'),str) or o['section_id']=='':return False
    for k in ('printed_page_labels','observations','inferences','unknowns'):
        if not isinstance(o.get(k),list) or any(not isinstance(v,str) for v in o[k]):return False
    if not isinstance(o.get('visible_literals'),list):return False
    for t in o['visible_literals']:
        if not isinstance(t,dict):return False
        if any(not isinstance(t.get(k),str) or not t[k] for k in ('text','role')):return False
        if t.get('confidence') not in ('HIGH','MEDIUM','LOW'):return False
    return True
def sequence(rows,intents,obs,stop):
    selection(rows);n=len(obs)
    if n<1 or n>12 or n!=len(intents):raise ValueError('pairing')
    for j in range(n):
        a,b=intents[j],obs[j]
        if not annotation(b,rows[j]) or any(a.get(k)!=v for k,v in rows[j].items()):raise ValueError('identity')
        if a['utc']>b['utc'] or (j>0 and obs[j-1]['utc']>a['utc']):raise ValueError('time')
        if j+1<n and b['view_status']!='COMPLETE':raise ValueError('continued')
    last=obs[-1]
    if last['view_status']!='COMPLETE':
        if not isinstance(stop,dict):raise ValueError('missing stop')
        if type(stop.get('last_PDF_page')) is not int or stop['last_PDF_page']!=last['PDF_page'] or stop.get('reason')!='INCOMPLETE_NO_RETRY' or stop['utc']<last['utc']:raise ValueError('stop value')
        return 'PARTIAL'
    if stop is not None or n!=12:raise ValueError('schedule')
    return 'FIXED_WINDOW_READING_ONLY'
def readiness(obs,d):
    item=d['candidate']
    if item is None:return 'NOT_READY'
    if not isinstance(item,dict):raise ValueError('candidate')
    name=item.get('section_id')
    if not isinstance(name,str) or name in ('','UNKNOWN'):raise ValueError('section')
    for field in ('input','operation','output','restrictions'):
        if not isinstance(item.get(field),str) or len(item[field].strip())==0:raise ValueError('description')
    for attestation in ('complete_rule_high_attested','linked_example_high_attested'):
        if item.get(attestation) is not True:raise ValueError('attestation')
    for kind in ('rule_refs','example_refs'):
        refs=item.get(kind)
        if not isinstance(refs,list) or len(refs)==0:raise ValueError('refs')
        for ptr in refs:
            if not isinstance(ptr,dict) or type(ptr.get('PDF_page')) is not int or type(ptr.get('literal_index')) is not int:raise ValueError('pointer')
            matches=list(filter(lambda o:o['PDF_page']==ptr['PDF_page'],obs))
            if len(matches)!=1:raise ValueError('absent page')
            o=matches[0];index=ptr['literal_index']
            if o['section_id']!=name or o['view_status']!='COMPLETE' or index<0 or index>=len(o['visible_literals']):raise ValueError('context')
            t=o['visible_literals'][index];role='INSTRUCTION' if kind=='rule_refs' else 'WORKED_EXAMPLE'
            if (t['role'],t['confidence'])!=(role,'HIGH'):raise ValueError('literal')
    return 'CANDIDATE_FOR_SEPARATE_EXECUTABLE_TEST'
