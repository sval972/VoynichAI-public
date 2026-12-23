"""Audit totals, bounds, support, disjoint partitions, omission reconstructions and equal-sheet weighting."""
from fractions import Fraction as F
from pathlib import Path
import hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
def sheet_average(z,sheets):
    assert sheets
    r=z['equal'];assert r['sheets']==len(sheets)
    req=sum(t['stats']['discordant'][0]>0 for t in sheets)
    maybe=sum(t['stats']['discordant'][1]>0 for t in sheets)
    assert r['defined']==[req,maybe]
    for j in [0,1]:
        assert F(r['exclusive'][j])==sum(F(x['stats']['discordant'][j],x['offsets']) for x in sheets)/len(sheets)
        if not maybe:
            assert r['covered'][j] is None;continue
        q=F(r['covered'][j])
        deltas=[(F(x['covered'][j])-q)*(-1 if j==0 else 1) for x in sheets if x['stats']['discordant'][0]]
        optional=[(F(x['covered'][j])-q)*(-1 if j==0 else 1) for x in sheets if not x['stats']['discordant'][0] and x['stats']['discordant'][1]]
        assert sum(deltas)+sum(max(0,v) for v in optional)==0
        assert req or max(optional)==0
def entry(z):
    n=z['offsets'];s=z['stats']
    assert all(u<=v for u,v in s.values())
    assert all(u>=0 for key,(u,v) in s.items() if key not in ('margin','net_min','net_max'))
    assert s['universal'][0]==s['universal'][1]<=s['forced'][0] and s['possible'][1]<=s['ever'][0]==s['ever'][1]
    assert s['universal'][0]==s['universalR'][0]+s['universalL'][0]
    a,b=s['discordant'];u,v=s['margin']
    assert z['decision']==('none' if b==0 else 'undefined_possible' if a==0 else 'at_least_half_unmatched' if v<=0 else 'majority' if u>0 else 'mixed')
    for j,d in enumerate([a,b]):
        assert F(d,n)==F(z['exclusive_rate'][j])
        if b==0:
            assert z['covered'][j] is None and z['attaining'][j] is None;continue
        D,L,M=z['attaining'][j]
        assert D==sum(x*k for x,y,k in M) and L==sum(y*k for x,y,k in M)
        assert all(x>=2*y>=0 and k>0 for x,y,k in M) and sum(k for x,y,k in M)==z['rows']
        assert a<=D<=b and s['links'][0]<=L<=s['links'][1] and u<=4*L-D<=v
        assert F(2*L,D)==F(z['covered'][j])
        if a:assert (4*L>D)==(s['margin'][j]>0)
    if b:assert F(z['covered'][0])<=F(z['covered'][1])
    if a==b and all(v[0]==v[1] for v in s.values()):
        t={k:x[0] for k,x in s.items()}
        assert t['common']+t['neither']+t['IT']+t['ZL']==n and t['IT']+t['ZL']==a
        assert t['leftoverIT']+t['links']==t['IT'] and t['leftoverZL']+t['links']==t['ZL']
        assert t['links']==t['forced']+t['ambiguous'] and t['links']*2+t['residual']==a
        assert t['forcedR']+t['forcedL']==t['forced'] and t['possibleR']+t['possibleL']==t['possible']
        assert t['right_min']+t['left_max']==t['links']==t['left_min']+t['right_max']
def reconstruct(z,groups):
    assert all(z[k]==sum(t[k] for t in groups) for k in ('rows','offsets'))
    for k,p in z['stats'].items():
        assert p==[sum(t['stats'][k][j] for t in groups) for j in (0,1)]
def verify(grade,ref):
    assert set(grade)=={'strict','spacing','all'}
    for k,G in grade.items():
        u=ref['summary'][k];z=G['full']
        assert [z['rows'],z['offsets'],len(G['sheet']),len(G['gathering'])]==u['total']
        entry(z);sheet_average(z,list(G['sheet'].values()))
        for dim in ('split','band','role','sheet','gathering'):
            L=G[dim]
            reconstruct(z,list(L.values()))
            if dim in ('split','band','role'):
                assert {x:[y['rows'],y['offsets']] for x,y in L.items()}=={x:y[:2] for x,y in u[dim].items()}
            else:
                assert [max(v[key] for v in L.values()) for key in ('rows','offsets')]==u[dim]['largest']
                if len(L)>1:assert set(G['omit_'+dim])==set(L)
            for x,item in L.items():
                entry(item)
                if dim in ('sheet','gathering') and len(L)>1:
                    y=G['omit_'+dim][x]
                    entry(y);reconstruct(z,[y,item])
                    sheet_average(y,[p for h,p in G['sheet'].items() if (h if dim=='sheet' else h.partition('-')[0])!=x])
        assert z['stats']['links'][1]<=u['max_moves']
        if k=='strict':assert all(a==b for a,b in z['stats'].values())
    for dim in ('split','band','role','sheet','gathering'):
        for name,x in grade['all'][dim].items():
            reconstruct(x,[grade[k][dim][name] for k in ['strict','spacing'] if name in grade[k][dim]])
    reconstruct(grade['all']['full'],[grade[k]['full'] for k in ['strict','spacing']])
def saved():
    import cut_inventory as c
    c.f.safe();pin=c.read('binding.json')
    assert c.pins()==pin
    seal=c.read('complete')
    assert seal['binding']==hashlib.sha256(c.encode(pin)).hexdigest()
    assert seal['sha256']==hashlib.sha256((c.D/'receipt.json').read_bytes()).hexdigest()
    d=c.read('receipt.json');verify(d,c.f.read('common'));return d
if __name__=='__main__':
    assert __debug__
    for k,G in saved().items():
        r=G['full'];print(k,r['rows'],r['covered'],r['decision'],r['equal'])
