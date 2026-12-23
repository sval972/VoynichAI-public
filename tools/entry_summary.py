"""W. Audit and report saved inventions, no evaluation path."""
import sys,json,csv,io,itertools,math,statistics
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
D=Path(__file__).resolve().parents[1]/'reports/entry_review'
def loss(a):return a[1]+a[2]+2*a[3]
def cov(z):
    a,b,c,d=z
    return (a*d-b*c)/sum(z)**2
def check():
    raw=(D/'W.jsonl').read_bytes()
    assert sha256(raw).hexdigest()==(D/'W_complete').read_text()
    samples=[json.loads(line) for line in raw.splitlines()]
    assert len(samples)==40
    totals=defaultdict(list)
    for j,b in enumerate(samples):
        assert j==b['book'] and b['seed']==sha256(('entries-W-20261222/'+str(j)).encode()).hexdigest()
        assert len(b['cells'])==60
        for k,x in b['cells'].items():
            mode,pol,view,review=k.split('.')
            v=x['tables']
            A=x['loss']
            assert len(A)==12 and all(len(t)==7 for t in A)
            assert all(sum(t)==384 and min(t)>=0 for t in v.values())
            for a,bx,r,d,c,y,h in A:
                assert 0<=h<=y<=64 and d<=c<=64 and h<=64-c
                if review=='all':assert c==64 and h==0
                if review=='dispute':assert c==d and h*2==a+r-d
                if pol=='literal':assert bx==r
            la,lb,lr,dd,rc,lz,hidden=map(sum,zip(*A))
            assert [la,lb,dd,lz]==[loss(v[t]) for t in ['A','B','shownD','final']]
            assert sum(v[t][1]+v[t][2] for t in ['peopleL','peopleS'])==loss(v['rawD'])
            if pol=='literal':assert v['rawD']==v['shownD']
            for t in ('A','B','peopleL','peopleS','rawD'):
                assert v[t]==b['cells'][mode+'.literal.blind.all']['tables'][t]
            for t in ('shownD',):
                assert v[t]==b['cells'][mode+'.'+pol+'.blind.all']['tables'][t]
            a1,a2,a3,a4=v['shownD']
            row=dict(A=la/768,B=lb/768,visible_B=lr/768,dispute=dd/768,
                    reviewed=rc/768,final=lz/768,hidden=hidden/768,
                    share=hidden/lz if lz else None,improved_hidden=int(lz<la and hidden>0),
                    call=int(abs(a1*a4-a2*a3)*200<=384**2))
            for t,z in v.items():
                row[t+'_cov']=cov(z)
                for suffix,num in zip(('00','01','10','11'),z):row[t+suffix]=num/384
            totals[k].append(row)
    s=io.StringIO()
    keys=list(row)
    w=csv.writer(s,lineterminator='\n')
    w.writerow(['cell','collections']+[k+post for k in keys for post in ('_mean','_se','_n')])
    for k,items in sorted(totals.items()):
        assert len(items)==40
        cols=[]
        for tag in keys:
            a=[r[tag] for r in items if r[tag] is not None]
            cols.extend((statistics.mean(a),statistics.stdev(a)/math.sqrt(len(a)),len(a)))
        w.writerow([k,len(items),*cols])
    return s.getvalue().encode()
if __name__=='__main__':
    if not __debug__:raise SystemExit
    buf=check()
    p=D/'W.csv'
    if sys.argv[1:]==['write']:
        with p.open('xb') as fp:fp.write(buf)
    else:assert sys.argv[1:]==['check']
    assert p.read_bytes()==buf
    for row in csv.DictReader(io.StringIO(buf.decode())):
        k=row['cell']
        if (k.startswith('fixed.literal') or k.endswith('blind.dispute')):
            print(k,' '.join(str(round(float(row[t+'_mean'])*100,3)) for t in
                  ('A','dispute','final','hidden','share','improved_hidden','call','shownD_cov','peopleL_cov','A_cov')),
                  'se',round(float(row['final_se'])*100,3))
    print('verified 2400 cases')
