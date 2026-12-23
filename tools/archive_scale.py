"""E-F. Exact joint rounding, no adjustment of the frozen grid."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archived_dimensions import need, dimensions, ROOT
from check_archived_dimensions import blocks, hist, joined

MODES = ('floor','ceil','half-up','even')
CATEGORIES = ('fixed','other','touch','gap')


def inverse(target, mode, size=Q(1)):
    # (left, right, includes_left, includes_right)
    if mode=='floor':
        return target*size,(target+1)*size,True,False
    if mode=='ceil':
        return (target-1)*size,target*size,False,True
    need(mode in ('half-up','even'))
    return ((target-Q(1,2))*size,(target+Q(1,2))*size,
            mode=='half-up' or target%2==0,mode=='even' and target%2==0)


def intersect(bands):
    lo, hi = max(b[0] for b in bands),min(b[1] for b in bands)
    return lo,hi,all(b[2] for b in bands if b[0]==lo),all(b[3] for b in bands if b[1]==hi)


def inside(b,x):
    l,r,u,v = b
    return (x>l or x==l and u) and (x<r or x==r and v)


def category(b,W):
    if inside(b,W):
        return 'fixed'
    l,r,u,v=b
    if l>r:
        return 'gap'
    if l==r and not(u and v):
        return 'touch'
    return 'other'


def interval(w,h,W,H,m):
    return intersect([inverse(W,m),inverse(H,m,Q(w,h))])


def error(w,h,W,H):
    optimum = Q(abs(w*H-h*W),w+h)
    s = Q(W+H,w+h)
    need(max(abs(s*w-W),abs(s*h-H))==optimum)
    # Independent first contact of bands centred in source-scale units.
    gap = abs(Q(W,w)-Q(H,h))
    e = gap/(Q(1,w)+Q(1,h))
    need(e==optimum and max((W-e)/w,(H-e)/h)==min((W+e)/w,(H+e)/h))
    return optimum


def integer_round(n,d,m):
    q,r = divmod(n,d)
    if m=='ceil':
        return q+(r!=0)
    if m=='floor':
        return q
    return q+(2*r>d or (2*r==d and (m=='half-up' or q%2)))


def lattice(w,h,W,H,m,small):
    # s=k/(4wh): all endpoint indices even. Every nonempty open
    # interval has a grid point, including when its ends are excluded.
    if small:
        candidates = range(max(1,(W-1)*4*h),(W+1)*4*h+1)
    else:
        # Equivalent finite check contiguous to every possible transition.
        candidates = {4*h*W}
        for middle,stride in ((W,h),(H,w)):
            for delta in (-4,-2,0,2,4):
                k=(4*middle+delta)*stride
                candidates.update((k-1,k,k+1))
    return any(k>0 and integer_round(k,4*h,m)==W and integer_round(k,4*w,m)==H
               for k in candidates)


def evaluate(t,m,small=False):
    w,h,W,H=t
    band = interval(*t,m)
    status = category(band,W)
    need((status in CATEGORIES[:2]) == lattice(*t,m,small))
    need((status=='fixed') == (integer_round(W*h,w,m)==H))
    other = interval(h,w,H,W,m)
    need(band == (other[0]*Q(w,h),other[1]*Q(w,h),*other[2:]))
    need(band == interval(3*w,3*h,W,H,m))
    return status,band


def tests():
    seen=set()
    for t in product(range(1,6),repeat=4):
        w,h,W,H=t
        e=error(*t)
        need(e==error(7*w,7*h,W,H)==error(h,w,H,W))
        seen.add(e)
        for m in MODES:
            evaluate(t,m,True)
    need({Q(0),Q(1,2),Q(1)}<=seen)
    need(category(interval(1,1,1,2,'half-up'),1)=='touch')
    need(category(interval(5,3,2,2,'even'),2)=='other')
    need(category(interval(5,3,2,2,'half-up'),2)=='touch')
    need(category(interval(1,1,2,4,'floor'),2)=='gap')


def cohorts(data):
    keys=sorted(data,key=data.get)
    rows=[data[k] for k in keys]
    b=blocks(keys,rows)
    need(len(b['pair'])==39 and len(b['singleton'])==1 and len(b['geometry'])==56)
    return rows,b


def calculate(data):
    rows,b=cohorts(data)
    ts=[(w,h,360,H) for x,y,w,h,H in rows]
    allix=set(range(len(rows)))
    geo={min(g) for g in b['geometry']}
    single,=b['singleton'][0]
    old={'all':allix,'outside':{i for i,(w,h,W,H) in enumerate(ts) if abs(w*H-h*W)>=w},
         'flag':{i for i,(w,h,W,H) in enumerate(ts) if abs(w*H-h*W)>w}}
    need(len(old['outside'])==16 and len(old['flag'])==15)
    out=['rule\tpopulation\tfilter\tn\tfixed\tother\ttouch\tgap']
    compatible = {}
    for m in MODES:
        results = [evaluate(t,m) for t in ts]
        compatible[m]={i for i,(s,_) in enumerate(results) if s in CATEGORIES[:2]}
        for label,ix in [('files',allix),('geometries',geo)]:
            for kind,sub in old.items():
                c=Counter(results[i][0] for i in ix&sub)
                out.append(joined(m,label,kind,len(ix&sub),*(c[k] for k in CATEGORIES)))
        pair_bad=[len(g-compatible[m]) for g in b['pair']]
        joint=intersect([v for _,v in results])
        out.append(joined(m,'incompatible_per_pair',hist(pair_bad),'singleton',results[single][0]))
        out.append(joined(m,'common_width',category(joint,360),'max_lower,min_upper',*joint))
        out.append(joined(m,'singleton_band_count',sum(t[0]==t[1] and t[2] and t[3] for s,t in results)))
    some=set.union(*compatible.values())
    masks={i:''.join(m[0] for m in MODES if i in compatible[m]) or '-' for i in allix}
    for label,ix in [('files',allix),('geometries',geo)]:
        out.append(joined(label,'compatible_sets',hist(masks[i] for i in ix)))
        for kind,sub in old.items():
            out.append(joined(label,kind,'none',len(ix&sub-some)))
    out.append(joined('any_rule_per_side','incompatible_per_pair',hist(len(g-some) for g in b['pair']),
                      'singleton',single in some))
    out.append(joined('half-up_even_difference',len(compatible['half-up']^compatible['even'])))
    errors=[error(*t) for t in ts]
    for label,ix in [('files',allix),('geometries',geo),('outside',old['outside']),('flag',old['flag'])]:
        vals=[errors[i] for i in ix]
        out.append(joined(label,'min_median_max',min(vals),median(vals),max(vals)))
        for limit in (Q(1,2),Q(1)):
            out.append(joined(label,'under_equal_over',limit,sum(e<limit for e in vals),
                              vals.count(limit),sum(e>limit for e in vals)))
    for kind in ('pair','singleton','geometry'):
        out.append(joined(kind,'remaining_maxima',hist(max(errors[i] for i in allix-g) for g in b[kind])))
        for m,ok in list(compatible.items())+[('any',some)]:
            out.append(joined(kind,m,'compatible_after_drop',sum(allix-g<=ok for g in b[kind])))
    return '\n'.join(out)+'\n'


def offline(test, calculation, file):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
    mode,=sys.argv[1:]
    need(mode in ('test','save','check'))
    test()
    if mode!='test':
        text=calculation(dimensions())
        p=ROOT/'reports/derivative_dimensions'/file
        if mode=='save':
            with p.open('x',encoding='ascii',newline='\n') as f:
                f.write(text)
        else:
            need(p.read_text('ascii')==text)
    print(file,mode,'OK')


if __name__=='__main__':
    try:
        offline(tests,calculate,'scale.txt')
    except Exception:
        sys.exit('scale audit refused')
