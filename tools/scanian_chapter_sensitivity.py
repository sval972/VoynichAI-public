"""Every eligible center, including missing flanks. One external duplicate event."""
from collections import Counter,defaultdict
import json,re
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from pathlib import Path
from tools.scanian_copy_control import records

def distances(a,b):
    d=[[i+j for j in range(len(b)+1)] for i in range(len(a)+1)]
    for i,v in enumerate(a,1):
        for j,w in enumerate(b,1):
            d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+int(v and w and v!=w or 0))
    return d

def donor_index(a,b,i):
    a=a.copy();a[i]=0
    f=distances(a,b);r=distances(a[::-1],b[::-1]);n=len(a);m=len(b);best=f[-1][-1]
    links=[j for j in range(m) if f[i][j]+r[n-i-1][m-j-1]==best]
    gap=any(f[i][j]+1+r[n-i-1][m-j]==best for j in range(m+1))
    return links[0] if len(links)==1 and not gap else None

def main():
    rows=records();ids={s:i+1 for i,s in enumerate(sorted({x[1] for x in rows if x[1]}))}
    words=np.array([ids.get(w,0) for _,w,_ in rows]);n=len(words)
    a,b=([i for i,(ch,_,f) in enumerate(rows) if ch==chapter and f and next(iter(f))[0] in pages]
         for chapter,pages in [('66',{'19r','19v'}),('67',{'19v','20r'})])
    ex={loc for i in a+b if re.search('æm[uv]æ[lt]',''.join(rows[i][2].values())) for loc in rows[i][2]}
    centers=[i for i in b[1:-1] if words[i] and len(rows[i][2])==1 and not ex.intersection(rows[i][2])]
    mapping={i:donor_index(words[b].tolist(),words[a].tolist(),i-b[0]) for i in centers}
    def choice(scores,allow,k):
        use=np.flatnonzero(allow)
        if not len(use):return None,'abstain_empty',0
        high=scores[use].max();best=use[scores[use]==high]
        if len(best)>1:return None,'abstain_tie',len(best)
        if high*5<4*(k-1):return None,'abstain_threshold',1
        return best[0],'release',1
    lines=defaultdict(list)
    for j,(_,word,fragments) in enumerate(rows):
        for loc,part in fragments.items():
            lines[loc].append((j,part if word else None))
    whole=Counter()
    for i in centers:
        q=lines[next(iter(rows[i][2]))]
        pos=next(k for k,item in enumerate(q) if item[0]==i)
        if any(not w for _,w in q):
            whole['unavailable']+=1
            continue
        bank=[]
        for line in lines.values():
            if len(line)!=len(q) or any(not w for _,w in line):continue
            inds=[j for j,_ in line]
            if any(b[0]<=j<=b[-1] for j in inds):continue
            positive=all(a[0]<=j<=a[-1] for j in inds)
            if not positive and any(a[0]<=j<=a[-1] for j in inds):continue
            score=sum(t[1]==s[1] for k,(t,s) in enumerate(zip(q,line)) if k!=pos)
            bank.append((score,positive,line[pos]))
        for name,offer in [('present',bank),('absent',[r for r in bank if not r[1]])]:
            scores=np.array([r[0] for r in offer])
            hit,status,_=choice(scores,np.ones(len(offer),bool),len(q))
            if hit is None:whole[name+'_'+status]+=1;continue
            if name=='absent':whole['absent_release']+=1;continue
            j,w=offer[hit][2]
            if mapping[i] is None:whole['ambiguous_grade']+=1
            elif j!=a[0]+mapping[i]:whole['wrong_address']+=1
            elif w!=rows[i][1]:whole['right_address_wrong_word']+=1
            else:whole['right_address_and_word']+=1
    out={};first=None;changed=None
    for k in range(3,22,2):
        bank=sliding_window_view(words,k);starts=np.arange(len(bank));mid=k//2
        pos=(starts>=a[0])&(starts+k-1<=a[-1])
        neg=(starts+k-1<a[0])|(starts>b[-1])|((starts>a[-1])&(starts+k-1<b[0]))
        clear=(bank!=0).all(axis=1)
        counts=Counter()
        for i in centers:
            lo=i-mid
            if lo<b[0] or lo+k-1>b[-1] or not clear[lo]:counts['unavailable']+=1;continue
            query=bank[lo].copy();query[mid]=-1
            scores=(bank==query).sum(axis=1)
            hit,status,_=choice(scores,clear&(pos|neg),k)
            absent,ast,_=choice(scores,clear&neg,k)
            counts['absent_'+ast]+=1
            if hit is None:counts['present_'+status]+=1;continue
            if mapping[i] is None:counts['ambiguous_grade']+=1;continue
            j=hit+mid
            if j!=a[0]+mapping[i]:counts['wrong_address']+=1
            elif words[j]!=words[i]:
                counts['right_address_wrong_word']+=1
                if changed is None:changed=(k,list(rows[i][2]),rows[i][1],list(rows[j][2]),rows[j][1])
            else:
                counts['right_address_and_word']+=1
                if absent is None:
                    counts['right_and_refusal']+=1
                    if first is None:first=(k,list(rows[i][2]),rows[i][1],list(rows[j][2]))
        out[k]=dict(counts=counts,positive_windows=int((clear&pos).sum()),wrong_windows=int((clear&neg).sum()),
                    reliable=2*counts['right_and_refusal']>=len(centers) and not any(counts[t] for t in ('absent_release','wrong_address','right_address_wrong_word')))
    p=Path('results/preparation/scanian_census.json')
    p.write_text(json.dumps(dict(centers=len(centers),first_worked=first,first_located_change=changed,whole_line=whole,windows=out),indent=2)+'\n')
    print(len(centers),first,[(k,v['counts'].get('right_and_refusal',0),v['reliable']) for k,v in out.items()])


if __name__=='__main__':main()
