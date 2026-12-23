"""Conservative OWNED ledgers from old public resource counts, no VAL bodies."""
import json,random
from fractions import Fraction as F
from tools import E1179_io as io
from tools.E1178_owned import full_data as old_owned

def models():
    result=old_owned()['models']
    for vi,fs in enumerate(result.values()):
        for f in fs:f['mu']=str(F(5)+F(f['fold'],7)+F(vi,3))
    return result

def ledger(view,N,G,io_only=False):
    rng=random.Random(11790000+list(io.VIEWS).index(view));lengths=[2]*N
    if io_only:
        lengths=[G//N+(i<G%N) for i in range(N)]
    else:
        extra=G-2*N
        for i in range(N):
            add=min(extra,4094);lengths[i]+=add;extra-=add
        assert extra==0
    raw=[];word_records=0;long64=False;seen=set()
    for i,n in enumerate(lengths):
        g=io.GROUPS[i%17];page=g+('r' if (i//17)%2==0 else 'v');J=n if io_only else min(63,n)
        if not io_only and n>=64 and J>1:
            rest=n-64;ls=[64]+[rest//(J-1)+(j<rest%(J-1)) for j in range(J-1)]
        else:ls=[n//J+(j<n%J) for j in range(J)]
        assert sum(ls)==n and min(ls)>=1 and 2<=J<=63
        for j,L in enumerate(ls,1):
            w=''.join(rng.choice(io.ALPHABET) for _ in range(L))
            if L==1 and j==1:w='q' # explicit retained empty-base case
            seen.update(w);long64|=L==64;prefixed=w[0]=='q';base=list(w[1:] if prefixed else w)
            row=dict(source_index=i,locus=f'{page}.OWNED{i}',index=j,page=page,group=g,base=base,role='SECOND' if j==1 else 'LAST' if j==J else 'INTERIOR',q=prefixed,y=bool(i%2),excluded=not base,analysis_role='validation');raw.append(json.dumps(row,separators=(',',':')).encode()+b'\n');word_records+=1
    assert sum(lengths)==G and seen==set(io.ALPHABET)
    if not io_only:assert max(lengths)==4096 and long64
    return raw,dict(lines=N,visible_glyphs=G,word_records=word_records,io_only=io_only,max_visible_line=max(lengths),max_original_K=64 if not io_only else max(lengths)+1,all_owned=True)

def data():
    scope=dict(groups=io.GROUPS,pages=io.PAGES);split={g:dict(split='validation',pages=[g+'r',g+'v']) for g in io.GROUPS};packets={};io_packets={};geometry={}
    for v,N,G in [('ZL_EVA',307,10962),('IT_EVA',702,26562)]:
        packets[v],geometry[v]=ledger(v,N,G);io_packets[v],geometry[v+'_IO_ENVELOPE']=ledger(v,N,G,True)
    return dict(models=models(),scope=scope,split=split,packets=packets,io_packets=io_packets,geometry=geometry,owned_only=True)
