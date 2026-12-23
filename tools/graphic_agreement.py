"""Position inventory. Only the verified O single-pair intersection goes into calculate."""
from fractions import Fraction as F
from collections import Counter,defaultdict
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
import graphic_mask as m

def roles(a,b):
    x='/'.join(m.e.U.role(r['paragraph_start'],r['paragraph_end']) for r in (a,b))
    assert x=='/'.join(['middle','end','start','single'][
        2*int(r['raw_text'].startswith('<%>'))+int(r['raw_text'].endswith('<$>'))] for r in (a,b))
    return x

def support(rows):
    cells=Counter()
    sheets=defaultdict(set)
    for k,(z,a,b) in rows.items():
        assert (a['source_id'],b['source_id'])==('IT','ZL')
        for r in (a,b):
            assert (r['page'],r['locus_number'])==k and r['split']==z['split']
        roles(a,b)
        cells[z['split'],z['quality']]+=1
        sheets[z['sheet']].add(z['split'])
    assert cells=={('train','definite/definite'):50,('train','definite/spacing'):38,
                   ('validation','definite/definite'):38,('validation','definite/spacing'):17}
    assert len(rows)==143 and len(sheets)==24 and sum(len(v)==2 for v in sheets.values())==6
    assert len({z['gathering'] for z,a,b in rows.values()})==11

def literal(r):
    tag,=re.finditer(r'<([-~])>',r['raw_text'])
    before=re.sub(r'<[^<>]*>','',r['raw_text'][:tag.start()])
    return len(re.findall('[a-vxyz]',before)),tag[1]

def via_segments(r):
    # Locate the explicitly marked boundary, independent of how many plain letters precede it.
    body=r['raw_text']
    rank=0
    which=[]
    while body:
        if body[0]=='<':
            name,body=body[1:].split('>',1)
            if name in ('-','~'):
                which.append((rank,name))
                rank+=1
        else:
            rank+=int(body[0] in '.,')
            body=body[1:]
    (i,t),=which
    assert rank==len(r['boundaries']) and r['boundaries'][i]=='certain'
    return sum(map(len,r['segments'][:i+1])),t

def pair(a,b):
    x,t=literal(a)
    y,u=literal(b)
    assert (x,t)==via_segments(a) and (y,u)==via_segments(b)
    da=sum(map(len,a['segments']))-x
    db=sum(map(len,b['segments']))-y
    assert da-db==y-x and min(x,y,da,db)>0
    return y-x,t+u

def events(rows):
    out=[]
    for z,a,b in rows.values():
        assert z['first']=='admit' and z['count']=='1/1'
        d,t=pair(a,b)
        assert t=='--'  # O excludes vertical misalignment in either edition
        out.append(dict(sheet=z['sheet'],gathering=z['gathering'],split=z['split'],quality=z['quality'],
                        role=roles(a,b),delta=d,types=t))
    return out

def features(r):
    d=r['delta']
    t=r['types']
    eq=t[0]==t[1]
    return {'exact':d==0,'same_type':eq,'both':eq and not d,'neither':not eq and d!=0,
        'earlier':d<0,'later':d>0,'abs0':not d,'abs1':abs(d)==1,'abs2':abs(d)==2,
        'abs3_5':3<=abs(d)<=5,'abs6plus':abs(d)>=6,**{x:t==x for x in ('--','-~','~-','~~')}}

def report(rows):
    if not rows:return dict(n=0,sheets=0,passed=False)
    sums=defaultdict(Counter)
    for r in rows:
        c=sums[r['sheet']]
        c['n']+=1
        c.update(features(r))
    n=len(rows)
    counts={k:sum(c[k] for c in sums.values()) for k in features(rows[0])}
    mean={k:sum(F(c[k],c['n']) for c in sums.values())/len(sums) for k in counts}
    return dict(n=n,sheets=len(sums),counts=counts,raw={k:str(F(v,n)) for k,v in counts.items()},
        equal_sheet={k:str(v) for k,v in mean.items()},passed=10*counts['exact']>=9*n and 10*mean['exact']>=9)

def check(rows,z):
    # Direct record weights. Derive every bin separately from the signed integer histogram.
    n=len(rows)
    if not n:
        assert z==dict(n=0,sheets=0,passed=False)
        return False
    h=Counter(r['sheet'] for r in rows)
    assert z['sheets']==len(h) and z['n']==n
    passes=[]
    for law in ('counts','raw','equal_sheet'):
        d=Counter()
        tags=Counter()
        both=0
        for r in rows:
            u=1 if law=='counts' else F(1,n) if law=='raw' else F(1,len(h)*h[r['sheet']])
            d[r['delta']]+=u
            tags[r['types']]+=u
            if r['delta']==0 and r['types'] in ('--','~~'):both+=u
        total=n if law=='counts' else 1
        assert d.total()==tags.total()==total
        same=tags['--']+tags['~~']
        answer={'exact':d[0],'same_type':same,'both':both,'neither':total-same-d[0]+both,
            'earlier':sum(d[j] for j in d if j<0),'later':sum(d[j] for j in d if j>0),
            'abs0':d[0],'abs1':d[-1]+d[1],'abs2':d[-2]+d[2],
            'abs3_5':sum(d[j]+d[-j] for j in range(3,6)),
            'abs6plus':total-sum(d[j] for j in range(-5,6)),
            **{k:tags[k] for k in ('--','-~','~-','~~')}}
        assert answer=={k:F(v) for k,v in z[law].items()}
        passes.append(d[0]>=F(9*total,10))
    assert all(passes)==z['passed']
    return all(passes)

def calculate(rows):
    allrows=report(rows)
    ok=[check(rows,allrows)]
    out={'full':allrows}
    for k in ['split','quality','role','sheet','gathering']:
        names=sorted({r[k] for r in rows})
        left=[]
        omitted=[]
        for name in names:
            seq=[r for r in rows if r[k]==name]
            z=report(seq)
            check(seq,z)
            if k in ('sheet','gathering'):
                rev=list(filter(lambda r:r[k]!=name,rows))
                other=report(rev)
                ok.append(check(rev,other))
                assert z['n']+other['n']==len(rows)
                for key,c in allrows['counts'].items():
                    assert z['counts'][key]+other.get('counts',{}).get(key,0)==c
                omitted.append(other)
            else:left.append(dict(z,category=name))
        if omitted:
            # No link to a named unit. Release the unordered deletion distribution only.
            assert sum(len(rows)-t['n'] for t in omitted)==len(rows)
            out['omit_'+k]=sorted(omitted,key=lambda t:(t['n'],str(t.get('counts'))))
        else:
            assert sum(t['n'] for t in left)==len(rows)
            assert all(sum(t['counts'][key] for t in left)==c for key,c in allrows['counts'].items())
            out[k]=left
    return dict(out,decision=all(ok))
