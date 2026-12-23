"""G-I. Explicit edge models, sample grids and invented correspondence."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archived_dimensions import need, DIV, RULES, predict, rnd, divisor
from check_archived_dimensions import joined, hist, rational
from archive_scale import offline, cohorts

EDGE = RULES[3:]
METRICS = ('missing_left','missing_right','missing_top','missing_bottom',
           'added_left','added_right','added_top','added_bottom',
           'intersection/request','outside/model')


def box(t):
    x,y,w,h = t[:4]
    return ((x,x+w),(y,y+h))


def reduced(b,d,rule):
    need(rule in EDGE)
    lo,hi = {'out':'FC','in':'CF'}.get(rule,rule[-1]*2)
    r = tuple((d*rnd(i,d,lo),d*rnd(j,d,hi)) for i,j in b)
    return r if all(i<j for i,j in r) else None


def measures(b,r):
    missing, extra = [],[]
    A = B = common = 1
    for (l,h),(i,j) in zip(b,r):
        need(l<h and i<j)
        A *= h-l
        B *= j-i
        common *= max(0,min(h,j)-max(l,i))
        missing.extend((max(0,min(i,h)-l),max(0,h-max(j,l))))
        extra.extend((max(0,min(l,j)-i),max(0,j-max(h,i))))
    need(common==prod(h-l-missing[2*k]-missing[2*k+1] for k,(l,h) in enumerate(b)))
    need(common==prod(j-i-extra[2*k]-extra[2*k+1] for k,(i,j) in enumerate(r)))
    return (*missing,*extra,Q(common,A),Q(B-common,B))


def tiny(b,r):
    original = set(product(*(range(*axis) for axis in b)))
    model = set(product(*(range(*axis) for axis in r)))
    both = original & model
    parts=[]
    for a,c in ((b,r),(r,b)):
        for (l,h),(i,j) in zip(a,c):
            parts.extend((sum(t<i for t in range(l,h)),sum(t>=j for t in range(l,h))))
    return (*parts,Q(len(both),len(original)),Q(len(model-original),len(model)))


def fieldsets(t,up,match):
    b = box(t)
    options = set()
    for scale,rule in product((*DIV,'auto'),EDGE):
        d=divisor(t[2],scale)
        field = reduced(b,d,rule)
        need(field is not None)  # any nonpositive dimension breaks this archive calculation
        values = []
        for mode in 'FCN':
            p = (scale,rule,mode)
            pred,larger = predict(t,*p)
            need((pred,larger)==rational(t,p))
            u,v = [j-i for i,j in field]
            need((larger,pred)==(u<360*d,rnd(360*v,u,mode)))
            values.append(pred)
        if (up or u>=360*d) and (not match or t[4] in values):
            options.add(field)
    return options


def bounds(rows,up,match):
    fields = [fieldsets(t,up,match) for t in rows]
    metrics = [[measures(box(t),r) for r in opts] for t,opts in zip(rows,fields) if opts]
    N = len(rows)
    out = [joined('N',N,'include_enlargement',up,'require_height',match,
                  'count_distinct_fields_per_input',hist(map(len,fields)))]
    if not metrics:
        return out
    out.append(joined('metric','min_lo','max_lo','min_hi','max_hi','max_spread','nonzero_spread'))
    for k,label in enumerate(METRICS):
        limits = [(min(v[k] for v in group),max(v[k] for v in group)) for group in metrics]
        lows,highs = zip(*limits)
        out.append(joined(label,min(lows),max(lows),min(highs),max(highs),
                          max(u-l for l,u in limits),sum(l!=u for l,u in limits)))
    return out


def pitch(m,n):
    need(m>=1 and n>=1)
    cell = Q(m,n)
    if n==1:
        return cell,None,None
    end = Q(m-1,n-1)
    return cell,end,Q(abs(m-n),2*n)


def check_axis(m,n):
    a,b,d = pitch(m,n)
    positions = [Q((2*i+1)*m,2*n) for i in range(n)]
    if n==1:
        need(positions==[Q(m,2)] and b is None and d is None)
        return
    aligned = [Q((n-1-i)+i*(2*m-1),2*(n-1)) for i in range(n)]
    need(max(map(lambda j: abs(positions[j]-aligned[j]),range(n)))==d)
    for values,step in ((positions,a),(aligned,b)):
        need(all(t-s==step for s,t in zip(values,values[1:])))
    need(positions[0]-aligned[0]==aligned[-1]-positions[-1]==Q(m-n,2*n))
    need(b-a==Q(m-n,n*(n-1)))


def grids(rows):
    vals = {}
    checked = set()
    def add(k,v):
        vals[k] = max(vals.get(k,0),abs(v))
    for _,_,w,h,H in rows:
        p,q = (w,360),(h,H)
        for label,v in (('x',p),('y',q)):
            if v not in checked:
                check_axis(*v)
                checked.add(v)
            cell,edge,delta = pitch(*v)
            add(label+'_max_position_source',delta)
            add(label+'_max_position_output',delta/cell)
            add(label+'_pitch_change_source',edge-cell)
            add(label+'_pitch_change_output',(edge-cell)/cell)
        x,u,_ = pitch(*p)
        y,v,_ = pitch(*q)
        for name,z in (('cells',x-y),('centers',u-v),('change',(u-v)-(x-y))):
            add('xy_'+name+'_source',z)
            add('xy_'+name+'_output',z/min(x,y))
        add('xy_normalized_change',u/x-v/y)
        need(x-y==Q(w*H-360*h,360*H))
    return [joined(k,v,'%.9f'%float(v)) for k,v in vals.items()]


def synthetic():
    cases = 0
    for x,y,w,h,d,mode in product(range(3),range(3),range(1,6),range(1,6),(1,2,4),EDGE):
        b=box((x,y,w,h))
        r=reduced(b,d,mode)
        if r is None:
            need(min(w,h)<2*d)
            continue
        need(measures(b,r)==tiny(b,r))
        need(reduced(b[::-1],d,mode)==r[::-1])
        need(measures(b[::-1],r[::-1])[-2:]==measures(b,r)[-2:])
        def shift(a):
            return tuple((i+3*d,j+3*d) for i,j in a)
        need(reduced(shift(b),d,mode)==shift(r))
        need(measures(shift(b),shift(r))==measures(b,r))
        cases+=1
    need(cases>2000)
    b=((1,9),(1,9))
    lo,hi = reduced(b,2,'edgeF'),reduced(b,2,'edgeC')
    need(lo==((0,8),(0,8)) and hi==((2,10),(2,10)))
    need(measures(b,lo)[-2:]==measures(b,hi)[-2:]==(Q(49,64),Q(15,64)))
    need(reduced(((1,2),(1,2)),4,'in') is None)
    need(measures(b,((2,5),(12,14)))[-2:]==(0,1))
    for m,n in product(range(1,14), repeat=2):
        check_axis(m,n)
    landmarks()


def landmarks():
    # Example units are coordinates on the invented [0,100] canvas.
    cell = lambda t: 2*t
    shifted = lambda t: 3+2*t
    centers = lambda t: Q(1,2)+(t-Q(1,2))*Q(199,99)
    padded = lambda t: Q(5,2)*(t-10)
    need(cell(50)==centers(50)==padded(50)==100 and shifted(50)==103)
    need(len({f(1) for f in (cell,centers,shifted)})==3)
    need(padded(10)==0 and padded(90)==200)
    for i,j in ((0,100),(25,75),(49,51),(50,50)):
        if i==j:
            need(cell(i)==centers(i) and cell(0)!=centers(0))
            continue
        slope=Q(cell(j)-cell(i),j-i)
        need(slope==2 and cell(i)-slope*i==0)
        for x in range(101):
            t=Q(x-i,j-i)
            observed=max(abs((1-t)*left+t*right) for left,right in product((-1,1),repeat=2))
            need(observed==abs(1-t)+abs(t)==1+Q(2*max(i-x,0,x-j),j-i))
    curve = lambda t: cell(t)+Q(t*(100-t),500)
    need(curve(0)==cell(0) and curve(100)==cell(100) and curve(50)==105)
    need(all(curve(i)<curve(i+1) for i in range(100)))


def calculate(data):
    rows,b=cohorts(data)
    out=[]
    for group in (rows,[rows[min(s)] for s in b['geometry']]):
        for up,match in product((False,True),repeat=2):
            out.extend(bounds(group,up,match))
    out.extend(grids(rows))
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    try:
        offline(synthetic,calculate,'field.txt')
    except Exception:
        sys.exit('field audit refused')
