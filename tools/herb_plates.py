"""Text references only. No URL, image or manuscript reader."""
from pathlib import Path
import hashlib, re, csv, collections,json
root=Path(__file__).resolve().parents[1]
def lines(k,h):
    data=(root/f'literature/raw/Flora_20261221/{k}.txt').read_bytes()
    assert hashlib.sha256(data).hexdigest()==h
    return data.decode('utf-8-sig').splitlines()
if not __debug__:raise SystemExit(2)
a=lines(72056,'3e61b0b0e78137fccac4e8d89bfc5d333d993509492844ad75d984e5bacb24c2')
b=lines(56288,'dd137e7dbc65041f3d8873bce68f8fe5fbf6c0bc014a56aad87b2568a4b9a36e')
c=lines(73825,'fb65958f7e90e7c4c8a7a54f0e90c192308ce6a20d64b24339eba4152885a550')
def records():
    for k,l,lo,hi,r in [('D',a,295,516,r'^ +([IVXLC]+)\.'),('T',b,35,85,r'^ +PLATE ([IVXLC]+)\.')]:
        seq=[(i,re.match(r,l[i-1])[1]) for i in range(lo,hi+1) if re.match(r,l[i-1])]
        for (i,no),(j,_) in zip(seq,seq[1:]+[(hi+1,None)]):
            for raw in re.findall('_([^_]+)_',' '.join(l[i-1:j-1])):
                for phrase in re.sub(r'\d+','',raw).split(' and '):
                    name=' '.join(phrase.split())
                    if name!='Fleur-de-luce' and name!='Arum family':yield k,no,name.lower(),i
def desc():
    arr=[(i+1,s) for i,s in enumerate(c) if re.match(r'^  \*.+_',s)]
    for (i,s),(j,_) in zip(arr,arr[1:]+[(9831,None)]):
        n=re.search(r'_([^\W\d_]+ [^\W\d_]+)\._$',s)
        if not n:continue
        body='\n'.join(c[i:j-1]).split('[Illustration:')[0]
        yield n[1].lower(),i,body
def caps(k):
 l=a if k=='D' else b
 for i,s in enumerate(l):
    match=re.fullmatch(r'  PLATE ([IVXLC]+)',s) if k=='D' else re.fullmatch(r'\[Illustration: _PLATE ([IVXLC]+)\._\]',s)
    if match:
        yield match[1],(i+1,' '.join(l[i+1:i+18]).split(']')[0].strip() if k=='D' else ' '.join(l[i+1:i+20]).split('*')[0].strip())

# Directed reading of the matched descriptions. Heading -> supporting line span.
positive={4300:'4313-16',4651:'4668-70',4723:'4740-42',4783:'4800-04',
          5052:'5073-75',5149:'5170-71',5277:'5295-96'}
contrary={375:'383',938:'959-60',3272:'3284-89',6535:'6550-51',
          8518:'8537-38',9225:'9252-53',9285:'9309'}
mixed={2743,4686,4977,6594,7071,7181,8711,9548,9655}
unclear={1361,4473,6662,7784,8028,8128,9123}
previous=(root/'reports/plant_document_keys.json').read_bytes()
assert hashlib.sha256(previous).hexdigest()=='5f5e3d7f14182aad0fad60d69ea4ae2cea1ecc21c798e787924c42e678ccc1fc'
prior=json.loads(previous)['entries']
keys=list(desc())
flora={n:(i,t) for n,i,t in keys}
assert len(flora)==len(keys)==299
entries=list(records())
times=collections.Counter(n for k,o,n,i in entries)
rows=[]
def roman(i):
    t=''
    for v,ch in [(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:
        t+=ch*(i//v)
        i%=v
    return t
for k,count in [('D',104),('T',10)]:
    r=[(o,n,i) for l,o,n,i in entries if k==l]
    cap=dict(caps(k))
    assert len(list(caps(k)))==count
    assert list(cap)==list(dict.fromkeys(o for o,n,i in r))==[roman(i+1) for i in range(count)]
    size=collections.Counter(o for o,n,i in r)
    for o,n,i in r:
        line,title=cap[o]
        valid=bool(re.fullmatch(r'[^\W\d_]+ [^\W\d_]+',n))
        ok=False
        if valid:
            g,e=n.split()
            # A full name is required in the LIST. An initial in a caption can corroborate.
            alt=r'(?:'+g+'|'+g[0]+r'\.)' if k=='D' else g
            ok=bool(re.search(r'(?<![^\W\d_])'+alt+r'\s+'+e+r'(?![^\W\d_])',title.lower()))
        start,body=flora.get(n,('',''))
        status=('no exact entry' if not start else 'cluster' if start in positive else
                'solitary' if start in contrary else 'mixed' if start in mixed else
                'scope unclear' if start in unclear else 'insufficient')
        if status in ('cluster','solitary'):
            assert re.search(r'\bheads\b' if status=='cluster' else r'\bsingl[ey]\b',body,re.I)
        borrowed=k=='D' and o in 'IV LXXX XCIX CI XXII XLII LXXXI'.split()
        old=prior.get(n.capitalize(),{})
        rows.append(dict(book=k,plate=o,list_start=i,caption=line,name=n,binomial=valid,
             consistent=ok,adapted=borrowed,listed=size[o],occurrences=times[n],flora=start,
             text=status,evidence=positive.get(start,contrary.get(start,'')),
             terminal_and_axillary=start==5052,prior_Reed=old.get('page',''),
             prior_text=old.get('description',''),single=bool(size[o]==1 and valid and ok and not borrowed)))
    sub=[v for v in rows if v['book']==k]
    print(k,len(sub),collections.Counter(size.values()),len({x['name'] for x in sub if x['binomial']}),
          [(x['plate'],x['name']) for x in sub if not x['consistent']])
    for pool in [sub,[x for x in sub if x['single']]]:
        print(len(pool),collections.Counter(x['text'] for x in pool))
        print([(x['plate'],x['name'],x['prior_Reed']) for x in pool if x['text'] in ('solitary','cluster')])
print('names',len(times)-1,'repeated',sum(t>1 for t in times.values()))
print('unique matched',collections.Counter({n:r['text'] for r in rows if r['flora'] for n in [r['name']]}.values()))
assert {r['flora'] for r in rows if r['text'] in ('cluster','solitary')}==set(positive)|set(contrary)
assert [(r['plate'],r['caption'],r['flora']) for r in rows if r['plate'] in ('XXXII','LXXVII')
        or r['book']=='T' and r['plate']=='IX']==[('XXXII',3842,4723),('LXXVII',6760,4783),('IX',2023,938)]
with (root/'reports/herb_contrast/plates.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
