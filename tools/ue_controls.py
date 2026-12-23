"""Known-answer engineering cases and readable reflow."""
from ue_law import *
from ue_frame import W
def artificial(M,w,j,law):
    out=[];counts=Counter();regular=defaultdict(set)
    for r in M:
        a=[]
        active=set(r['ids']+([len(r['n'])-1] if r['ids'] else []))
        prob=.10 if rng('style',j,r['h']).random()<.5 else .60
        for k,(l,c) in enumerate(zip(r['n'],r['last'])):
            if k not in active:
                a.append('!'*l);continue
            if l==1:a.append(c);continue
            terminal=k==len(r['n'])-1
            rate={'plant':.65 if terminal else .10,'flat':.20,'cluster':prob}[law]
            private=rng('private',j,r['p'],r['i'],'final' if terminal else k).random()<rate
            # Globally unique within a view, only placed at starts.
            start=chr(65536+len(out)*128+k) if private else chr(1024+l*128+ord(c))
            assert k<128 and 0<ord(c)<128 and l<100
            t=start+'~'*(l-2)+c
            if not private:regular[t].add(r['h'])
            a.append(t);counts[('private' if private else 'ordinary')+('/final' if terminal else '/body')]+=1
        assert list(map(len,a))==r['n']
        out.append(r|dict(a=a))
    T=queries(out)
    terms={t for v in T.values() for t in v}
    A=index(out,terms,True)
    for t,h in A.items():
        if len(t)>1:assert h==regular[t] if t in regular else len(h)==1
    counts['ordinary_single_sheet_types']=sum(len(v)==1 for v in regular.values())
    counts['ordinary_types']=len(regular)
    return out,counts
def trial(M,j):
    out={}
    for law in ['plant','flat','cluster']:
        for w in W:
            R,C=artificial(M[w],w,j,law)
            z=evaluation(R,(law,j),39,True,j==0)
            out[law,w]=z|dict(counts=C)
    return {k:{w:out[k,w] for w in W} for k,w in out}
def calibration(draws):
    assert len(draws)==20
    out={}
    for law in draws[0]:
        n=[sum(all(x[law][w]['passed'] for w in fields) for x in draws) for fields in [('IT',),('ZL',),W]]
        out[law]=dict(calls=n,passed=n[-1]>=16 if law=='plant' else max(n)<=1,
            mean=[float(mean(F(x[law][w]['base']) for x in draws)) for w in W],
            fails={w:{k:sum(not x[law][w]['checks'][k] for x in draws) for k in draws[0][law][w]['checks']} for w in W})
    return out
def make(h,i,a):
    n=list(map(len,a));last=[v[-1] for v in a];d=[True]*(len(a)-1)
    return dict(p=h,i=i,h=h,a=a,d=d,n=n,last=last,ids=choices(n,last,d) if len(a)>2 else [])
WORDS='red rye sea tea pie oil oat mix pot hot cut add dry fry pan pot stir pour boil salt milk heat meat rice bake cake soak wash meal peel chop cane seed herbs cream flour yeast broth sugar serve grind crush slice fresh water lemon sweet black brown onion knead bread butter orange pepper simmer minced'.split()
def wrap(tokens,width,hard):
    if hard:
        t=' '.join(tokens)
        return [t[j:j+width].split() for j in range(0,len(t),width)]
    out=[];row=[];n=0
    for word in tokens:
        if n+len(word)>width:out.append(row);row=[];n=0
        row.append(word);n+=len(word)+1
    return out+[row]
def readable():
    panels={k:[] for k in ('whole','fixed','exchange')}
    for h in range(1,17):
        sheet='q'+str(h)+'-1'
        words=rng('readable',h).choices(WORDS,k=400)
        for name,hard in [('whole',False),('fixed',True)]:
            for j,a in enumerate(wrap(words,39,hard)):
                r=make(sheet,j,a)
                panels[name].append(r)
                if not hard:
                    if r['ids']:
                        _,r=disrupt([r],0,queries([r])[0],'exchangeable',0)
                    panels['exchange'].append(r)
    answer={}
    for k,R in panels.items():
        T=queries(R)
        z=evaluation(R,('readable',k),199)
        answer[k]=dict(rows=len(R),summary=stats(R,grade(R,T)),ref=z)
    return answer
