"""A finite-score inventory: ascending parent and absent-bit order."""
CONDITIONS=[[2,4],[2,8],[3,4],[3,8]]
def summarize(table,width,height):
 n=1<<(width*height)
 if type(table)is not bytes or len(table)!=4*n:raise ValueError('table extent')
 if any(v>(height-2)*((width+1)//4)for v in table):raise ValueError('score range')
 rows=[]
 for ci,condition in enumerate(CONDITIONS):
  support={};first={};counts=dict(increase=0,decrease=0,equal=0);witness=None
  for a in range(n):
   value=table[4*a+ci];support[value]=support.get(value,0)+1;first.setdefault(value,a)
   for bit in range(width*height):
    if a&(1<<bit):continue
    b=a|(1<<bit);other=table[4*b+ci]
    counts['increase'if other>value else'decrease'if other<value else'equal']+=1
    if other<value and witness is None:witness=dict(A=a,bit=bit,B=b,A_score=value,B_score=other)
  maximum=max(support);minimum=min(support)
  rows.append(dict(condition=condition,edge_counts=counts,first_decrease=witness,
   completion_support=[dict(score=k,count=support[k],first_mask=first[k])for k in sorted(support)],
   minimum=minimum,maximum=maximum,first_maximum_mask=first[maximum],empty_score=table[ci],full_score=table[4*(n-1)+ci],
   endpoint_shortcut_fails=table[ci]==table[4*(n-1)+ci]==0 and maximum>0))
 return dict(width=width,height=height,masks=n,conditions=rows,
  primary_prediction_pass=all(r['edge_counts']['decrease']>0 and r['endpoint_shortcut_fails']for r in rows))
