"""Conservative extraction from retained public HTML; no execution of source text."""
from html.parser import HTMLParser
import json,re

class Props(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.items=[]
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if value and value.startswith('{'):
                try:self.items.append(dict(attribute=name,value=json.loads(value)))
                except json.JSONDecodeError:pass

def walk(value,path=()):
    if isinstance(value,dict):
        yield path,value
        for k,v in value.items():yield from walk(v,path+(k,))
    elif isinstance(value,list):
        for i,v in enumerate(value):yield from walk(v,path+(i,))

def parse(html_text,expected_url,header_revision=None):
    p=Props();p.feed(html_text);evidence={'revision':[],'bytes':[],'download':[],'requireAuth':[]}
    if header_revision:evidence['revision'].append(dict(value=header_revision,path=['public_header','X-Repo-Commit']))
    for i,item in enumerate(p.items):
        for path,o in walk(item['value']):
            loc=[i,item['attribute']]+list(path)
            if o.get('name')=='main' and 'targetCommit' in o:evidence['revision'].append(dict(value=o['targetCommit'],path=loc+['targetCommit']))
            if 'fileSize' in o:evidence['bytes'].append(dict(value=o['fileSize'],path=loc+['fileSize']))
            if 'downloadUrl' in o:
                evidence['download'].append(dict(value=o['downloadUrl'],path=loc+['downloadUrl']))
                if 'requireAuth' in o:evidence['requireAuth'].append(dict(value=o['requireAuth'],path=loc+['requireAuth']))
    def unique(k):
        vals={json.dumps(z['value'],sort_keys=True) for z in evidence[k]}
        if len(vals)>1:raise ValueError('Conflicting '+k)
        return json.loads(next(iter(vals))) if vals else None
    values={k:unique(k) for k in evidence}
    if values['revision'] is not None and not re.fullmatch('[0-9a-f]{40}',values['revision']):raise ValueError('Invalid revision')
    if values['bytes'] is not None and (type(values['bytes']) is not int or values['bytes']<=0):raise ValueError('Invalid bytes')
    if values['download'] is not None and values['download']!=expected_url:raise ValueError('Unexpected download route')
    if values['requireAuth'] is not None and type(values['requireAuth']) is not bool:raise ValueError('Invalid auth flag')
    ready=all(v is not None for v in values.values()) and values['requireAuth'] is False
    return dict(values=values,evidence=evidence,readiness='READY_AS_STATED' if ready else 'NOT_READY',file_content_hash='UNKNOWN')
