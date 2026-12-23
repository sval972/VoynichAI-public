from collections import Counter
from fractions import Fraction
from math import log,log2,sqrt,fsum

def partition_tokenizer(inventory,word):
    n=len(word);best=None;best_score=None;inventory=set(inventory)
    for mask in range(1<<(n-1)):
        ends=[i for i in range(1,n) if mask&(1<<(i-1))]+[n];start=0;parts=[];valid=True
        for end in ends:
            part=word[start:end];start=end
            if len(part)>1 and part not in inventory:valid=False;break
            parts.append(part)
        if valid:
            score=tuple(map(len,parts))
            if best_score is None or score>best_score:best_score=score;best=parts
    return best

def independent_metrics(sentences,threshold=100):
    sc={};ec={};pairs={}
    for sentence in sentences:
        for i,word in enumerate(sentence):
            sc[word[0]]=sc.get(word[0],0)+1;ec[word[-1]]=ec.get(word[-1],0)+1
            if i:
                key=(sentence[i-1][-1],word[0]);pairs[key]=pairs.get(key,0)+1
    symbols=set(sc)|set(ec);classes={g:('S' if sc.get(g,0)-2*ec.get(g,0)>0 else 'E' if ec.get(g,0)-2*sc.get(g,0)>0 else 'A') for g in symbols};N=sum(pairs.values());es=sum(n for (a,b),n in pairs.items() if classes[a]=='E' and classes[b]=='S');left=Counter();right=Counter()
    for (a,b),n in pairs.items():left[a]+=n;right[b]+=n
    def H(values):return -fsum((n/N)*log2(n/N) for n in values) if N else 0.0
    return dict(es_pct=float(Fraction(100*es,N)) if N else 0.0,bilateral=[sum(sc.get(g,0)+1>threshold*(ec.get(g,0)+1) for g in symbols),sum(ec.get(g,0)+1>threshold*(sc.get(g,0)+1) for g in symbols)],mi=H(left.values())+H(right.values())-H(pairs.values()))

def independent_shape(frequencies):
    values=sorted(frequencies,reverse=True);n=len(values)
    if n<3:return dict(r2=0.0,cv=0.0,shape='insufficient',constant=True)
    mean=fsum(values)/n;cv=sqrt(fsum((v-mean)**2 for v in values)/n)/mean
    x=[log(i+1) for i in range(n)];y=[log(v+1e-10) for v in values];xm=fsum(x)/n;ym=fsum(y)/n;constant=len(set(values))==1
    if constant:r2=0.0
    else:
        slope=fsum((a-xm)*(b-ym) for a,b in zip(x,y))/fsum((a-xm)**2 for a in x);intercept=ym-slope*xm;error=fsum((b-(intercept+slope*a))**2 for a,b in zip(x,y));total=fsum((b-ym)**2 for b in y);r2=1-error/total
    shape='Zipfian' if r2>.85 and cv>.8 else 'Plateau' if cv<.5 else 'Intermediate'
    return dict(r2=r2,cv=cv,shape=shape,constant=constant)

def independent_gates(agg,full,ref):
    F=lambda x:Fraction(str(x));es=F(agg['es_pct_mean']);mi=F(agg['mi_orig_mean']);lo=max(F(ref['es_pct'])-15,50);hi=min(F(ref['es_pct'])+15,98);milo=max(Fraction(1,10),F(ref['mi_orig'])/2);nonplateau={'Zipfian','Intermediate'};shape=(agg['shape'] in nonplateau) if ref['shape'] in nonplateau else agg['shape']==ref['shape']
    main={'E->S':lo<=es<=hi,'MI':mi>=milo,'Bilat':F(agg['bilat_frac'])>=Fraction(1,2),'Shape':shape};verifier={'E->S':lo<=es<=hi,'MI':milo<=mi<=2*F(ref['mi_orig']),'Bilat':bool(full)==bool(ref['bilat_full']),'Shape':shape}
    return main,verifier
