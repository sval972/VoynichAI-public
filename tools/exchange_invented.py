"""No external inputs. Independent literal scans, gap controls and short timing proxy."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from exchange_once import *
from predecessor_exchange import order
from itertools import product


def scan(blocks,s,p):
    out=[[],[],[],[],[],[]]
    for u in s:
        for w in p:
            z=[0]*6
            for n,block in enumerate(blocks):
                allowed=[i for i,(x,y) in enumerate(block) if {x,y}.isdisjoint(p)]
                right=[block[i][1] for i in allowed]
                perm=sorted(allowed,key=lambda j:(seed('shuffle',n,j),j))
                for j,i in enumerate(allowed):
                    x,y=block[i]
                    eq=end(y)==end(w)
                    z[0]+=x==u and eq
                    z[1]+=end(x)==end(u) and eq
                    z[2]+=x[-1]==u[-1] and eq
                    z[3]+=x[-1]==u[-1] and y[-1]==w[-1]
                    z[5]+=block[perm[j]][0]==u and end(right[j])==end(w)
            z[4]=int(end(u)==end(w))
            for h,k in zip(out,z):h.append(k)
    def sign(row):
        a,b,c,d=row
        return (a*d+a+d>b*c+b+c)-(a*d+a+d<b*c+b+c)
    return tuple(map(sign,out))+(0,)


def control():
    pair=('caseaa','casebb')
    cues=('by','from')
    seen=0
    for k in range(80):
        rng=Random(k)
        words=pair+cues+('x','y','xaa','xbb')
        b=[[(rng.choice(words),rng.choice(words)) for _ in range(15)] for i in range(3)]
        model=Model(b)
        slots=[cues,('xaa','x'),('xbb','y')]
        scores=model.offer(pair,slots)
        for s,(score,freq) in zip(slots,scores):
            assert score==scan(b,s,pair)
            seen+=1
    assert Model([[]]).offer(pair,[cues])[0][0]==(0,)*7
    gov=[('by','aaa'),('from','bbb')]*5
    assert Model([gov]).offer(pair,[cues])[0][0][0]==1
    assert Model([gov]).offer(pair,[cues[::-1]])[0][0][0]==-1
    leaking=[('by','caseaa'),('from','casebb'),('caseaa','aaa'),('casebb','bbb')]*10
    assert Model([leaking]).offer(pair,[cues])[0][0]==(0,)*7
    echoed=[('faa','xaa'),('gbb','xbb')]*5
    sig=Model([echoed]).offer(pair,[('faa','gbb')])[0][0]
    assert sig[0]==sig[4]==1
    assert Model([gov]).offer(('oneaa','twoaa'),[cues])[0][0]==(0,)*7
    def testmap(h):
        return Model([[(h(x),h(y)) for x,y in gov]]).offer(tuple(map(h,pair)),[tuple(map(h,cues))])[0][0][0]
    assert testmap(lambda w:w.upper())==1 and testmap(lambda w:w[::-1])==0
    assert testmap(lambda w:''.join(x+'00' for x in w))==0
    assert noun((3,'abc','a','NOUN',{'Case=Acc,Gen','Number=Sing'}))==('','','')
    def row(i,w):
        return '\t'.join([str(i),w,'z','NOUN','_','Case=Nom|Number=Sing','_','_','_','_'])
    stream='\n'.join(row(i,w) for i,w in [(1,'x'),(2,'xx'),(3,'!'),(4,'yyy'),('4.1','u'),(5,'v'),(6,'end')])
    blocks,_,_=project((stream+'\n\n'+stream).encode(),lambda:None)
    assert [(a.prev,a.word) for a in blocks[0]]==[('v','end')]*2
    print('independent individual checks',seen)


def sampling():
    rng=Random(97)
    fake=[]
    for i in range(100):
        fake.append(Occ(i//3,i,False,rng.choice(('ab','cc','q','r','s')),
             rng.choice(('ab','abc','abb','abbbb','abbcc','zz','abbbbc','t')),
             rng.choice(('','u','v')),'S',rng.choice(('N','A'))))
    for gram in (True,False):
        by,p=options(fake,gram)
        ref={(x,y) for x in by for y in by if (len(x),x)<(len(y),y)
             and len(commonprefix([x,y]))>=max(2,len(y)-3)}
        assert len(ref)==len(p) and set(p)==ref
        for pair in p:
            n,trial=choose(by,pair,gram,8,100000)
            exact={(x,y) for x in by[pair[0]] for y in by[pair[1]]
                  if x.sid!=y.sid and len(set((x.prev,y.prev,*pair)))==4 and (not gram or annotated(x,y))}
            assert len(exact)==n and set(trial)==exact
    d=evaluate([fake,fake],'toy',lambda:None)
    assert not d['noun']['enough']


def timing():
    rng=Random(10)
    types=['p'+str(i) for i in range(500)]
    blocks=[[(rng.choice(types),rng.choice(types)) for i in range(1100)] for j in range(10)]
    t=time.process_time()
    model=Model(blocks)
    built=time.process_time()-t
    t=time.process_time()
    for i in range(32):
        model.offer((types[i],types[i+1]),[(types[100+k],types[200+k]) for k in range(8)])
    print('build,32 dense offers',built,time.process_time()-t)


if __name__=='__main__':
    control()
    sampling()
    timing()
