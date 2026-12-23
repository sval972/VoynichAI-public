from fractions import Fraction as F
def pair(v):return [v.numerator,v.denominator]
def calculate(epsilon,q):
 assert len(epsilon)==len(q)==2 and all(type(v)is int for v in epsilon+q)
 original_q=q;e=F(*epsilon);q=F(*q);assert e>0 and 0<=q<=1 and pair(e)==epsilon and pair(q)==original_q
 points=[(F(0),F(0)),(q*e,F(1)),(e,F(2))];low=[min(p[a] for p in points) for a in [0,1]];high=[max(p[a] for p in points) for a in [0,1]];spans=[high[a]-low[a] for a in [0,1]];assert all(s>0 for s in spans)
 norm=[[(p[0]-low[0])/spans[0],1-(p[1]-low[1])/spans[1]] for p in points];limit=[(F(0),F(i)) for i in range(3)];distance=max(abs(p[a]-l[a]) for p,l in zip(points,limit) for a in [0,1])
 return dict(epsilon=pair(e),q=pair(q),source=[[pair(v) for v in p] for p in points],normalized=[[pair(v) for v in p] for p in norm],spans=[pair(s) for s in spans],collapsed_input=[[pair(v) for v in p] for p in limit],max_coordinate_distance=pair(distance),analytic_identity=norm==[[F(0),F(1)],[q,F(1,2)],[F(1),F(0)]] and distance<=e)
