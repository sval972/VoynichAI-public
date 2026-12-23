"""In-memory check of an already sanitized H/L/I design. No input reader."""
import sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from profile_design import Span,KEYS,DOMAIN,C,code,cert,FACTORS

def inspect_design(rows,key,split='both'):
    if not __debug__ or key not in KEYS or split not in ('both','train','validation'):
        raise ValueError('invalid check or execution mode')
    fields={'unit','sheet','gathering','split','profile'}
    units,owners={},{}
    for row in rows:
        if type(row)!=dict or set(row)!=fields or not all(type(v)==str and re.fullmatch('[a-zA-Z0-9_-]+',v) for v in row.values()):
            raise ValueError('expected five sanitized fields')
        p,h,g,s,u=(row[f] for f in ('profile','sheet','gathering','split','unit'))
        if p not in DOMAIN or s not in ('train','validation') or owners.setdefault(h,g)!=g:
            raise ValueError('unknown level or conflicting nesting')
        t=(h,g,p,s)
        if units.setdefault(u,t)!=t:raise ValueError('conflicting unit')
    selected=[t for t in units.values() if split=='both' or t[3]==split]
    def one(block):
        ps=sorted(set(r[2] for r in block))
        missing=sorted(set(key[1:])-{p[FACTORS.index(key[0])] for p in ps})
        v=cert(Span([code(p) for p in ps],len(C[key])),C[key])
        return dict(order=ps,absent=missing,**v)
    result={'initial':one(selected)}
    for i,f in enumerate(('sheet','gathering')):
        result[f]={z:one([t for t in selected if t[i]!=z]) for z in sorted({t[i] for t in selected})}
    result['shared_split_sheets']=sorted(h for h in owners if len({s for x,g,p,s in units.values() if x==h})>1)
    return result

def check():
    def r(u,h,g,p,s='train'):return dict(unit=u,sheet=h,gathering=g,profile=p,split=s)
    a,b,c,d=r('a','l','f','1AH'),r('b','l','f','2AH','validation'),r('c','m','g','2BH'),r('d','n','g','1AH')
    def go(rs,s='both'):return inspect_design(rs,'H12',s)
    x=go([a,b,c,d])
    assert x==go([d,a,b,c,b,dict(a,unit='e')]) and x['initial']['ok'] and x['shared_split_sheets']==['l']
    assert not x['sheet']['l']['ok'] and not x['sheet']['l']['absent']
    assert x['gathering']['g']['ok'] and not go([a,b,c,d],'train')['initial']['ok']
    assert go([a,b,c,d],'validation')['initial']['absent']==['1']
    assert go([])['initial']['absent']==['1','2']
    assert go([dict(k,sheet=k['sheet']+'a',gathering=k['gathering']+'b') for k in (a,b,c,d)])['initial']==x['initial']
    assert inspect_design([dict(k,profile=k['profile'].replace('2','3')) for k in (a,b,c,d)],'H13')['initial']==x['initial']|{'order':['1AH','3AH','3BH']}
    for t in [dict(a,answer='x'),dict(a,split='unknown'),dict(c,sheet='l'),dict(a,sheet='v'),
              dict(a,profile=''),dict(a,gathering=None),{},dict(a,profile='4BH')]:
        try:go([a,t])
        except ValueError:continue
        raise AssertionError
    print('sanitized guard checks passed')
if __name__=='__main__':check()
