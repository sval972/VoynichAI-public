"""A: direct unary/right-down sums and foreground flood fill."""
from tools.E912_connector import measure
def validate(m):
 if type(m)is not dict or set(m)!=set(['width','height','costs','weights']):raise ValueError('model keys')
 w=m['width'];h=m['height'];costs=m['costs'];weights=m['weights']
 if type(w)is not int or type(h)is not int or not 1<=w<=3 or not 1<=h<=3:raise ValueError('dimensions')
 if type(costs)is not list or len(costs)!=w*h:raise ValueError('costs')
 if any(type(x)is not list or len(x)!=2 or any(type(y)is not int or not 0<=y<=100 for y in x)for x in costs):raise ValueError('unary')
 if type(weights)is not list or not weights or any(type(x)is not int or not 0<=x<=2 for x in weights)or weights!=sorted(set(weights)):raise ValueError('weights')
 return w,h,costs,weights
def solve(m):
 w,h,costs,weights=validate(m);conditions=[]
 for c in weights:
  rows=[]
  for mask in range(1<<(w*h)):
   bits=[(mask>>i)&1 for i in range(w*h)];image=[bits[y*w:(y+1)*w]for y in range(h)]
   unary=sum(costs[i][bits[i]]for i in range(w*h));boundary=0
   for y in range(h):
    for x in range(w):
     i=y*w+x
     if x+1<w:boundary+=bits[i]!=bits[i+1]
     if y+1<h:boundary+=bits[i]!=bits[i+w]
   remaining={i for i,v in enumerate(bits)if v};parts=[]
   while remaining:
    first=min(remaining);remaining.remove(first);stack=[first];part=[]
    while stack:
     i=stack.pop();part.append(i);y,x=divmod(i,w)
     for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
      j=yy*w+xx
      if 0<=yy<h and 0<=xx<w and j in remaining:remaining.remove(j);stack.append(j)
    parts.append(sorted(part))
   parts.sort();score,graph=measure(image,2,4)
   rows.append([mask,unary,boundary,unary+c*boundary,parts,score,graph])
  best=min(r[3]for r in rows);opt=[r for r in rows if r[3]==best]
  conditions.append(dict(weight=c,rows=rows,minimum=dict(weight=c,energy=best,masks=[r[0]for r in opt],scores=[r[5]for r in opt],component_counts=[len(r[4])for r in opt])))
 return dict(width=w,height=h,conditions=conditions)
