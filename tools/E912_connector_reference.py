"""B: maximal-interval predicates and union-find; imports no producer."""
def measure(picture,d,c):
 if type(picture)!=list or not 0<len(picture)<=16:raise ValueError('shape')
 if not all(type(row)==list for row in picture):raise ValueError('rows')
 height=len(picture);width=len(picture[0])
 if width<1 or width>16 or not all(len(row)==width for row in picture):raise ValueError('width')
 if any(type(v)!=int or v<0 or v>1 for row in picture for v in row):raise ValueError('ink')
 if type(d)!=int or d not in [2,3]or type(c)!=int or c not in [4,8]:raise ValueError('condition')
 allrows=[];accepted=[]
 for top in range(height-d):
  intervals=[]
  for start in range(width):
   if picture[top][start]!=1 or(start>0 and picture[top][start-1]==1):continue
   ends=[stop for stop in range(start+1,width+1)if all(picture[top][x]==1 for x in range(start,stop))and(stop==width or picture[top][stop]==0)]
   if len(ends)!=1:raise ValueError('interval')
   if ends[0]-start>=3:intervals.append((start,ends[0]))
  for left,right in intervals:
   indices=[yy*width+xx for yy in range(top+1,top+d+1)for xx in range(left,right)if picture[yy][xx]==1]
   parent={i:i for i in indices}
   def root(i):
    while parent[i]!=i:i=parent[i]
    return i
   for i in indices:
    for j in indices:
     if j>=i:break
     dy=abs(i//width-j//width);dx=abs(i%width-j%width)
     near=(dx+dy==1)if c==4 else(max(dx,dy)==1)
     if near:parent[root(i)]=root(j)
   groups={}
   for i in indices:groups.setdefault(root(i),[]).append(i)
   full=sorted(g for g in groups.values()if min(i//width for i in g)==top+1 and max(i//width for i in g)==top+d)
   record=[top,left,right,full];allrows.append(record)
   if len(full)>1:accepted.append(record)
 return len(accepted),allrows
