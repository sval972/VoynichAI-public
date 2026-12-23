"""Position-blind package projection. Never accepts IT labels or exports rectangles."""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO,StringIO
import csv,re,stat,zipfile

TRUST=('owner-traced','owner-answered','auto-placed','auto-checked','auto')
BASE='https://ryanallen.com/voynich/glyph-map/pages/'
HEAD=dict(pages='image yale_label width height sha256 iiif_canvas iiif_image',
    words='word_id page locus word reading letters trust held_out image box_x0 box_y0 box_x1 box_y1 ink_x0 ink_y0 ink_x1 ink_y1 ink_pixels stray_pixels note',
    letters='word_id letter eva trust image pixels x0 y0 x1 y1 cx cy')
PLAIN=re.compile('[abcdefghijklmnopqrstuvxyz]+')
def need(x):
    if not x:raise ValueError('trace invariant')
def digest(b):return sha256(b).hexdigest()
def safe(path):
    for p in (path,*path.parents):
        s=p.lstat()
        need(not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&1024)
    need(path.is_file() and path.stat().st_nlink==1)

def owner(page,rec,grants,design):
    need(re.fullmatch(r'f[1-9]\d*[rv]\d*',page) and page in design)
    g,s,_,_=design[page]
    n=int(re.match('f([0-9]+)',page)[1])
    need(n!=99 and g==('f85_f86' if n in (85,86) else 'f'+str(n)))
    need(g in grants and grants[g]==s and s in ('train','validation'))
    need((rec['page'],rec['group'],rec['split'],rec['url'])==(page,g,s,BASE+page+'.zip'))
    need(re.fullmatch('[a-f0-9]{64}',rec['sha256']) and 0<rec['bytes']<8_000_000)

def table(z,page,name):
    raw=z.read(page+'/'+name+'.tsv')
    it=csv.DictReader(StringIO(raw.decode('utf8')),delimiter='\t',quoting=csv.QUOTE_NONE)
    need(it.fieldnames==HEAD[name].split())
    rows=list(it)
    need(all(None not in r and None not in r.values() for r in rows))
    return rows

def num(v):return int(v) if re.fullmatch('[0-9]{1,10}',v) else -1
def box(d,pre,size):
    x,y,X,Y=(num(d[pre+c]) for c in ('x0','y0','x1','y1'))
    return 0<=x<X<=size[0] and 0<=y<Y<=size[1]

def project(tape,offsets,words,letters,photo,size):
    def lost(reason):return {i:(reason,None,None,None) for i in offsets}
    if not words:return lost('no_locus')
    units=[]
    words=sorted(words,key=lambda w:num(w['word']))
    for j,w in enumerate(words,1):
        k=w['word_id']
        if k!=w['locus']+'.w'+str(j) or num(w['word'])!=j:return lost('word_ordinal')
        reading=w['reading'].split()
        ll=sorted(letters[k],key=lambda a:num(a['letter']))
        if not reading or len(ll)!=num(w['letters']) or len(ll)!=len(reading):return lost('letter_count')
        for i,(token,a) in enumerate(zip(reading,ll),1):
            if num(a['letter'])!=i or a['word_id']!=k or a['eva']!=token or a['trust']!=w['trust']:
                return lost('letter_index_reading_trust')
            if not PLAIN.fullmatch(token):return lost('nonliteral_unit')
            units.append((token,w,a))
    if ''.join(t for t,w,a in units)!=tape:return lost('different_map_tape')
    at={}
    p=0
    for i,(t,w,a) in enumerate(units):
        p+=len(t)
        at[p]=i
    out={}
    for r in offsets:
        need(0<r<len(tape))
        if r not in at:
            t,w,a=units[next(at[i] for i in at if i>r)]
            out[r]=('inside_unit','within',photo if w['image']==a['image']==photo else None,None)
            continue
        i=at[r]
        (_,w,a),(_,v,b)=units[i:i+2]
        cls='within' if w is v else 'between'
        trust=(a['trust'],b['trust'])
        reason='usable'
        pic=photo
        if not all(x['image']==photo for x in (w,v,a,b)):
            reason='photo'
            pic=None
        elif min(num(a['pixels']),num(b['pixels']))<=0:reason='no_ink'
        elif not all(box(x,'',size) for x in (a,b)):reason='letter_box'
        elif not all(box(x,'box_',size) for x in (w,v)):reason='word_box'
        out[r]=(reason,cls,pic,trust)
    return out

def package(raw,rec,targets):
    page=rec['page']
    need(len(raw)==rec['bytes'] and digest(raw)==rec['sha256'])
    with zipfile.ZipFile(BytesIO(raw)) as z:
        names=sorted([page+'/'+n for n in ('README.txt','words.tsv','letters.tsv','pages.tsv','masks/'+page+'.npz')])
        need(sorted(z.namelist())==names)
        for m in z.infolist():
            need(m.orig_filename==m.filename and not m.flag_bits&1 and not stat.S_ISLNK(m.external_attr>>16))
            need(m.file_size<20_000_000 or m.filename.endswith('.npz'))
        doc=z.read(page+'/README.txt').decode('utf8')
        need(all(x in doc for x in ('22 November 2026','Ryan Allen','CC BY 4.0','ZL 3b','x1/y1 exclusive',*TRUST)))
        pictures=table(z,page,'pages')
        if len(pictures)!=1 or pictures[0]['yale_label'] not in (page,page[1:]):
            return 'ambiguous_photo',{k:{i:('ambiguous_photo',None,None,None) for i in ids} for k,(t,ids) in targets.items()}
        p=pictures[0]
        size=num(p['width']),num(p['height'])
        need(min(size)>0 and p['image'] and re.fullmatch('[a-f0-9]{64}',p['sha256']))
        ww=defaultdict(list)
        ll=defaultdict(list)
        for w in table(z,page,'words'):
            need(w['page']==page and w['locus'].startswith(page+'.') and w['trust'] in TRUST)
            ww[w['locus']].append(w)
        for a in table(z,page,'letters'):
            need(a['word_id'].startswith(page+'.') and a['trust'] in TRUST)
            ll[a['word_id']].append(a)
        out={}
        for k,(t,ids) in targets.items():
            need(k.startswith(page+'.'))
            if any(a.startswith(k+'.') and a not in {w['word_id'] for w in ww[k]} for a in ll):
                out[k]={i:('orphan_letter',None,None,None) for i in ids}
            else:
                out[k]=project(t,ids,ww[k],ll,p['image'],size)
        return 'read',out

def cuts(x):
    pos=0
    out={}
    for a,b in zip(x['segments'],x['boundaries']):
        pos+=len(a)
        out[pos]=b
    return out

def nested(x,y):
    if y is None:return 'missing',{}
    if x['locus_type']!=y['locus_type']:return 'kind',{}
    if y['rule']!='uncertain':return 'rule/'+y['rule'],{}
    if 'uncertain' not in y['boundaries']:return 'no_doubt',{}
    if not all(PLAIN.fullmatch(t) for t in y['segments']):return 'nonplain',{}
    if ''.join(x['segments'])!=''.join(y['segments']):return 'different_tape',{}
    a,b=cuts(x),cuts(y)
    missing=any(k not in a and v=='certain' for k,v in b.items())
    extra=bool(a.keys()-b.keys())
    if missing or extra:return ('both_cut_failures' if extra and missing else 'missing_certain' if missing else 'additional_cut'),{}
    return 'nested',{k:int(k in a) for k,v in b.items() if v=='uncertain'}
