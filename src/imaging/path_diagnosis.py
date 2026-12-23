"""Exact greedy path counts and marginal operation ranges over all optimal edits."""
from collections import Counter

def path_counts(path,blank=0):
 path=list(path);nonblank=sum(k!=blank for k in path);repeated=sum(b!=blank and b==a for a,b in zip(path,path[1:]));out=[];last=None
 for k in path:
  if k!=blank and k!=last:out.append(k)
  last=k
 assert len(out)==nonblank-repeated
 return dict(frames=len(path),blank_frames=len(path)-nonblank,nonblank_frames=nonblank,adjacent_repeated_nonblank=repeated,decoded_length=len(out),class_counts={str(k):v for k,v in sorted(Counter(path).items())}),out

def optimal_operation_ranges(reference,prediction):
 n=len(reference);m=len(prediction);cost=[[0]*(m+1) for _ in range(n+1)];lo=[[None]*(m+1) for _ in range(n+1)];hi=[[None]*(m+1) for _ in range(n+1)];lo[0][0]=hi[0][0]=(0,0,0)
 for i in range(n+1):
  for j in range(m+1):
   if not i and not j:continue
   candidates=[]
   if i:candidates.append((i-1,j,(1,0,0)))
   if j:candidates.append((i,j-1,(0,1,0)))
   if i and j:candidates.append((i-1,j-1,(0,0,int(reference[i-1]!=prediction[j-1]))))
   best=min(cost[u][v]+sum(d) for u,v,d in candidates);cost[i][j]=best;optimal=[(u,v,d) for u,v,d in candidates if cost[u][v]+sum(d)==best];lo[i][j]=tuple(min(lo[u][v][k]+d[k] for u,v,d in optimal) for k in range(3));hi[i][j]=tuple(max(hi[u][v][k]+d[k] for u,v,d in optimal) for k in range(3))
 return dict(edit_distance=cost[n][m],deletions=[lo[n][m][0],hi[n][m][0]],insertions=[lo[n][m][1],hi[n][m][1]],substitutions=[lo[n][m][2],hi[n][m][2]],extrema_are_marginal=True,length_lower_bound=abs(n-m))
