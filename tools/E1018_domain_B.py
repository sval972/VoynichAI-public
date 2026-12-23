from math import gcd
def measure(points,width,height,plane):
 assert 0<len(points)<=4096 and type(width)is int and type(height)is int and width in range(1,129) and height in range(1,129) and len(plane)==width*height
 axes=[]
 for axis in range(2):
  low=high=first=None;constant=True
  for point in points:
   assert len(point)==2 and len(point[axis])==2
   n,d=point[axis];assert type(n)is int and type(d)is int and d>0 and gcd(abs(n),d)==1
   if first is None:low=high=first=[n,d]
   if n*first[1]!=first[0]*d:constant=False
   if n*low[1]<low[0]*d:low=[n,d]
   if high[0]*d<n*high[1]:high=[n,d]
  num=high[0]*low[1]-low[0]*high[1];den=high[1]*low[1];g=gcd(abs(num),den);span=[num//g,den//g];assert constant==(num==0)
  axes.append(dict(minimum=low,maximum=high,span=span,constant=constant))
 occupied_rows=[];occupied_columns=set();count=0
 for y in range(height):
  present=False
  for x in range(width):
   value=plane[y*width+x];assert value in (0,1)
   if value==0:count+=1;present=True;occupied_columns.add(x)
  if present:occupied_rows.append(y)
 box=None if count==0 else [min(occupied_columns),max(occupied_columns),occupied_rows[0],occupied_rows[-1]]
 empty=count==0;full=count==width*height;wide=len(occupied_columns)>1;tall=len(occupied_rows)>1;valid=not empty and not full and wide and tall
 return dict(rows=len(points),axes=axes,zero_count=count,box=box,empty=empty,full=full,wide=wide,tall=tall,image_domain_valid=valid,model_domain_valid=valid and not any(a['constant'] for a in axes))
