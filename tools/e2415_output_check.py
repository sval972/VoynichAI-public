"""Read-only output audit. No launch function, corpus, pixels, fit or publication."""
import sys,math,json,hashlib,copy
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1]
PIN='2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53'

def need(x):
    if not x:raise ValueError('audit failed')
def unique(items):
    d=dict(items)
    need(len(d)==len(items))
    return d
def load(b):
    return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _:need(False))
def num(x):return type(x) in (int,float) and math.isfinite(x)
def close(a,b):need(num(a) and math.isclose(a,b,rel_tol=1.e-11,abs_tol=1.e-15))
def roster():
    b=(ROOT/'reports/blue/denominators.json').read_bytes()
    need(hashlib.sha256(b).hexdigest()==PIN)
    t=load(b)
    rec=[]
    for leaf in sorted(int(k) for k,v in t['decisions'].items() if v=='pair'):
        for face in 'rv':
            x=t['roster'][f'f{leaf}{face}']
            need(x['listed'] and x['leaf']==leaf and min(x['IT'],x['ZL'])>=10)
            rec.append((leaf,face,x['sheet'],x['quire'],x['height']))
    need(len(rec)==56 and len({r[2] for r in rec})==19 and len({r[3] for r in rec})==7)
    return rec

def plane(pred,y,h):
    need(len(pred)==len(y)==len(h)>0)
    zeros=[0,0]
    hits=[0,0]
    by=defaultdict(list)
    for pair,val,sheet in zip(pred,y,h,strict=True):
        need(type(pair)==list and len(pair)==2 and all(map(num,pair)))
        by[sheet].append([(x-val)**2 for x in pair])
        for j,x in enumerate(pair):
            if abs(x)<=1e-12 or val==0:zeros[j]+=1
            elif (x>0)==(val>0):hits[j]+=1
    avg=lambda seq:math.fsum(seq)/len(seq)
    a,b=[avg([avg([x[j] for x in group]) for group in by.values()]) for j in (0,1)]
    return dict(base=a,full=b,reduction=(a-b)/a if a else None,ties=zeros,correct=hits)

def view(z,y,sheets):
    need(set(z)=={'main','quire','omit','hit'} and set(z['omit'])==set(sheets))
    scores=[]
    for omit,a in [(None,z['main']),(None,z['quire']),*sorted(z['omit'].items())]:
        which=[i for i,h in enumerate(sheets) if h!=omit]
        ans=plane(a['pred'],[y[i] for i in which],[sheets[i] for i in which])
        need(set(a)==set(ans)|{'pred'})
        for key in ('correct','ties'):
            need(a[key]==ans[key] and all(type(x)==int for x in a[key]))
        for key in ('base','full','reduction'):
            if ans[key] is None:need(a[key] is None)
            else:close(a[key],ans[key])
        scores.append(ans['reduction'])
    passed=tuple(x is not None and (x>=.10 if i==0 else x>0) for i,x in enumerate(scores))
    flags=(passed[0],all(passed[2:]),passed[1])
    need(z['hit'] is all(flags))
    return flags,scores

def audit(t,rec):
    need(set(t)=={'images','y','result','joint'} and set(t['result'])=={'IT','ZL'})
    need(len(t['images'])==len(rec)==2*len(t['y'])>0)
    need(len({(v[0],v[1]) for v in rec})==len(rec))
    need(len({v[2] for v in rec})==len({(v[2],v[3]) for v in rec}))
    fractions=[]
    for a,row in zip(t['images'],rec,strict=True):
        need(len(a)==2 and all(type(v)==int for v in a))
        n,d=a
        need(0<=n<=d==360*row[-1] and d>0)
        fractions.append(n/d)
    h=[]
    y=[]
    for j,(r,v) in enumerate(zip(rec[::2],rec[1::2],strict=True)):
        need(r[0]==v[0] and (j==0 or rec[2*j-2][0]<r[0]) and (r[1],v[1])==('r','v') and r[2:4]==v[2:4])
        h.append(r[2])
        y.append(math.sqrt(fractions[2*j])-math.sqrt(fractions[2*j+1]))
        close(t['y'][j],y[-1])
    tests={w:view(a,y,h) for w,a in t['result'].items()}
    need(t['joint'] is all(all(v[0]) for v in tests.values()))
    return {w:dict(passed=f,zero=sum(x is None for x in s),primary=s[0],gathering=s[1],
                   worst_deletion=min((x for x in s[2:] if x is not None),default=None)) for w,(f,s) in tests.items()}

def tests():
    rec=[(j,f,str(j//2),str(j//4),4) for j in range(7) for f in 'rv']
    images=[[n,1440] for n in (360,0,0,360,90,90,810,90,0,810,360,90,90,0)]
    y=[.5,-.5,0.,.5,-.75,.25,.25]
    h=[x[2] for x in rec[::2]]
    def example(skip=None,zero=False):
        pairs=[[v if zero else 0.,v] for v,k in zip(y,h) if k!=skip]
        vals=[v for v,k in zip(y,h) if k!=skip]
        return dict(pred=pairs,**plane(pairs,vals,[k for k in h if k!=skip]))
    z=dict(main=example(),quire=example(),omit={k:example(k) for k in set(h)},hit=True)
    # Unequal sheet sizes and known weighted error.
    close(z['main']['base'],(.25+.125+.3125+.0625)/4)
    t=dict(images=images,y=y,result={'IT':z,'ZL':copy.deepcopy(z)},joint=True)
    audit(t,rec)
    broken=copy.deepcopy(t)
    broken['result']['IT'].update(quire=example(zero=True),hit=False)
    broken['joint']=False
    need(audit(broken,rec)['IT']['zero']==1)
    def refuse(fn):
        try:fn()
        except (KeyError,TypeError,ValueError):return
        raise AssertionError
    for edit in (lambda v:v['images'].pop(),lambda v:v['images'].reverse(),
                 lambda v:v['images'][0].__setitem__(0,1441),lambda v:v['images'][0].__setitem__(1,0),
                 lambda v:v['y'].__setitem__(1,.5),lambda v:v['result']['IT']['omit'].pop('1'),
                 lambda v:v['result']['ZL']['main']['pred'].pop(),lambda v:v['result']['IT']['main'].update(full=1),
                 lambda v:v['result']['IT']['quire'].update(ties=[0,0]),lambda v:v.update(joint=False),
                 lambda v:v['result']['ZL'].update(hit=False),lambda v:v['result'].pop('IT')):
        tmp=copy.deepcopy(t)
        edit(tmp)
        refuse(lambda:audit(tmp,rec))
    refuse(lambda:audit(t,rec[:2]+rec[:2]+rec[4:]))
    refuse(lambda:audit(t,rec[:2][::-1]+rec[2:]))
    refuse(lambda:load(b'{"IT":1,"IT":2}'))
    refuse(lambda:load(b'{"a":NaN}'))
    # Same height and identical counts are observationally exchangeable.
    u=copy.deepcopy(t)
    u['images'][4:6]=u['images'][4:6][::-1]
    need(audit(u,rec)==audit(t,rec))
    print('PASS signed counts, clusters, missing/duplicate, nonfinite, corruption, joint and zero checks')

def completed():
    # Invoke manually only after a verified, authorized clean exit.
    p=ROOT/'reports/E2415/once'
    need(all((p/n).is_file() and not (p/n).is_symlink() for n in ('started','child','complete.json')))
    need(not (p/'pending').exists())
    b=(p/'complete.json').read_bytes()
    print(hashlib.sha256(b).hexdigest(),audit(load(b),roster()))

if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
    {'test':tests,'completed':completed}[sys.argv[1]]()
