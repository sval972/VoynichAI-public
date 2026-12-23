"""Independent suffix recurrence and successful-prefix expansion moments."""
from collections import defaultdict

def spelling_statistics(raw,word,prepared):
    units,bound,weights,den=prepared;n,m=len(word),len(raw)
    matches=[tuple((u,len(unit)) for u,unit in enumerate(units) if raw.startswith(unit,j)) for j in range(m)]
    suffix=[[0.]*(m+1) for _ in range(n+1)];suffix[n][m]=1.
    for i in range(n-1,-1,-1):
        limit=min(bound,n-i)
        for j in range(m-1,-1,-1):
            value=suffix[i+1][j+1] if raw[j]==word[i] else 0.
            for u,size in matches[j]:
                value+=sum(weights[u*bound+k-1]*suffix[i+k][j+size] for k in range(1,limit+1))
            suffix[i][j]=value/den[limit]
    q=suffix[0][0]
    if not q:return 0.,{}
    if q<1e-280:raise FloatingPointError('independent supported probability below floor')
    prefix=[[0.]*(m+1) for _ in range(n+1)];prefix[0][0]=1.;counts=defaultdict(float)
    for i in range(n):
        limit=min(bound,n-i)
        for j in range(m):
            p=prefix[i][j]
            if not p or not suffix[i][j]:continue
            if word[i]==raw[j] and suffix[i+1][j+1]:prefix[i+1][j+1]+=p/den[limit]
            for u,size in matches[j]:
                for k in range(1,limit+1):
                    if not suffix[i+k][j+size]:continue
                    flow=p*weights[u*bound+k-1]/den[limit]
                    prefix[i+k][j+size]+=flow;counts[units[u],word[i:i+k]]+=flow*suffix[i+k][j+size]/q
    assert abs(prefix[n][m]-q)<1e-12
    return q,dict(counts)
