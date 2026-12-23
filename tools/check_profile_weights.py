"""Direct synthetic enumeration and separate arithmetic for the saved margins."""
from pathlib import Path
import sys,json
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product,combinations

sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_weights as w
p=w.pp


def brute(rows):
    bank={s:defaultdict(Counter) for s in p.pc.SCOPES}
    for split,k,g in rows:
        for s in ('all',split):
            bank[s][k][g]+=1
    def gather(k):
        return k.split('-')[0]
    for mode in w.MODES:
        weights=w.contribution(bank,mode)
        grouped=Counter((i if mode=='panel' else s if mode=='sheet' else gather(s))
                        for i,(_,s,_) in enumerate(rows))
        for split in ('train','validation'):
            for h in w.HAND:
                direct=F()
                for i,(x,s,g) in enumerate(rows):
                    key=i if mode=='panel' else s if mode=='sheet' else gather(s)
                    if x==split and g[0]==h:
                        direct+=F(1,grouped[key]*len(grouped))
                assert weights[split][h]==(direct if grouped else None)
    for scope in ('all','preserve','train','validation'):
        keep=scope=='preserve'
        side='all' if keep else scope
        sel=[r for r in rows if side=='all' or r[0]==side]
        for rule,(pos,hold) in w.alt.RULES.items():
            out=w.alt.opportunities(bank,side,rule,keep)
            success=[]
            for x,s,g in sel:
                success.append(any(gather(s)==gather(t) and s!=t and (not keep or x==y)
                     and g[pos]!=q[pos] and all(g[z]==q[z] for z in hold) for y,t,q in sel))
            e=[(i,j) for i,j in combinations(range(len(sel)),2) if sel[i][1]==sel[j][1]]
            assert out['total_pairs']==len(e)
            assert out['eligible_panels']==sum(success)
            assert out['both_pairs']==sum(success[i] and success[j] for i,j in e)
            assert out['either_pairs']==sum(success[i] or success[j] for i,j in e)
            assert out['some_sheets']==len({s for (_,s,_),ok in zip(sel,success) if ok})
    return bank


def toys():
    t,v='train','validation'
    cells=[(t,'lime-a','1AH'),(v,'lime-a','1AT'),(v,'lime-b','2AH'),
           (t,'lime-c','2BT'),(t,'orange-d','2BH')]
    for flags in product(range(3),repeat=len(cells)):
        brute([c for c,n in zip(cells,flags) for _ in range(n)])
    b=brute([cells[0]]*6+cells[1:])
    assert sum(c.total() for c in w.omit(b,'sheet','lime-a')['all'].values())==3
    assert not w.omit(b,'gathering','lime')['validation']
    assert w.sweep(b,'gathering')['validation']['panel_1']['undefined']==1
    one=brute([(t,'iris-x','1AH')]*4)
    assert w.headline(one,'all')['between_H_pooled'] is None
    assert w.headline(one,'all')['within_H_pooled']==0
    # One range versus four descriptions attached to the same fictional carrier.
    def inherited(parts):
        return [(t,'iris-x','1AH') for name,n in parts for _ in range(n)]
    assert inherited([('shared',4)])==inherited([(l,1) for l in 'abcd'])
    print('weights and local alternatives on artificial ledgers agree')


def saved():
    bank=p.read()
    for scope,c in bank.items():
        # Check alternatives by pairwise joins of category totals across sheets.
        for preserve in ([False,True] if scope=='all' else [False]):
            for rule,(pos,hold) in w.alt.RULES.items():
                r=w.alt.opportunities(bank,scope,rule,preserve)
                count=Counter()
                for b in ([bank['train'],bank['validation']] if preserve else [c]):
                    for s,u in b.items():
                        neighbors={f for t,a in b.items() if t!=s and p.group(s)==p.group(t) for f in a}
                        for q,n in u.items():
                            if any(f[pos]!=q[pos] and all(f[i]==q[i] for i in hold) for f in neighbors):
                                count[s]+=n
                assert sum(count.values())==r['eligible_panels']
                assert sum(x*(x-1) for x in count.values())==2*r['both_pairs']
                assert sum(r[z+'_sheets'] for z in ('single_sheet','one_level','no_match','some'))==len(c)
        for level in p.pc.LEVELS:
            for loss in [None,*w.buckets(bank,'all',level)]:
                kept=w.omit(bank,level,loss)
                margins={k:sum(a.values()) for k,a in kept[scope].items()}
                for mode in w.MODES:
                    units={k:(p.group(k) if mode=='gathering' else 'whole' if mode=='panel' else k)
                           for k in margins}
                    denom=Counter()
                    for k,n in margins.items():
                        denom[units[k]]+=n
                    for h,weight in w.shares(kept,scope,mode).items():
                        by_unit=Counter()
                        for k,a in kept[scope].items():
                            by_unit[units[k]]+=sum(n for f,n in a.items() if f.startswith(h))
                        assert weight==sum(F(by_unit[u],denom[u]) for u in denom)/len(denom)
    print('published support and weights verified')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('requires checks enabled')
    toys()
    if sys.argv[1:]==['published']:
        saved()
