"""Release fixed diagnostic summaries from B, no model fitting."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_report import *
def render():
    lines=['# E2432 | Fixed held predictions','','[Calibration](tablesB.md). Checks in order are gain, fixed omissions, refitting without gathering 20, disruptions, movement and collapsed fits. Failures overlap.']
    def row(*a):lines.append('| '+' | '.join(map(fmt,a))+' |')
    def head(*a):lines.append('');row(*a);row(*['---']*len(a))
    for w in W:
        t=get('auditB'+w);z=get('outB'+w)
        lines.extend(['','## '+w,'','Log scores in bits per opening. Brier scores use squared probability error. Each participating sheet has equal weight. Common requires an observed outcome in both readings.'])
        head('Subset','Rows','Sheets','Base','Initial added','Gain','Observed long','Base probability','Added probability','Base Brier','Added Brier')
        for k,v in t['stats'].items():row(k,*v)
        lines.extend(['','Fixed omissions only. The separate whole refit excluding gathering 20 yielded %.6f bits.'%z['outside']])
        head('Omitted','Gain')
        for h,g in z['omit'].items():row(h,g)
        lines.extend(['','Short/long pairs ordered correctly, with half credit for ties. A pair shares its fold and sheet.'])
        head('Mixed sheet','Pairs','Base credit','Initial added credit')
        for k,(x,n) in t['base']['by'].items():row(k,n,x,t['added']['by'][k][0])
        lines.extend(['','All known outcomes plus missing cases in the named category. Page denotes last indexed row.'])
        head('Missing added','Total','Worst','Best')
        for k,v in t['bounds'].items():row(k,*v)
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    safe()
    with (D/'extent.md').open('x',encoding='utf8',newline='\n') as out:out.write(render())
