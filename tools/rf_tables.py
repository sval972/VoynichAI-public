"""Rebuild local tables from fixed results."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_common import *
def fmt(x):
    if isinstance(x,float):return '%.6f'%x
    if isinstance(x,list):return ' / '.join(map(fmt,x))
    return str(x)
def line(*cols):return '| '+' | '.join(map(fmt,cols))+' |'
def head(*cols):return '\n'+line(*cols)+'\n'+line(*['---']*len(cols))
def calibration(tag,labels):
    t=get('gate'+tag)
    L=['# Study '+tag+' | Supporting evidence','',head('Edition','Condition','Calls','Wilson 95%','Failures in gate order, overlapping')]
    for w,V in t['values'].items():
        for k,r in zip(labels,V):L.append(line(w,k,r['k'],r['interval'],r['fail']))
    return L
def renderA():
    L=calibration('A',['Independent','Copy','Plant'])
    L.append('\nChecks are effect size, sheet, gathering and frame omissions, then sign benchmark. The first two nulls do not encode a line effect.')
    for w,z in get('outA').items():
        L.extend(['','## '+w,head('Frame','Combinations / pairs / openings / sheets','First / second','Contribution','Without')])
        assert abs(sum(u[1] for u in z['frames'].values())-z['gain'])<1e-10
        for a,(v,b) in z['frames'].items():L.append(line('`'+a+'`',v[:4],v[4],b,z['omit']['frame '+a]))
        L.append(head('Subset','Combinations / pairs / openings / sheets','First / second','Gap'))
        for k,t in z['diag'].items():
            if k.startswith('('):continue
            if isinstance(t,list):L.append(line(k,t[:4],t[4],t[5]))
            else:L.append(line(k,'—','—',t))
        L.append(head('Lines, zero-based','Combinations / pairs or triples / openings / sheets','Means','Adjacent differences','Deletion ranges','Undefined'))
        for k,t in z['diag'].items():
            if k.startswith('('):L.append(line(k,t[0][:4],t[0][4],t[0][5],t[1],t[2]))
        L.append(head('Require rank / different gathering','Cells','Pairs','Sites','Equal cells first / second','All pairs first / second'))
        for k,t in z['across'].items():L.append(line(k,t['cells'],t['pairs'],t['sites'],t['equal'],t['pool']))
        L.append(head('Hand, section, variety, frame, rank outside gathering 20','Pairs','Different gathering pairs'))
        x=z['across']
        for k,v in x['(True, False)']['outside'].items():L.append(line('`'+k+'`',v,x['(True, True)']['outside'].get(k,0)))
        L.append('\nNominal geometry. Columns for each envelope give pairs, site-disjoint pairs, openings, pages, sheets, gatherings. Labels refer to the opening row. Ordinary denotes a proxy only.')
        L.append(head('Width ratio and proxy','Qualified','Previous','Following sham','Shared openings','Shared pairs'))
        for k,v in get('room')[w]['result'].items():L.append(line(k,*v))
    return '\n'.join(L)+'\n'
if __name__=='__main__':
    safe()
    with (D/'A.md').open('x',encoding='utf8',newline='\n') as t:t.write(renderA())
