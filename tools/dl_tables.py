"""Read-only display from completed receipts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_leaves import *
def row(*v):return '| '+' | '.join(f'{x:.6f}' if isinstance(x,float) else str(x) for x in v)+' |'
def head(*v):return '\n'+row(*v)+'\n'+row(*['---']*len(v))
def show(v):return ' / '.join(map(str,v))
def rate(x):return float(F(x)*1000)
def AB(k):
    Z=read('out'+k);G=read('gate'+k)
    L=['# '+k+' | Detailed checks','',head('Condition','View','Hits','Wilson lower','Upper','Failures by gate')]
    for name,U in G['summary'].items():
        for w,x in U.items():L.append(row(name,w,x['k'],*x['range'],show(x['fail'])))
    if k=='A':
        L.append('Gates are gain, credit, omissions and disruption. L/R are one-direction-only gains. The last four columns are unweighted offer counts. OTHER counts each of four possible neighbor lookups.')
        for w,t in Z.items():
            L.extend(['','## '+w,head('Selection','Offers','Centers','Gain','Word credit','Shape loss','Word loss','Shape ties','Word ties','Reversals','L','R','OTHER','Shape credit','S ties','W ties','Flips','OTHER')])
            for g,u in t['stats'].items():L.append(row(g,*u))
            L.append(head('Omit','Gain'))
            for g,u in t['result']['False']['omit'].items():L.append(row(g,u))
    else:
        L.append('Gates are D, T, omissions and signs. All rates below are per thousand. Counts are in a, b, c, d order.')
        V,I=data()
        for w,t in Z.items():
            L.extend(['','## '+w,head('Leaf i','Gathering','Sheet i','Sheet i+1','Counts','T','D','ab','cd','bc','ad','D without link')])
            for i in I:
                L.append(row(i,bunch(V,i),V[i]['h'],V[i+1]['h'],show(t['countsfull'][p] for p in link(i)),*map(rate,t['termsfull'][str(i)]),rate(t['sensitivity']['drop'][str(i)])))
            L.append(head('Group','Links','T','D','ab','cd','bc','ad'))
            for h,u in t['group'].items():L.append(row(h,sum(bunch(V,i)==h for i in I),*map(rate,u)))
            for h,u in t['subsets'].items():L.append(row(h,u[0],*map(rate,u[1:])))
            L.append(head('Omit','D'))
            for g,u in t['omit'].items():L.append(row(g,rate(u)))
        L.extend(['','## Count-only visual preparation',head('Frame','Gathering out','Links','Leaves','Sheets','Same sheet','Sheet packing','Gathering packing','Best tail')])
        for k0,z in read('visual').items():
            for h,m in z.items():L.append(row(k0,h,m['n'],m['leaves'],m['sheets'],m['one'],len(m['packed']),m['q'],m['tail']))
    return '\n'.join(L)+'\n'
if __name__=='__main__':
    safe();guard('scope','intake')
    for k in ['A','B']:
        assert read('audit'+k)['ok']
        t=AB(k);p=D/(k+'.md')
        if sys.argv[1]=='write':
            with p.open('x',encoding='utf8',newline='\n') as f:f.write(t)
        assert t==p.read_text(encoding='utf8')
