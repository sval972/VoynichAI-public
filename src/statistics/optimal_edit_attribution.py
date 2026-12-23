"""Exact attribution over every minimum-cost unit-Levenshtein alignment."""
from fractions import Fraction

def alignment_attribution(reference,predicted):
 a=tuple(reference);b=tuple(predicted);n=len(a);m=len(b);D=[[0]*(m+1) for _ in range(n+1)]
 for i in range(n+1):D[i][0]=i
 for j in range(m+1):D[0][j]=j
 for i in range(1,n+1):
  for j in range(1,m+1):D[i][j]=min(D[i-1][j]+1,D[i][j-1]+1,D[i-1][j-1]+int(a[i-1]!=b[j-1]))
 F=[[0]*(m+1) for _ in range(n+1)];F[0][0]=1
 def incoming(i,j):
  if i and D[i-1][j]+1==D[i][j]:yield i-1,j,'delete'
  if j and D[i][j-1]+1==D[i][j]:yield i,j-1,'insert'
  if i and j and D[i-1][j-1]+int(a[i-1]!=b[j-1])==D[i][j]:yield i-1,j-1,'match' if a[i-1]==b[j-1] else 'substitute'
 for i in range(n+1):
  for j in range(m+1):
   if i or j:F[i][j]=sum(F[x][y] for x,y,op in incoming(i,j))
 B=[[0]*(m+1) for _ in range(n+1)];B[n][m]=1
 for i in range(n,-1,-1):
  for j in range(m,-1,-1):
   for x,y,op in incoming(i,j):B[x][y]+=B[i][j]
 total=F[n][m];assert total==B[0][0] and total>0;events=[];ops={k:Fraction(0) for k in ('match','substitute','delete','insert')}
 for i in range(n+1):
  for j in range(m+1):
   if not B[i][j]:continue
   for x,y,op in incoming(i,j):
    numerator=F[x][y]*B[i][j]
    if not numerator:continue
    refindex=i-1 if op!='insert' else None;predindex=j-1 if op!='delete' else None;events.append(dict(operation=op,from_reference=x,from_predicted=y,to_reference=i,to_predicted=j,reference_index=refindex,predicted_index=predindex,reference_label=a[refindex] if refindex is not None else None,predicted_label=b[predindex] if predindex is not None else None,path_numerator=numerator,path_denominator=total));ops[op]+=Fraction(numerator,total)
 assert ops['substitute']+ops['delete']+ops['insert']==D[n][m];assert ops['match']+ops['substitute']+ops['delete']==n and ops['match']+ops['substitute']+ops['insert']==m
 return dict(reference=list(a),predicted=list(b),edit_distance=D[n][m],optimal_alignment_paths=total,events=events,operation_expectations={k:dict(numerator=v.numerator,denominator=v.denominator) for k,v in ops.items()})

