"""External calibration. Only opaque sign sequences reach the readers."""
from collections import Counter, defaultdict
from hashlib import sha256
from html import unescape
from functools import lru_cache
from pathlib import Path
import json, random, re


ROOT=Path('cache/dec04-source')


def line(text,face,n):
    block=text.split(f'NAME="Inscr.OU_IT_{face}__{n}"',1)[1].split('<!Level',1)[0]
    font='umo16' if face in ('Ia','Ib') else 'weuml16'
    span=re.search(f'<span id={font}[^>]*>(.*?)</span>',block,re.S|re.I)[1]
    tokens=[unescape(re.sub('<[^>]*>','',x)) for x in re.findall(r'<a [^>]+>(.*?)</a>',span,re.S|re.I)]
    assert tokens
    return tokens


def mask(word,scope):
    if not word.isalpha():
        return None
    return tuple(sha256((scope+c).encode()).hexdigest()[:16] for c in word)


def extract():
    raw=(ROOT/'umbrian-titus.html').read_bytes()
    assert sha256(raw).hexdigest()=='a770d64e978c189fa4282bf1b158cb81e05b4cd43f48b622c19129264d9a05a1'
    s=raw.decode()
    def get(face,n):
        return [mask(w,'early/' if face in ('Ia','Ib') else 'late/') for w in line(s,face,n)]
    train=[]
    # Positional citations into Nagy's A-H clauses, language-changing pronoun
    # and unpaired extra material omitted. No equal-spelling assumption.
    for li,ki,lj,kj in [(10,0,48,0),(10,3,48,2),(10,4,48,3),(10,5,48,4),
                         (10,6,48,5),(10,7,48,6),(11,4,49,7),(11,5,49,8),
                         (12,0,49,12),(12,2,49,13),(12,3,49,14),
                         (12,4,50,3),(12,5,50,4),(13,0,51,4),(13,1,51,5),
                         (13,2,51,6),(13,3,51,7),(13,5,51,9),(13,6,51,10)]:
        train.append((get('Ib',li)[ki],get('VIb',lj)[kj]))
    early=[get('Ia',2)[2:]+get('Ia',3)[:5],get('Ia',11)+get('Ia',12)[:1],
           get('Ia',20)+get('Ia',21)[:1]]
    late=[get('VIa',22)[:8],get('VIb',1)[:8],get('VIb',18)[7:16]]
    # Positive index is a physically addressed token of the later version.
    # None indicates the split preposition/noun, uncertain verb repetition or
    # a visibly edited/damaged/marked form; keep the entire opportunity.
    key=[[None,2,3,4,6,5,7],[None,2,4,3,None,6,7,None],[None,2,4,3,5,6,7,8]]
    assert list(map(len,early))==list(map(len,key))==[7,8,8]
    return train,early,late,key


def forced_map(training):
    counts=Counter()
    final=defaultdict(Counter)
    for a,b in training:
        if a and b and len(a)==len(b):
            counts.update(zip(a,b))
            final[a[-1]][b[-1]]+=1
    aa=sorted({i for i,j in counts});bb=sorted({j for i,j in counts})
    def optimum(forbidden):
        @lru_cache(None)
        def solve(i,used):
            if i==len(aa):return 0
            best=solve(i+1,used)
            for j,b in enumerate(bb):
                edge=aa[i],b
                if edge!=forbidden and counts[edge] and not used&(1<<j):
                    best=max(best,counts[edge]+solve(i+1,used|(1<<j)))
            return best
        return solve(0,0)
    best=optimum(None)
    fixed={a:b for (a,b) in counts if optimum((a,b))<best}
    exceptions={}
    for a,freq in final.items():
        b,n=freq.most_common(1)[0]
        if n>=2 and sum(k==n for k in freq.values())==1:
            exceptions[a]=b
    return fixed,exceptions


def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        prev,row=row,[i]
        for j,y in enumerate(b,1):
            row.append(min(prev[j]+1,row[-1]+1,prev[j-1]+(x!=y)))
    return row[-1]/max(len(a),len(b))


def pattern(w):
    seen={}
    return tuple(seen.setdefault(x,len(seen)) for x in w)


def reader(query,offered,method,fixed,final):
    if query is None:return None,None
    if method=='shape':
        predicted=pattern(query)
    else:
        predicted=[fixed.get(x) for x in query]
        if method=='final':
            predicted[-1]=final.get(query[-1],predicted[-1])
        if sum(s is not None for s in predicted)<2:return None,tuple(predicted)
    scores=sorted((distance(predicted,pattern(w) if method=='shape' else w),i) for i,w in offered if w)
    call=None
    if scores and scores[0][0]<=.40 and (len(scores)==1 or scores[0][0]<scores[1][0]):
        call=scores[0][1]
    return call,tuple(predicted)


def main():
    train,early,late,key=extract();fixed,final=forced_map(train);rng=random.Random(15470422)
    rows=[]
    for i,p in enumerate(early):
        for j,q in enumerate(p):
            target=key[i][j]
            for arm in ['present','deleted','wrong_gate']+(['real_absent_1','real_absent_2'] if (i,j)==(2,4) else []):
                g=(i+1)%3 if arm=='wrong_gate' else int(arm[-1])-1 if arm.startswith('real_absent') else i
                idx=list(range(len(late[g])))
                if arm=='deleted' and target is not None:idx.remove(target)
                rng.shuffle(idx)
                handles=rng.sample(range(10000,99999),len(idx))
                offer=[(h,late[g][k]) for h,k in zip(handles,idx)]
                for method in ('fixed','final','shape'):
                    call,spelling=reader(q,offer,method,fixed,final)
                    known_grade=q is not None and target is not None and late[i][target] is not None
                    success=call is not None and arm=='present' and known_grade and idx[handles.index(call)]==target
                    outcome=('ungradeable' if not known_grade else 'abstain' if call is None else
                             'correct' if success else 'wrong')
                    rows.append(dict(gate=i,early_position=j,arm=arm,method=method,
                        type_id=None if not q else sha256(repr(q).encode()).hexdigest()[:20],outcome=outcome,
                        issued=call is not None,exact_spelling=(spelling==late[i][target] if known_grade and method!='shape' else None),
                        unseen=q not in {w for w,_ in train}))
    out=dict(discovery_links=len(train),equal_length=sum(bool(a and b and len(a)==len(b)) for a,b in train),
             forced_edges=len(fixed),final_edges=len(final),rows=rows)
    Path('results/preparation/iguvine_gate_calls.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k!='rows'})
    for method in ('fixed','final','shape'):
        for arm in ('present','wrong_gate','deleted','real_absent_1','real_absent_2'):
            r=[x for x in rows if x['arm']==arm and x['method']==method]
            seen=set();one=[]
            for x in r:
                k=x['type_id'] if x['type_id'] else (x['gate'],x['early_position'])
                if k not in seen:one.append(x);seen.add(k)
            print(method,arm,dict(Counter(t['outcome'] for t in r)),dict(Counter(t['outcome'] for t in one)),
                  'exact/unseen',sum(t['exact_spelling'] is True for t in r),sum(t['unseen'] for t in r))


if __name__=='__main__':main()
