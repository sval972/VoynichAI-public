"""Separate source-record evaluation; no producer import or historical certification."""
from tools.E818_reference import table
def validate(x):
    if not isinstance(x,dict) or sorted(x)!=['mark','place','planet_column']:raise ValueError('input fields')
    if type(x['planet_column']) is not int or x['planet_column']<0 or x['planet_column']>6:raise ValueError('column')
    if x['mark'] not in ['DOT','COMMA'] or x['place'] not in ['A','E','I','O','u']:raise ValueError('mode/ordinal')
    return True
def expected(request,values):
    validate(request);table(values)
    symbolic={('DOT','A'):'DAY',('DOT','E'):'METAL',('DOT','I'):'BODY_MEMBER',('DOT','O'):'COLOUR',('DOT','u'):'AGE',('COMMA','A'):'NATURE',('COMMA','E'):'STONE',('COMMA','I'):'TREE',('COMMA','O'):'BEAST',('COMMA','u'):'BIRD'}
    category=symbolic[(request['mark'],request['place'])]
    rows=['BASE','DAY','METAL','BODY_MEMBER','COLOUR','AGE','NATURE','STONE','TREE','BEAST','BIRD'];n=rows.index(category);column=request['planet_column']
    selected=next(x for x in values if x['column']==column and x['row']==n);base=next(x for x in values if x['column']==column and x['row']==0)
    if base['confidence']!='HIGH':raise ValueError('uncertain base')
    confidence=selected['confidence'];value=selected['literal'] if confidence=='HIGH' else None
    status='SUPPORTED_LITERAL' if confidence=='HIGH' else 'ABSTAIN_UNCERTAIN_LITERAL'
    return {'request':dict(request),'source_cell':{'column':column,'row':n},'category':category,'base_literal':base['literal'],'confidence':confidence,'status':status,'literal':value}
def check(record,request,values):
    try:
        if not isinstance(record,dict):return False
        validate(record['request']);ref=record['source_cell']
        if not isinstance(ref,dict) or type(ref.get('column')) is not int or type(ref.get('row')) is not int:return False
        return record==expected(request,values)
    except (ValueError,KeyError,TypeError,StopIteration):return False
def requests():
    result=[]
    for column in range(7):
        for kind in ('DOT','COMMA'):
            for index in range(5):result.append({'planet_column':column,'mark':kind,'place':('A','E','I','O','u')[index]})
    return result
