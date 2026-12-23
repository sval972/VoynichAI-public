"""Declared qualitative coarsening, never image coordinates."""
CLASSES=('CONTINGENT_TRANSCENDENT','FLAT')
PLACES=('A','E','I','O','u','NONE')

def maps(bundle):
    o,d,p=bundle['page14'],bundle['decision'],bundle['page15']
    if o['PDF_page']!=14 or o['view_status']!='COMPLETE' or p['PDF_page']!=15 or p['view_status']!='COMPLETE':raise ValueError('complete source records required')
    fields=d['position_fields']
    if set(fields)!=set(PLACES[:-1]):raise ValueError('five fields')
    translate={'foot/left':[-1,-1],'middle/left':[-1,0],'head/left':[-1,1],'head/right':[1,1],'middle/right':[1,0],'beneath/middle':[0,-1],'beneath/left':[-1,-1],'above/left':[-1,1],'above/middle':[0,1],'above/right':[1,1]}
    out={c:{} for c in CLASSES}
    for name in PLACES[:-1]:
        f=fields[name];j=f['literal_index']
        if type(j)!=int or not 0<=j<len(o['visible_literals']):raise ValueError('anchor index')
        t=o['visible_literals'][j]
        if f['PDF_page']!=14 or t!={'text':name,'role':'PLACE_'+name,'confidence':'HIGH'} or f['value']!=name or f['relation_confidence']!='HIGH' or f['basis']!='LABELLED_DIAGRAM':raise ValueError('anchor quality')
        text=f['position_description']
        if not text.startswith('Contingent/transcendent: ') or not text.endswith('.'):raise ValueError('description')
        pieces=text[:-1].split('; flat: ')
        if len(pieces)!=2:raise ValueError('conditional description')
        for c,part in zip(CLASSES,[pieces[0][25:],pieces[1]]):
            if part not in translate:raise ValueError('unsupported relation')
            out[c][name]=translate[part][:]
    no=[x for x in o['visible_literals'] if x['role']=='SOURCE_NO_VOWEL_DEFINITION']
    if no!=[dict(text='An Aphthonge is a small Character, standing in a place where no Vowell is supposed to be: namely beneath at the right side of great Characters.',role='SOURCE_NO_VOWEL_DEFINITION',confidence='HIGH')]:raise ValueError('no-vowel anchor')
    if not any(x==dict(text='a e i o u',role='SOURCE_VOWEL_LIST',confidence='HIGH') for x in p['visible_literals']):raise ValueError('vowel list')
    if not any(x==dict(text='standing in the sixt place, they are called Aphthonges.',role='SOURCE_NO_VOWEL_DEFINITION',confidence='HIGH') for x in p['visible_literals']):raise ValueError('sixth place')
    for c in CLASSES:
        out[c]['NONE']=[1,-1]
        if len({tuple(v) for v in out[c].values()})!=6:raise ValueError('class collisions')
    return out

def validate(r,inverse=False):
    keys={'class','location'} if inverse else {'class','place'}
    if type(r)!=dict or set(r)!=keys or r['class'] not in CLASSES+ (('UNKNOWN',) if inverse else ()):raise ValueError('request schema/class')
    if inverse:
        v=r['location']
        if type(v)!=list or len(v)!=2 or any(type(i)!=int or i not in [-1,0,1] for i in v):raise ValueError('qualitative location')
    elif r['place'] not in PLACES:raise ValueError('place')

def forward(r,m):
    validate(r);return dict(request=dict(r),location=m[r['class']][r['place']][:])

def inverse(r,m):
    validate(r,True);cs=CLASSES if r['class']=='UNKNOWN' else [r['class']]
    candidates=[v for v in PLACES if any(m[c][v]==r['location'] for c in cs)]
    return dict(request=dict(r),candidates=candidates,status='NO_SUPPORTED_PLACE' if not candidates else 'UNIQUE' if len(candidates)==1 else 'AMBIGUOUS')

def output(b):
    m=maps(b)
    f=[forward({'class':c,'place':v},m) for c in CLASSES for v in PLACES]
    inv=[inverse({'class':c,'location':[x,y]},m) for c in CLASSES+('UNKNOWN',) for x in [-1,0,1] for y in [-1,0,1]]
    return dict(representation='DECLARED_QUALITATIVE_COARSENING_NOT_PIXELS',maps=m,forward=f,inverse=inv)
