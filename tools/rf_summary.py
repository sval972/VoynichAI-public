"""Post-score reporting from audited saved receipts only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_tables import *
def ranks(tot):
    return [sum(t[i] for t in tot) for i in range(4)]
def render():
    L=calibration('B',['Sheet null','Shortening null','Plant'])
    L.append('\nChecks are gain, omissions, refit, movement, then disruption. Losses are bits per junction averaged equally over represented sheets. A smaller loss is better.')
    V=get('supplement')
    L.extend(['','Shared-choice limits for the two-view mean '+fmt(V['joint'])+'.'])
    for w in W:
        Z=V[w];o=get('outB'+w)
        L.extend(['','## '+w,'','Bootstrap '+fmt(Z['bootstrap'])+'. Discordant-label limits '+fmt(Z['bounds'])+'.',
                   head('Selection','Rows','Breaks','Sheets','Layout loss','Added loss','Gain','Break rate','Predicted base','Predicted added','Brier base','Brier added')])
        for k,v in Z['stats'].items():
            if v:L.append(line(k,*v))
            else:L.append(line(k,0,*['—']*10))
        L.append(head('Omission, fixed predictions','Gain'))
        for k,v in o['omit'].items():L.append(line(k,v))
        L.append('\nHand refits remove all associated sheets. Unknown levels follow hand, section, variety, P class and initial. Weight and contribution refer to the original comparison.')
        L.append(head('Hand','Rows withheld','Test rows / breaks / sheets','Losses and gain','Absent levels','Original mass','Contribution'))
        for k,t in Z['hand'].items():
            v=t['result']
            L.append(line(k,t['removed'],v[:3] if v else '—',v[3:6] if v else '—',str(t['unknown']),t['weight'],t['main_contribution']))
        L.append('\nOnly pages with both classes. Each entry gives ordering credit, possible pairs, allocation credit and true number of breaks. The true count is supplied only to the final allocation step.')
        L.append(head('Sheet','Pages','Short x first','Layout','Added'))
        total=[]
        for k,P in Z['rank'].items():
            total+=list(P.values())
            L.append(line(k,len(P),*[ranks(t) for t in zip(*P.values())]))
        L.append(line('All',len(total),*[ranks(t) for t in zip(*total)]))
    L.extend(['','## Loss and agreement inventory','',
        'At each numbered x in either index, a missing x is absent. Otherwise each failed condition is reported, including unavailable next row. Both statuses are supplied only for eligible joins.',head('IT / ZL','Rows')])
    for k,v in get('supportB')['overlap'].items():L.append(line(k,v))
    return '\n'.join(L)+'\n'
if __name__=='__main__':
    safe()
    with (D/'B.md').open('x',encoding='utf8',newline='\n') as out:out.write(render())
