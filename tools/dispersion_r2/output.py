"""Only permitted local wire formats. No score import in the parent."""
import json
import re
from fractions import Fraction as F
from framing import require

SIDES = ('ZL','IT')
NAMES = ('reject_common','reject_wide')
LAWS = ('common','wide','moderate')
BOUND = ('common','wide','no_shared')


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def probability(p,direction=0):
    p = F(p)
    require(0<=p<=1)
    n = p*10**9
    q = round(n) if not direction else int(n) if direction<0 else -(-n.numerator//n.denominator)
    return str(q//10**9)+'.'+str(q%10**9).zfill(9)+('!' if p in (0,1) else '')


def interval(lo,hi):
    require(lo<=hi)
    return [probability(lo,-1),probability(hi,1)]


def shape(code,name):
    require(code in {'gap':(0,1,2),'overlap':(1,2,3),'partition':(1,2)}[name])


def verdicts(codes):
    support = {x&y for x in codes['ZL'] for y in codes['IT']}
    def status(i):
        opts = {bool(k&i) for k in support}
        return 'open' if len(opts)>1 else 'always' if True in opts else 'never'
    return {name:status(i) for i,name in enumerate(NAMES,1)}


def validate(raw,stage,limits):
    x = json.loads(raw)
    require(len(raw)<=16384 and canonical(x)==raw and set(limits)==set(SIDES))
    if stage=='flags':
        require(set(x)=={'ZL','IT','shared'})
        for side,r in x.items():
            require(set(r)==set(NAMES) and all(type(b) is bool for b in r.values()))
            if side in SIDES:
                shape(sum(i*r[k] for i,k in enumerate(NAMES,1)),limits[side][1])
        require(x['shared']=={k:all(x[a][k] for a in SIDES) for k in NAMES})
        return raw
    require(stage=='prior' and set(x)=={'ZL','IT','logical','bounds'})
    def number(s):
        require(type(s) is str and re.fullmatch(r'(?:0\.[0-9]{9}|1\.000000000)!?',s))
        value = F(s.rstrip('!'))
        require(not s.endswith('!') or value in (0,1))
        return value
    def alarm(a):
        require(type(a) is list and len(a)==2 and all(type(b) is bool for b in a))
    masks = {}
    for side in SIDES:
        r = x[side]
        require(set(r)=={'scores','sign_alarm','categories','laws'})
        scores = r['scores']
        require(type(scores) is list and scores and scores==sorted(set(scores)))
        require(all(type(j) is int and 0<=j<=16*limits[side][0] for j in scores))
        alarm(r['sign_alarm'])
        cats = r['categories']
        require(type(cats) is dict and 1<=len(cats)<=len(scores))
        for m,a in cats.items():
            require(m in list("0123"))
            shape(int(m),limits[side][1])
            alarm(a)
        masks[side] = set(map(int,cats))
        require(set(r['laws'])==set(LAWS))
        for line in r['laws'].values():
            require(type(line) is list and len(line)==5)
            p,*v = map(number,line)
            require(line[0]!='0.000000000!' and abs(sum(v)-1)<=F(2,10**9))
            require({i for i,s in enumerate(line[1:]) if s!='0.000000000!'}==masks[side])
    require(x['logical']==verdicts(masks))
    require(set(x['bounds'])==set(LAWS))
    for law in x['bounds'].values():
        require(set(law)=={'own','joint'})
        for options in law.values():
            require(set(options)==set(BOUND))
            for row in options.values():
                require(type(row) is list and len(row)==2 and number(row[0])<=number(row[1]))
    return raw
