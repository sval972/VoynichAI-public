from fractions import Fraction as F
def measure(points,width,height,plane):
 assert 1<=len(points)<=4096 and type(width)is int and type(height)is int and 1<=width<=128 and 1<=height<=128 and len(plane)==width*height and set(plane)<={0,1}
 axes=[]
 for j in [0,1]:
  values=[]
  for p in points:
   assert len(p)==2 and len(p[j])==2 and all(type(x)is int for x in p[j]) and p[j][1]>0
   n,d=p[j];v=F(n,d);assert [v.numerator,v.denominator]==[n,d];values.append(v)
  lo,hi=min(values),max(values);span=hi-lo
  axes.append(dict(minimum=[lo.numerator,lo.denominator],maximum=[hi.numerator,hi.denominator],span=[span.numerator,span.denominator],constant=span==0))
 coords=[(i%width,i//width) for i,v in enumerate(plane) if v==0];count=len(coords);box=None
 if coords:box=[min(x for x,y in coords),max(x for x,y in coords),min(y for x,y in coords),max(y for x,y in coords)]
 empty=count==0;full=count==width*height;wide=bool(box is not None and box[0]<box[1]);tall=bool(box is not None and box[2]<box[3]);valid=not empty and not full and wide and tall
 return dict(rows=len(points),axes=axes,zero_count=count,box=box,empty=empty,full=full,wide=wide,tall=tall,image_domain_valid=valid,model_domain_valid=valid and all(not a['constant'] for a in axes))
