"""Local descriptive tables and read-only checks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_engine import *
def f(x):
    if type(x)==float:return '%.6f'%x
    if type(x)==list:return ' / '.join(map(f,x))
    return str(x)
def row(*x):return '| '+' | '.join(map(f,x))+' |'
def head(*x):return '\n'+row(*x)+'\n'+row(*['---']*len(x))
def table(k):
    guard('scope','intake','lock'+k,'pre'+k)
    assert read('audit'+k)['ok']
    g=read('gate'+k);assert g==gate(k,list(g['cal']))
    L=['# Ordered rows | '+k,'','Calls out of 20 per condition. Failures overlap, in order of required size, omissions and disruption. Wilson 95% intervals condition on these generators.',
        head('Arm','Reading','Calls','Range','Failures','Mean score')]
    for a,V in g['cal'].items():
        for w,t in V.items():L.append(row(a,w,*t))
    for w,z in read('out'+k).items():
        if w not in W:continue
        D0=z['display']
        L.extend(['','## '+w,'',head('Group','Within','Without')])
        for tag in ['sheet','gathering']:
            for key0,v in D0[tag].items():L.append(row(key0,v,D0['omit'][key0]))
        if k=='C':
            L.append(head('Subset','Windows','Sheets','Residual','Raw triples','Raw pairs','Different credit triples','Different credit pairs','Win','Tie','Loss'))
            for key0,v in z['groups'].items():L.append(row(key0,*v))
            L.append(head('Residual to raw (0 loss, 1 tie, 2 win)','Triples','Pairs'))
            for i,j in itertools.product(range(3),repeat=2):
                tag=str(i)+' to '+str(j)
                L.append(row(tag,*[s0.get(tag,0) for s0 in z['shifts']]))
        if k=='B':
            L.append('\nLike and unlike are matching fractions at identical and unequal ordinals, respectively. The common-address row here uses each edition’s own indices. The shared-index comparison follows separately.')
            L.append(head('Subset','Windows','Sheets','Mean','ab like','ab unlike','cd like','cd unlike','ac like','ac unlike','bd like','bd unlike','Win','Tie','Loss'))
            for key0,v in z['groups'].items():L.append(row(key0,*v))
        if k=='A':
            L.append(head('Subset','Choices','Sheets','Gain','Near','Ordinal','Edit improvement','Near exact','Ordinal exact','Near one','Ordinal one','Win credit','Upper bound'))
            for key0,v in z['groups'].items():L.append(row(key0,*v))
            L.extend(['','Counts in each column give choices, joins, sheets, gatherings, choices outside gathering 20, row-disjoint joins, earlier sham opportunities and equal lower width. Ordinary requires both pitch proxies. Robust means all separator and indentation values retain a unique winner. Sham requires at least one earlier eligible row.',
                head('Geometry','All','Robust','Sham','Both')])
            for key0,v in read('supportA')['details'][w]['stats'].items():L.append(row(key0,*v))
    if k in 'BC':
        E=read('out'+k)['range']
        L.extend(['','## Common windows','',head('Windows','Sheets','Gatherings','IT','ZL','Coherent low','Coherent high','Independent window extrema')])
        L.append(row(E['n'],E['sheet'],E['gathering'],*map(float,map(F,E['fixed'])),float(F(E['lo'][0])),float(F(E['hi'][0])),list(map(float,map(F,E['independent'])))))
    return '\n'.join(L)+'\n'
if __name__=='__main__':
    safe();k=sys.argv[1];body=table(k);p=D/(k+'.md')
    if sys.argv[2]=='write':
        with p.open('x',encoding='utf8',newline='\n') as fp:fp.write(body)
    assert body==p.read_text(encoding='utf8')
