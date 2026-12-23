"""W. Paired invented lines only. No reader for outside files."""
from itertools import product
from hashlib import sha256
from pathlib import Path
from random import Random
import json,sys
D=Path(__file__).resolve().parents[1]/'reports/entry_review'
CELLS=tuple(product(('fixed','hard','opposed','linked','inherit'),('literal','erase'),
                    ('blind','shown'),('all','dispute','audit')))
FIELDS='A B rawD shownD final peopleL peopleS'.split()
LOSS='a b displayed_b disputes reviews final hidden'.split()

def world(v,mode):
    truth=[int(t<.5) for t in v[:2]]
    e=[.1,.1]
    if mode=='hard':e=[.01 if v[2]<.5 else .19]*2
    p=[.04 if x else .16 for x in truth] if mode=='opposed' else e
    q=[.16 if x else .04 for x in truth] if mode=='opposed' else e
    a=[int(v[3+i]<p[i]) for i in (0,1)]
    b=[int(v[5+i]<q[i]) for i in (0,1)]
    if mode=='linked' and v[7]<.7:a[1]=a[0]
    if mode=='inherit':
        for i in (0,1):
            if v[8+i]<.5:b[i]=a[i]
    return truth,a,b

def resolve(a,b,r,anchor,inspect,policy):
    reviewed=policy=='all' or a!=b or (policy=='audit' and inspect)
    c=(a if anchor else r) if reviewed else a
    return int(reviewed),c,int(not reviewed and a==b==1)

def observe(v,cell):
    mode,policy,access,review=cell
    truth,a,b=world(v,mode)
    visible=b[:] if policy=='literal' else [b[0],truth[1]]
    R=[];total=hidden=0
    for i in (0,1):
        count,c,e=resolve(a[i],visible[i],int(v[10+i]<.05),
                          access=='shown' and v[12+i]<.5,v[14+i]<.25,review)
        R.append(c);total+=count;hidden+=e
    old=[a[0]^b[0],a[1]^b[1]]
    now=[a[0]^visible[0],a[1]^visible[1]]
    codes=[2*x+y for x,y in [a,b,old,now,R,[a[0],b[0]],[a[1],b[1]]]]
    return codes,[sum(a),sum(b),sum(visible),sum(now),total,sum(R),hidden]

def simulate(lines,cell):
    hist=[[0]*4 for _ in FIELDS]
    sheets=[]
    for sheet in lines:
        counts=[0]*len(LOSS)
        for v in sheet:
            idx,loss=observe(v,cell)
            for i,j in enumerate(idx):hist[i][j]+=1
            for i,u in enumerate(loss):counts[i]+=u
        sheets.append(counts)
    return dict(tables=dict(zip(FIELDS,hist)),loss=sheets)

def independent(v,cell):
    # Work with submitted bits, not error bits.
    mode,policy,access,review=cell
    events=[]
    for i in range(2):
        t=int(v[i]<.5)
        rate={'hard':(.01,.19)[int(v[2]>=.5)],'opposed':(.16,.04)[t]}.get(mode,.1)
        other= (.04,.16)[t] if mode=='opposed' else rate
        A=1-t if v[3+i]<rate else t
        B=1-t if v[5+i]<other else t
        if i and mode=='linked' and v[7]<.7:A=t^events[0][0]
        if mode=='inherit' and v[8+i]<.5:B=A
        shown=0 if policy=='erase' and i==1 else B
        active=review=='all' or A!=shown or review=='audit' and v[14+i]<.25
        C=A
        if active and (access=='blind' or v[12+i]>=.5):C=1-t if v[10+i]<.05 else t
        events.append([t^A,t^B,t^shown,A^shown,int(active),t^C,int(not active and t!=A),A^B])
    cols=list(zip(*events))
    tags=[cols[j] for j in [0,1,7,3,5]]+[tuple(events[j][:2]) for j in range(2)]
    return [int(str(m)+str(n),2) for m,n in tags],[sum(col) for col in cols[:7]]

def tests():
    for a,b,r,anchor,inspect in product(range(2),repeat=5):
        for policy in ['all','audit','dispute']:
            count,c,h=resolve(a,b,r,anchor,inspect,policy)
            if a!=b or policy=='all' or policy=='audit' and inspect:
                assert (count,c,h)==(1,a if anchor else r,0)
            else:assert (count,c,h)==(0,a,a)
    for a,b,r in product(range(2),repeat=3):
        v=[.9]*16
        v[3:7]=[.9-.9*x for x in (a,a,b,b)]
        v[10:12]=[.9-.9*r]*2
        assert observe(v,('fixed','literal','blind','all'))[1][5]==2*r
    rand=Random(2483)
    lines=[[.0]*16,[.99]*16,[.1,.8]*8]+[[rand.random() for _ in range(16)] for i in range(48)]
    for cell in CELLS:
        for v in lines:assert observe(v,cell)==independent(v,cell)
    for p in (0,.1,1):
        d=2*p*(1-p)
        assert abs((1-d)-(p*p+(1-p)**2))<1e-12
        for a in (0,.25,1):
            seen=d+a*(1-d)
            expected=.05*seen+(1-a)*p*p
            if a==1:assert abs(expected-.05)<1e-12
            if p==1 and a==0:assert expected==1
    print('tiny checks and analytic limits passed')
def runs():
    (D/'W_attempt').touch(exist_ok=False)
    path=D/'W.jsonl'
    with path.open('xb') as h:
        for b in range(40):
            seed=sha256(f'entries-W-20261222/{b}'.encode()).digest()
            rng=Random(int.from_bytes(seed,'big'))
            lines=[[[rng.random() for _ in range(16)] for j in range(32)] for i in range(12)]
            row={'.'.join(c):simulate(lines,c) for c in CELLS}
            h.write((json.dumps(dict(book=b,seed=seed.hex(),cells=row),sort_keys=True,separators=(',',':'))+'\n').encode())
            h.flush()
    with (D/'W_complete').open('x') as h:h.write(sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise SystemExit
    tests()
    if sys.argv[1:]==['save']:runs()
    else:assert sys.argv[1:]==['test']
