"""Invented transport exercise only. Does not know how to load an image or a measurement."""
import json,hashlib,random,copy,sys
from pathlib import Path
from statistics import median
def digest(t):return hashlib.sha256(json.dumps(t,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fake(n):
    # Nonempty signed-body gaps for a positive pair, identical pairs, an absent pair and a wrong-row sham
    query='DEFGHIJK'
    v=[];answers={}
    for name,letters,gap in [('left','ACDEFGHIJKAB',2),('right','ACDEFGHIJKAB',7),('null','ACDEFGHIJKAB',2),
                             ('absent','ACDEFGHLJKAB',2),('repeat','DEFGHIJKDEFGHIJK',2)]:
        row=[];pos=3;key=[]
        for i,c in enumerate(letters):
            row.append([pos,ord(c)-64])
            key.append([pos,pos+2])
            pos+=2+(gap if i==5 else 3)
        arr=[[0]*96 for i in range(14)]
        for x,y in row:
            for j in range(1,y+1):arr[j][x]=arr[j][x+1]=1
        answers[name]=key[2:10] if name in ('left','right','null') else None
        v.append((name,arr,query))
    r=random.Random(n);r.shuffle(v)
    index={};payload=[]
    for name,a,q in v:
        k='%032x'%r.getrandbits(128)
        index[k]=name;payload.append(dict(key=k,page=a,query=q))
    return index,payload,answers

def finish(packet,records):
    return dict(input_sha=digest(packet),body=records,count=len(records),digest=digest(records),closed=True)
def verify(packet,response,root):
    if set(response)!={'input_sha','body','count','digest','closed'} or response['closed'] is not True:return False
    if response['input_sha']!=digest(packet) or root!=digest(response):return False
    B=response['body']
    if len(B)!=len(packet) or response['count']!=len(B) or digest(B)!=response['digest']:return False
    if sorted(v['key'] for v in packet)!=sorted(z['key'] for z in B):return False
    for x in B:
        if set(x)!={'key','state','boxes'}:return False
        if x['state']=='refuse':
            if x['boxes']!=[]:return False
        elif x['state']=='complete':
            if len(x['boxes'])!=8:return False
            if not all(type(a)==type(b)==int and 0<=a<b<=96 for a,b in x['boxes']):return False
            if any(c<=a for (a,b),(c,d) in zip(x['boxes'],x['boxes'][1:])):return False
        else:return False
    return True
def decode(X,Y):
    # Mock serializer, no locator credit.
    return [dict(key=k,state='refuse' if Y[a] is None else 'complete',boxes=Y[a] or []) for k,a in X.items()]
def demo():
    out=[];allkeys=set()
    for n in (744,1881):
        K,P,Y=fake(n)
        assert not set(K)&allkeys;allkeys.update(K)
        assert all(set(x)=={'key','query','page'} and len(x['page'])==14 and set(map(len,x['page']))=={96} for x in P)
        B=decode(K,Y);R=finish(P,B);d=digest(R)
        assert verify(P,R,d)
        assert not verify(P,finish(P,B[:-1]),digest(finish(P,B[:-1])))
        dup=finish(P,B[:-1]+B[:1]);assert not verify(P,dup,digest(dup))
        c=copy.deepcopy(R);c['body'][0]['key']='foreign';assert not verify(P,c,d)
        c=copy.deepcopy(R);c['closed']=False;assert not verify(P,c,digest(c))
        # Truth labels hidden from response check. Score only after receipt.
        X={K[u['key']]:u['boxes'] for u in R['body']}
        def gap(boxes):return boxes[4][0]-boxes[3][1]
        def delta(a,b):return gap(X[b])-gap(X[a])
        assert delta('left','right')==5==-delta('right','left') and delta('left','null')==0
        assert not X['absent'] and not X['repeat']
        # Inherited incorrect assignment can be well formed and agree between instruments.
        m=copy.deepcopy(B)
        for u in m:
            if K[u['key']]=='right':
                u['boxes'][4][0]-=6
        bad=finish(P,m);assert verify(P,bad,digest(bad))
        t=next(x for x in m if K[x['key']]=='right')
        assert gap(t['boxes'])==1<gap(X['left'])
        out.append(dict(input_hash=digest(P),crosswalk_hash=digest(K),complete_hash=d,wrong_hash=digest(bad),
                        inherited=gap(t['boxes'])-gap(X['left'])))
    assert len({z['crosswalk_hash'] for z in out})==2
    return out
if __name__=='__main__':
    assert __debug__
    a=demo();p=Path(__file__).resolve().parents[1]/'reports/pen/demo.json'
    if sys.argv[1:]==['write']:
        with p.open('x') as f:json.dump(a,f,sort_keys=True)
    else:assert sys.argv[1:]==['verify']
    assert a==json.loads(p.read_bytes())
