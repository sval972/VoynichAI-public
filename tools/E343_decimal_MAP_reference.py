"""80-digit ordinary-probability numerical reference; no production imports.

Shares the qualified forward/backward equations, not the log/edge implementation.
"""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
LABELS={'INTERIOR':('COPY','DELETE','SUBSTITUTE','INSERT','STOP'),'END':('INSERT','STOP'),'INSERT':('a','b'),'SUBSTITUTE':('a','b')}
def d(v):return D(v.numerator)/D(v.denominator) if isinstance(v,F) else v if isinstance(v,D) else D(str(v))
def rowsD(rows):return {r:{k:d(q) for k,q in values.items()} for r,values in rows.items()}
def posterior(rows,x,y):
 rows=rowsD(rows);n=len(x);m=len(y);f=[[D(0)]*(m+1) for i in range(n+1)];f[0][0]=D(1)
 for i in range(n+1):
  for j in range(m+1):
   if i==j==0:continue
   value=D(0)
   if i>0:value+=f[i-1][j]*rows['INTERIOR']['DELETE']
   if j>0:value+=f[i][j-1]*rows['END' if i==n else 'INTERIOR']['INSERT']*rows['INSERT'][y[j-1]]
   if i>0 and j>0:value+=f[i-1][j-1]*(rows['INTERIOR']['SUBSTITUTE']*rows['SUBSTITUTE'][y[j-1]]+(rows['INTERIOR']['COPY'] if x[i-1]==y[j-1] else D(0)))
   f[i][j]=value
 b=[[D(0)]*(m+1) for i in range(n+1)]
 for i in range(n,-1,-1):
  for j in range(m,-1,-1):
   a=rows['END' if i==n else 'INTERIOR'];value=a['STOP'] if j==m else D(0)
   if i<n:value+=a['DELETE']*b[i+1][j]
   if j<m:value+=a['INSERT']*rows['INSERT'][y[j]]*b[i][j+1]
   if i<n and j<m:value+=(a['SUBSTITUTE']*rows['SUBSTITUTE'][y[j]]+(a['COPY'] if x[i]==y[j] else D(0)))*b[i+1][j+1]
   b[i][j]=value
 z=b[0][0];counts={r:{k:D(0) for k in labels} for r,labels in LABELS.items()};positions={i:D(0) for i in range(n+1)}
 for i in range(n+1):
  r='END' if i==n else 'INTERIOR';a=rows[r]
  for j in range(m+1):
   base=f[i][j]/z
   if j==m:q=base*a['STOP'];counts[r]['STOP']+=q;positions[i]+=q
   if i<n:counts[r]['DELETE']+=base*a['DELETE']*b[i+1][j]
   if j<m:
    c=y[j];q=base*a['INSERT']*rows['INSERT'][c]*b[i][j+1];counts[r]['INSERT']+=q;counts['INSERT'][c]+=q
    if i<n:
     q=base*a['SUBSTITUTE']*rows['SUBSTITUTE'][c]*b[i+1][j+1];counts[r]['SUBSTITUTE']+=q;counts['SUBSTITUTE'][c]+=q
     if x[i]==c:counts[r]['COPY']+=base*a['COPY']*b[i+1][j+1]
 return dict(probability=z,log_probability=z.ln(),counts=counts,stop_positions=positions,expected_consumed_input=sum((i*q for i,q in positions.items()),D(0)))
def background(x,y):
 if not y:return D('0.5')
 first=(D('0.4') if y[0]==x[-1] else D('0.1')) if x else D('0.3') if y[0]=='a' else D('0.2')
 return first*D('0.5')*D('0.3')**y[1:].count('a')*D('0.2')**y[1:].count('b')
def step(rows,pairs,weight):
 rows=rowsD(rows);weight=d(weight);counts={r:{k:D(0) for k in labels} for r,labels in LABELS.items()};responsibilities=[]
 for x,y in pairs:
  post=posterior(rows,x,y);p=weight*post['probability']+(1-weight)*background(x,y);rho=weight*post['probability']/p;responsibilities.append(rho)
  for r,values in counts.items():
   for k in values:values[k]+=rho*post['counts'][r][k]
 new={}
 for r,values in counts.items():
  alpha=D('0.5') if r in ('INTERIOR','END') else D('0.1');den=sum(values.values(),D(0))+len(values)*alpha;new[r]={k:(q+alpha)/den for k,q in values.items()}
 return new,counts,responsibilities
def objective(rows,pairs,weight):
 rows=rowsD(rows);weight=d(weight);value=D(0)
 for x,y in pairs:value+=(weight*posterior(rows,x,y)['probability']+(1-weight)*background(x,y)).ln()
 for r,values in rows.items():
  alpha=D('0.5') if r in ('INTERIOR','END') else D('0.1');value+=alpha*sum((v.ln() for v in values.values()),D(0))
 return value
