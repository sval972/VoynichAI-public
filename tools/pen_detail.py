"""Additional error accounting. Read saved inventions only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pen_books import *
from collections import defaultdict,Counter
from statistics import mean,median

def run():
    V=json.loads((R/'summary.json').read_bytes());Z=defaultdict(Counter)
    for j in range(40):
        assert done('challenge',j)
        p,t,y,z,_=paths('challenge',j);T=read(t);Y=read(y);E=read(z)
        for v in T:
            m=v['match']
            if len(m)!=1:continue
            r,b=m[0];K=v['rows'][r]['parts'][b:b+8];c=v['law']
            span=[]
            for a in K:
                x=[i%704 for i in a['owner']];span.append((min(x),max(x)+1))
            gaps=[l-h for (_,h),(l,_) in zip(span,span[1:])]
            u=E['A'][c]['pages'][v['side']]['truth']
            assert u==E['B'][c]['pages'][v['side']]['truth']
            assert gaps[3]==u['center'] and median(gaps[:3]+gaps[4:])==u['ref']
            Z[c]['known_blank_not_signed']+=int(u['blank']!=u['center'])
            Z[c]['known_ratio_invalid']+=int(u['ratio']==None)
            Z[c]['bad_owner']+=int(any(not a['legible'] for a in K))
        for h,r in E.items():
            for c,w in r.items():
                Z[h+c]['paired_shared']+=int(next(t['shared'] for t in T if t['law']==c))
                for i,u in enumerate(w['pages']):
                    if u['n']!=1:continue
                    key='usable' if u['result']=='ok' and u['guess']['ratio']!=None else 'lost'
                    Z[h][key]+=1
                    if key=='usable':
                        Z[h]['exact_center']+=int(u['guess']['center']==u['truth']['center'])
                        Z[h]['exact_ratio']+=int(u['guess']['ratio']==u['truth']['ratio'])
                    Z[h][u['result']]+=1
                a=w['pair']
                if a['code'] in ('correct','tie','false_direction','reversed'):
                    for m in ['center','ratio','blank','stroke']:
                        Z[h+c]['order_'+m]+=int(a['truth'][m]==a['guess'][m])
    for h in 'AB':
        assert Z[h]['usable']+Z[h]['lost']==1040
        assert Z[h]['ok']==sum(x['pages'].get('ok',0) for x in V['instruments'][h].values())
    return Z
def table():
    v=json.loads((R/'summary.json').read_bytes());lines=['# Held books · v1','',
      'Numerators for localization on unique targets or **false calls** on absent, wrong and duplicate. Two sides out of 40 each, with standard error of 40 book means. The ordinal diagnostic counts correct localizations out of 80 if the target is unique. Strong order successes out of 40 with 95% Wilson ranges. — denotes no such screen.','',
      '|Method|Condition|Side zero / one|Book SE|Ordinal only|Order|All gates for condition|','|---|---|---:|---:|---:|---|---|']
    for h,m in v['instruments'].items():
        for c,x in m.items():
            a,b=x['side'];o=x['wilson']
            r='—' if not o else '%d (%.3f–%.3f)'%(x['pairs'].get('correct',0),*o)
            k='—' if 'NA' in x['known'] else x['known'].get('ok',0)
            g='met' if x['location_pass'] and x['order_pass']!=False else 'miss'
            lines.append(f"|{h}|{c}|{a} / {b}|{x['se']:.3f}|{k}|{r}|{g}|")
    return ('\n'.join(lines)+'\n').encode()
if __name__=='__main__':
    freeze();Z=run()
    for k in ['A','B','touch','clean','dirt','stretch','scale']:print(k,Z[k])
    for path,b in [(R/'detail.json',enc(Z)),(R/'table.md',table())]:
        if sys.argv[1:]==['build']:put(path,b)
        else:assert sys.argv[1:]==['check']
        assert b==path.read_bytes()
