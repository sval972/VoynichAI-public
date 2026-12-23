"""Independent E2445 follow-ons. Generated strings and published aggregate denominators only."""
import sys,math,itertools,json
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from move_editor import parse
from cut_reference import actual
from move_chain import binary
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'reports/cut_inventory'
def ancestry():
    out={}
    for w in ['IT','ZL']:
        clean,kind,_=parse('ab.cd.ef.gh',w)
        assert clean['alphabet']=={'IT':'EvaT','ZL':'Eva-'}[w] and clean['format_version']=='2.0'
        assert kind=='strict'
        for label,t in [('alignment','a b.c d.ef.gh'),('soft','ab,cd.ef.gh'),
            ('extra','ab.cxd.ef.gh'),('missing','ab.c?.ef.gh'),('alternative','ab.c[d:e].ef.gh'),
            ('interruption','ab<->cd.ef.gh'),('inline','ab.c<!comment>d.ef.gh'),
            ('placeholder','ab.c!d.ef.gh'),('wrapped','ab.cd./\n/ef.gh'),
            ('opening','<%>ab.cd.ef.gh'),('misplaced','ab.cd.<%>ef.gh')]:
            r,k,_=parse(t,w)
            eq=r['text_without_comments']==clean['text_without_comments']
            out[w,label]=(eq,k,r['paragraph_start'])
        assert out[w,'alignment']==out[w,'wrapped']==(True,'strict',False)
        assert out[w,'opening']==(True,'strict',True)
        assert out[w,'misplaced']==(True,'marker',True)
        assert out[w,'extra']==(False,'strict',False)
        assert out[w,'soft']==(False,'spacing',False)
        assert out[w,'inline']==(True,'annotation',False)
        assert all(out[w,t][1] not in ('strict','spacing') for t in ['missing','alternative','placeholder','interruption'])
    assert all(out['IT',t]==out['ZL',t] for w,t in out)
    return {k:v for (w,k),v in out.items() if w=='IT'}
def compare(A,B):
    a,x=A;b,y=B
    # Diagnostic intentional defect: line up the same numerical index even if the row differs.
    n=max(len(a),len(b))-1
    P,Q=[''.join('1' if i in cuts else '0' for i in range(1,n+1)) for cuts in [x,y]]
    z,_,_=actual(P,Q)
    return [a==b,*[z[k] for k in ['common','discordant','links','forced','residual','forcedR','forcedL']]]
def traps():
    # One repeated three-letter unit permits a duplication at several explanations.
    s='abcabcabcabcabc';a={3,6,9,12}
    cases={'base':(s,a),'drop':(s[1:],{k-1 for k in a}),'insert':('x'+s,{k+1 for k in a}),
        'duplicate_letters':('abc'+s,{k+3 for k in a}),'duplicate_word':('abc'+s,{3}|{k+3 for k in a}),
        'number_from_zero':(s,{k-1 for k in a}),'both_change_origin':(s,{k-1 for k in a})}
    results={k:compare((s,a) if k!='both_change_origin' else cases['number_from_zero'],v) for k,v in cases.items()}
    assert results['base']==results['both_change_origin']==[True,4,0,0,0,0,0,0]
    assert results['drop']==[False,0,8,4,4,0,0,4]
    assert results['insert']==[False,0,8,4,4,0,4,0]
    assert results['number_from_zero']==[True,*results['drop'][1:]]
    assert results['duplicate_letters']==[False,3,2,0,0,2,0,0]
    assert results['duplicate_word']==[False,4,1,0,0,1,0,0]
    return results
def flips():
    result={}
    for n in range(1,8):
        values={}
        for t in itertools.product('AB.X',repeat=n):
            v,I=binary(''.join(t))
            values[t]=(v[1],v[4],I)
        dl=df=di=0
        for t,(l,g,I) in values.items():
            for i,j in enumerate(t):
                if j not in 'AB':continue
                for k in '.X':
                    a,b,J=values[t[:i]+(k,)+t[i+1:]]
                    dl=max(dl,abs(l-a));df=max(df,abs(g-b));di=max(di,len(I^J))
        assert (dl,df,di)==(int(n>=2),n//2,n//2)
        result[n]=[dl,df,di]
    return result
def coverage():
    # No earlier trial or response files. The E2445 count pairs below are from its public decision.
    u=json.loads((ROOT/'reports/length_stock/common.json').read_bytes())
    d=Counter()
    for y in u['loss'].values():d.update(y)
    assert d==dict(admit=1288,missing_IT=1,quality=1046,stratum=121,unequal=523)
    counts=[d['admit'],d['stratum'],d['quality'],d['missing_IT'],d['unequal']]
    def limits(lo,hi,n,m,a=F(0),b=F(1)):
        return (F(lo+math.ceil(m*a),n+m),F(hi+math.floor(m*b),n+m))
    # Brute binary missing outcomes and fixed observed bounds, including constrained prevalences.
    for n in range(1,4):
        for m in range(1,7):
            p=[sum(y) for y in itertools.product([0,1],repeat=m)]
            for a,b in [(F(0),F(1)),(F(0),F(1,2)),(F(1,2),F(1)),(F(1,4),F(3,4))]:
                for lo in range(n+1):
                    for hi in range(lo,n+1):
                        vals=[F(h+u,n+m) for h in range(lo,hi+1) for u in p if a<=F(u,m)<=b]
                        if vals:assert limits(lo,hi,n,m,a,b)==(min(vals),max(vals))
    out={}
    for k,n in zip(['included','metadata','quality','missing','unequal'],itertools.accumulate(counts)):
        lo,hi=limits(154,613,1288,n-1288)
        out[k]=[n,str(lo),str(hi),round(100*float(lo),3),round(100*float(hi),3)]
    n=sum(counts)
    for k,a,b in [('none',0,0),('all',1,1),('at_most_half',0,F(1,2)),('at_least_half',F(1,2),1)]:
        lo,hi=limits(154,613,1288,n-1288,a,b)
        out[k]=[n,str(lo),str(hi),round(100*float(lo),3),round(100*float(hi),3)]
    out['strict_only']=[str(x) for x in limits(74,74,749,n-749)]
    return out
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    z=dict(parser=ancestry(),traps=traps(),flips=flips(),coverage=coverage())
    p=D/'sensitivity.json'
    data=(json.dumps(z,sort_keys=True)+'\n').encode()
    if sys.argv[1:]==['save']:
        with p.open('xb') as h:h.write(data)
    else:assert sys.argv[1:]==['check']
    assert p.read_bytes()==data
    print(z)
