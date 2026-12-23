"""Separate bounded record interpreter and candidate-set verifier; no producer imports."""
import copy
KINDS=['CONTINGENT_TRANSCENDENT','FLAT'];LABELS=['A','E','I','O','u','NONE']
DESCRIPTIONS={
 'A':('Contingent/transcendent: foot/left; flat: beneath/middle.',[-1,-1],[0,-1]),
 'E':('Contingent/transcendent: middle/left; flat: beneath/left.',[-1,0],[-1,-1]),
 'I':('Contingent/transcendent: head/left; flat: above/left.',[-1,1],[-1,1]),
 'O':('Contingent/transcendent: head/right; flat: above/middle.',[1,1],[0,1]),
 'u':('Contingent/transcendent: middle/right; flat: above/right.',[1,0],[1,1])}

def maps(b):
    p=b['page14'];q=b['page15'];d=b['decision']['position_fields']
    if type(p.get('PDF_page'))!=int or p['PDF_page']!=14 or p['view_status']!='COMPLETE' or q['PDF_page']!=15 or q['view_status']!='COMPLETE' or sorted(d)!=sorted(LABELS[:-1]):raise ValueError('source identity')
    result={k:{} for k in KINDS}
    for v,(text,a,z) in DESCRIPTIONS.items():
        f=d[v];i=f['literal_index']
        if type(i) is not int or i<0 or i>=len(p['visible_literals']):raise ValueError('index')
        anchor=p['visible_literals'][i]
        if anchor!={'text':v,'role':'PLACE_'+v,'confidence':'HIGH'} or f['PDF_page']!=14 or f['value']!=v or f['basis']!='LABELLED_DIAGRAM' or f['relation_confidence']!='HIGH' or f['position_description']!=text:raise ValueError('exact known record')
        result[KINDS[0]][v]=a[:];result[KINDS[1]][v]=z[:]
    needed=[('SOURCE_NO_VOWEL_DEFINITION','An Aphthonge is a small Character, standing in a place where no Vowell is supposed to be: namely beneath at the right side of great Characters.')]
    for role,text in needed:
        if [a for a in p['visible_literals'] if a['role']==role]!=[{'role':role,'text':text,'confidence':'HIGH'}]:raise ValueError('absence anchor')
    for role,text in [('SOURCE_VOWEL_LIST','a e i o u'),('SOURCE_NO_VOWEL_DEFINITION','standing in the sixt place, they are called Aphthonges.')]:
        if not any(a=={'text':text,'role':role,'confidence':'HIGH'} for a in q['visible_literals']):raise ValueError('page15 anchor')
    for k in KINDS:result[k]['NONE']=[1,-1]
    return result

def request(r,inv=False):
    if not isinstance(r,dict) or sorted(r)!=sorted(['class','location'] if inv else ['class','place']):raise ValueError('fields')
    if r['class'] not in KINDS+(['UNKNOWN'] if inv else []):raise ValueError('class')
    if inv:
        a=r['location']
        if type(a)!=list or len(a)!=2 or not all(type(x) is int and -1<=x<=1 for x in a):raise ValueError('location')
    elif r['place'] not in LABELS:raise ValueError('label')

def forward(r,m):
    request(r);row=[p for k,values in m.items() if k==r['class'] for v,p in values.items() if v==r['place']]
    return {'request':copy.deepcopy(r),'location':row[0][:]}

def inverse(r,m):
    request(r,True);found=set()
    for kind,values in m.items():
        if r['class'] in [kind,'UNKNOWN']:
            for v,point in values.items():
                if point==r['location']:found.add(v)
    selected=sorted(found,key=LABELS.index)
    return {'request':copy.deepcopy(r),'candidates':selected,'status':{0:'NO_SUPPORTED_PLACE',1:'UNIQUE'}.get(len(selected),'AMBIGUOUS')}

def expected(b):
    m=maps(b);out={'representation':'DECLARED_QUALITATIVE_COARSENING_NOT_PIXELS','maps':m,'forward':[],'inverse':[]}
    for k in KINDS:
        for v in LABELS:out['forward'].append(forward({'class':k,'place':v},m))
    for k in KINDS+['UNKNOWN']:
        for x in range(-1,2):
            for y in range(-1,2):out['inverse'].append(inverse({'class':k,'location':[x,y]},m))
    return out

def check(value,b):
    try:
        if type(value)!=dict:return False
        # Exact types prevent bool==int from passing equality on grid codes.
        for f in value['forward']:request(f['request']);request({'class':f['request']['class'],'location':f['location']},True)
        for inv in value['inverse']:request(inv['request'],True)
        for mapping in value['maps'].values():
            for point in mapping.values():request({'class':'UNKNOWN','location':point},True)
        return value==expected(b)
    except (KeyError,TypeError,ValueError,IndexError):return False
