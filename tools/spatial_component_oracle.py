"""Independent union-find reference; no producer imports, hints or image I/O."""
def partitions(mask):
    h=len(mask);w=len(mask[0]) if h else 0
    if any(len(row)!=w for row in mask):raise ValueError('ragged')
    parents={r*w+c:r*w+c for r in range(h) for c in range(w) if mask[r][c]}
    def find(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]];i=parents[i]
        return i
    for i in sorted(parents):
        r,c=divmod(i,w)
        for dr,dc in [(-1,-1),(-1,0),(-1,1),(0,-1)]:
            rr,cc=r+dr,c+dc;j=rr*w+cc
            if 0<=rr<h and 0<=cc<w and j in parents:
                a,b=find(i),find(j)
                if a!=b:parents[max(a,b)]=min(a,b)
    groups={}
    for i in parents:groups.setdefault(find(i),[]).append(i)
    return sorted((sorted(v) for v in groups.values()),key=lambda v:v[0])

def oracle_components(mask):
    w=len(mask[0]) if len(mask) else 0;answer=[]
    for group in partitions(mask):
        rows=[i//w for i in group];cols=[i%w for i in group];n=len(group)
        numerator=[2*sum(cols)+n,2*sum(rows)+n]
        answer.append(dict(id=len(answer),area=n,bbox=[min(cols),min(rows),max(cols)+1,max(rows)+1],
                           centroid_twice_numerator=numerator,centroid_denominator=2*n,
                           centroid=[numerator[0]/(2*n),numerator[1]/(2*n)],pixel_indices=group))
    return answer
