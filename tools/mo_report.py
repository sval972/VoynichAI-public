"""Render sealed calibration receipts and descriptive diagnostics."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_scope import *
def wilson(k,n):
    p=k/n;z=1.959964
    return '–'.join('%.3f'%((p+z*z/(2*n)+i*z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)) for i in [-1,1])
def fmt(x):
    if isinstance(x,float):return '%.5f'%x
    if isinstance(x,list):return ' / '.join(map(fmt,x))
    return str(x)
def write(tag):
    a=[];n=40 if tag=='A' else 20
    def row(*x):a.append('| '+' | '.join(map(fmt,x))+' |')
    def head(*x):a.append('');row(*x);row(*['---']*len(x))
    a.append('# Study '+tag+' | Calibration and supporting tables')
    a.append('\nFailures overlap. Wilson intervals condition on these mechanisms. Joint calls require both editions in the same replication.')
    head('View','Mechanism','Calls','95% range','Failed checks in order')
    for w,V in get('gate'+tag)['counts'].items():
        for x,t in zip(['Rank','Effects','Line','Heading'] if tag=='A' else ['Independent','Plant','Length proxy'],V):
            row(w,x,t[0],wilson(t[0],n),t[1:])
    if tag=='A':
        a.append('\nChecks are size, omissions, disruption. Comparisons are descriptive. Character and word indices replace class rank. Short omits segment length. Total adds two-row total to short and fulltotal adds it to primary. Rates for individual letters use the same pairs.')
        head('Edition','Frame','Pairs / first sites / second sites / sheets / gatherings / openings','First','Second','Difference')
        for w,t in get('outA').items():
            for k,v in t['diag'].items():
                if v:row(w,k,*v)
                else:row(w,k,0,'—','—','—')
        head('Edition','Proxy','Marked openings / sheets / gatherings','Pairs / sites 1 / sites 2 / sheets / gatherings / contributing openings')
        for w,V in get('capacity').items():
            for k,v in V['proxy'].items():row(w,k,v['marked'],v['pairs'])
    with (D/('tables'+tag+'.md')).open('x',encoding='utf8',newline='\n') as out:out.write('\n'.join(a)+'\n')
if __name__=='__main__':safe();write(sys.argv[1])
