"""Restricted supplied-symbol selector; not image recognition or text decoding."""
from tools.E818_contract import table
PLACES=('A','E','I','O','u')
CATEGORIES=('DAY','METAL','BODY_MEMBER','COLOUR','AGE','NATURE','STONE','TREE','BEAST','BIRD')
def validate(request):
    if type(request)!=dict or set(request)!={'planet_column','mark','place'}:raise ValueError('request schema')
    c=request['planet_column']
    if type(c)!=int or not 0<=c<7 or request['mark'] not in ('DOT','COMMA') or request['place'] not in PLACES:raise ValueError('unsupported symbol tuple')
    return True
def forward(request,cells):
    validate(request);table(cells);c=request['planet_column'];ordinal=PLACES.index(request['place']);n=ordinal+1+(5 if request['mark']=='COMMA' else 0)
    base=cells[c*11];x=cells[c*11+n]
    if base['confidence']!='HIGH':raise ValueError('base label not admitted')
    high=x['confidence']=='HIGH'
    return dict(request=dict(request),source_cell=dict(column=c,row=n),category=CATEGORIES[n-1],base_literal=base['literal'],confidence=x['confidence'],status='SUPPORTED_LITERAL' if high else 'ABSTAIN_UNCERTAIN_LITERAL',literal=x['literal'] if high else None)
def requests():return [dict(planet_column=c,mark=m,place=v) for c in range(7) for m in ['DOT','COMMA'] for v in PLACES]
