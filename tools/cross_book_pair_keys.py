"""External book-to-book key control. Search receives arrays only; no dictionary."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, islice
from pathlib import Path
import gzip, json, random, re, sys
import numpy as np

DEST=Path('results/preparation')
VIEWS={'Hebrew':'HE_FINAL','English':'EN_LETTERS','Arabic':'AR_LETTERS','Latin':'LA_LITERAL'}
METHODS=('unigram','pairs','redistributed')

def seed(label):
    return int.from_bytes(sha256(label.encode()).digest()[:8],'big')

def book(language,title):
    path=Path(f'results/E055/v1/{language}_{title}_tokens.jsonl.gz')
    with gzip.open(path,'rt',encoding='utf8') as f:
        gen=(t['outputs'][VIEWS[language]] for row in f for t in json.loads(row)['tokens'] if t['eligible'])
        return list(islice(gen,4000))

def poetry():
    text=Path('literature/raw/FOLGER_SONNETS/sonnets.txt').read_text(encoding='utf8')
    parts=re.split(r'(?m)^([0-9]+)\s*$',text)
    groups=[[],[]]
    for num,body in zip(parts[1::2],parts[2::2]):
        groups[int(int(num)>77)].extend(w.replace("'","").replace('’','').lower() for w in re.findall(
            r"[a-zA-Z]+(?:['’][a-zA-Z]+)*",body))
    return [g[:4000] for g in groups]

def encrypt(words,salt):
    rng=random.Random(seed(salt+'order'))
    return [tuple(rng.sample([seed(salt+ch) for ch in w],len(w))) for w in words]

def alphabet(words):
    freq=Counter(ch for w in words for ch in w)
    return sorted(freq,key=lambda ch:(-freq[ch],ch))

def profile(words,letters,redistribute,salt):
    idx={ch:i for i,ch in enumerate(letters)}
    words=[tuple(idx.get(x,-1) for x in w) for w in words]
    if redistribute:
        groups=defaultdict(list)
        for w in words:groups[len(w)].extend(w)
        rng=random.Random(seed(salt))
        for v in groups.values():rng.shuffle(v)
        it={k:iter(v) for k,v in groups.items()}
        words=[tuple(islice(it[len(w)],len(w))) for w in words]
    n=len(letters);u=np.zeros((6,n));a=np.zeros((6,n,n))
    for w in words:
        k=min(len(w),6)-1
        for i,x in enumerate(w):
            if x<0:continue
            u[k,x]+=1
            for j,y in enumerate(w):
                if i!=j and y>=0:a[k,x,y]+=1
    def normalize(x):
        total=x.sum(axis=tuple(range(1,x.ndim)),keepdims=True)
        y=np.sqrt(x/np.maximum(total,1));return y/max(np.linalg.norm(y),1e-99)
    return normalize(u),normalize(a)

def pad(profile,n):
    u,a=profile;d=n-u.shape[-1]
    return np.pad(u,((0,0),(0,d))),np.pad(a,((0,0),(0,d),(0,d)))

def distance(x,y,p,pairs):
    u,a=x;v,b=y
    unary=np.sum((u-v[:,p])**2)
    return float((unary+np.sum((a-b[:,p][:,:,p])**2))/2 if pairs else unary)

def swap_gains(x,y,p,pairs):
    u,a=x;v,b=y
    v=v[:,p]
    d=u.T@v
    gain=d+d.T-d.diagonal()[:,None]-d.diagonal()[None,:]
    if pairs:
        b=b[:,p][:,:,p]
        cross=(a@b).sum(axis=0)
        gain+=2*(cross+cross.T-cross.diagonal()[:,None]-cross.diagonal()[None,:])
        da=a.diagonal(axis1=1,axis2=2);db=b.diagonal(axis1=1,axis2=2)
        gain+=((da[:,:,None]+da[:,None,:]-2*a)*(db[:,:,None]+db[:,None,:]-2*b)).sum(axis=0)
    return gain

def solve(x,y,pairs):
    n=max(x[0].shape[1],y[0].shape[1]);x=pad(x,n);y=pad(y,n)
    rng=random.Random(197702);keys={}
    for start in range(4):
        p=np.arange(n)
        if start:
            for _ in range(n//3):
                i,j=rng.sample(range(n),2);p[i],p[j]=p[j],p[i]
        for _ in range(90):
            gains=swap_gains(x,y,p,pairs);i,j=np.unravel_index(np.argmax(gains),gains.shape)
            if gains[i,j]<1e-12:break
            p[i],p[j]=p[j],p[i]
        score=distance(x,y,p,pairs);keys[tuple(p)]=score
        for i,j in zip(*np.where(np.triu(np.ones((n,n),bool),1)&(np.abs(swap_gains(x,y,p,pairs))<1e-13))):
            q=p.copy();q[i],q[j]=q[j],q[i];keys[tuple(q)]=distance(x,y,q,pairs)
    best=min(keys.values())
    return best,[k for k,v in keys.items() if abs(v-best)<=1e-12]

def controls():
    rng=random.Random(8)
    for words in [['ab','ac','ad','bb','cd','cdd','aadb'],['ab','bc','ca']]:
        obs=encrypt(words,'synthetic'); a=alphabet(obs);b=alphabet(words)
        x=profile(obs,a,False,'');y=profile(words,b,False,'')
        exact={p for p in permutations(range(len(a))) if distance(x,y,list(p),True)<1e-12}
        loss,keys=solve(x,y,True)
        assert loss<1e-12 and set(keys)<=exact
        true=tuple(next(i for i,ch in enumerate(b) if seed('synthetic'+ch)==o) for o in a)
        assert true in exact
        if len(words)==3: assert len(exact)==6 and len(keys)>1
        else:assert len(exact)==1
        p=rng.sample(range(len(a)),len(a));g=swap_gains(x,y,p,True)
        for i,j in permutations(range(len(a)),2):
            q=p.copy();q[i],q[j]=q[j],q[i]
            assert abs(distance(x,y,p,True)-distance(x,y,q,True)-g[i,j])<1e-12

def grade(fit,held,refs,method,salt):
    obs=encrypt(fit,salt);opaque=alphabet(obs);plain=alphabet(refs)
    x=profile(obs,opaque,method=='redistributed',salt+'x')
    y=profile(refs,plain,method=='redistributed','reference')
    loss,keys=solve(x,y,method!='unigram')
    possible=[{plain[k[i]] if k[i]<len(plain) else None for k in keys} for i in range(len(opaque))]
    mapping={ch:next(iter(v)) if len(v)==1 else None for ch,v in zip(opaque,possible)}
    counts=Counter(ch for w in fit for ch in w);types=defaultdict(Counter)
    for ch,count in counts.items():
        v=mapping[seed(salt+ch)]
        types['common' if count*100>=counts.total() else 'rare']['abstain' if v is None else 'correct' if v==ch else 'wrong']+=1
    fitset=set(fit);answers=defaultdict(Counter)
    for group,words in [('tokens',held),('types',sorted(set(held))),('unseen_types',sorted(set(held)-fitset)),('unseen_tokens',[w for w in held if w not in fitset])]:
        for truth,cipher in zip(words,encrypt(words,salt)):
            out=[mapping.get(c) for c in cipher]
            answers[group]['abstain' if None in out else 'correct' if Counter(out)==Counter(truth) else 'wrong']+=1
    # Only the grader may construct this reference-to-cipher correspondence.
    n=max(len(plain),len(opaque)); z={seed(salt+c):i for i,c in enumerate(plain)}
    oracle=[z.get(c) for c in opaque]+[None]*(n-len(opaque))
    free=iter(i for i in range(n) if i not in oracle)
    oracle=[p if p is not None else next(free) for p in oracle]
    oracle_loss=distance(pad(x,n),pad(y,n),oracle,method!='unigram')
    return dict(loss=loss,tied_keys_found=len(keys),varying_images=sum(len(v)>1 for v in possible),
                oracle_loss=oracle_loss,unmatched_fitting_types=sum(c not in z for c in opaque),
                key=types,bags=answers)

def main(stage):
    controls();langs=list(VIEWS) if stage=='all' else ['Hebrew','English']
    refs={l:book(l,'GEN') for l in langs}
    closed={};selection={}
    for method in METHODS:
        refp={l:profile(refs[l],alphabet(refs[l])[:16],method=='redistributed','reference') for l in langs}
        rows=[]
        for phase in ('calibration','final','genre'):
            for l in langs:
                if phase=='genre' and l!='English':continue
                fitting,held=poetry() if phase=='genre' else (book(l,'LEV' if phase=='calibration' else 'NUM'),book(l,'DEU') if phase=='final' else [])
                salt='graph-20261204/'+phase+'/'+l
                obs=encrypt(fitting,salt)
                x=profile(obs,alphabet(obs)[:16],method=='redistributed',salt+'x')
                scores={j:solve(x,y,method!='unigram')[0] for j,y in refp.items()}
                rows.append(dict(phase=phase,language=l,scores=scores))
                if phase!='calibration':
                    closed[phase+'/'+l+'/'+method]=grade(fitting,held,refs[l],method,salt)
        tau=min(v for r in rows if r['phase']=='calibration' for j,v in r['scores'].items() if j!=r['language'])-1e-12
        for row in rows:
            for present in (True,False):
                pool={j:v for j,v in row['scores'].items() if present or j!=row['language']}
                minimum=min(pool.values());best=[j for j,v in pool.items() if abs(v-minimum)<=1e-12]
                row['present' if present else 'absent']=dict(best=best,accepted=best[0] if len(best)==1 and minimum<=tau else None)
        selection[method]=dict(cutoff=tau,rows=rows)
    out=DEST/f'cross_book_keys_{stage}.json'
    out.write_text(json.dumps(dict(known=closed,selection=selection),indent=2)+'\n')
    print(stage,len(closed),'graded panels')


if __name__=='__main__':main(sys.argv[1])
