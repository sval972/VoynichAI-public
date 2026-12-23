"""Publish arithmetic from verified outputs only."""
import sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f
def fmt(x):
    if isinstance(x,float):return '%.6f'%x
    if x is None:return 'impossible'
    if isinstance(x,(list,tuple)):return ' / '.join(map(fmt,x))
    return str(x)
def render():
    lines=[]
    def title(t):lines.extend(['',t,''])
    def tr(*cols):lines.append('| '+' | '.join(map(fmt,cols))+' |')
    def head(*cols):tr(*cols);tr(*(['---']*len(cols)))
    title('# E2430 | Verified calculations')
    title('Roles in order E, G, I are line start, after the mark and other ordinary divisions. Paired gaps are G−E then G−I. Values rounded here. Files retain full precision.')
    title('## Calibration')
    title('40 coupled cases per law. Intervals are conditional 95% Wilson ranges. Failure columns overlap. For joint cell summaries use the smaller cell advantage across editions.')
    head('Law','Reading','Calls','Interval','Gap / deletion / disruption failures','Positive cell advantage','Average cell advantage')
    for n,a in zip(['E','I','Half','By length','Plant'],f.get('calibration')['summary']):
        for w,v in a.items():tr(n,w,v['hits'][0],v['hits'][1:],v['fails'],v['cell_positive'],v['mean_cell'])
    for w in f.W:
        M=f.get('measurement')[w];Z=f.get('geometry')[w];Y=f.get('moves')[w]
        for tag in ('main','side'):
            t=M[tag];u=Z[tag]
            title('## '+w+' · '+tag)
            title('E / G / I counts. Common means a row with the same page, number and class in both original frames. Both retained also requires inclusion for this role in both frames.')
            head('Positions','Without doubt','On common rows','Distinct rows','Rows without doubt','Common rows','Both retained')
            tr(u['counts']['all'],u['counts']['certain'],u['counts']['common'],[len(x) for x in u['rows']],u['certain'],u['common'],u['both_retained'])
            title('Cell advantage %.6f. Each pair of disruption counts includes ties. Complementing every swap flag need not give the same value.'%t['cell'])
            head('Swap','Inclusive','Total','Ties','Complement symmetric')
            for ref,x in zip('EI',t['swap']):tr(ref,x['inclusive'],len(x['cmp']),x['ties'],x['complement_equal'])
            title('Widths are segment lengths. Each sheet contributes one total mass per role. Subgroup means condition on the indicated subset separately for each role. The last three columns decompose the gaps without refitting.')
            head('Group','Mass','E / G / I','Gaps','o','q','Rest')
            for k,b in u['terms'].items():tr(k,b['mass'],b['full'][:3],b['full'][3:],b['o'][3:],b['q'][3:],b['rest'][3:])
            title('Refitted omissions. Original surviving cells and weights.')
            head('Removed','G−E','G−I')
            for k,v in t['omit'].items():tr(k,*v)
        title('## '+w+' · aggregate total variation')
        T=f.get('exact_'+w)
        head('Removed','Common coefficient interval','Single distance','Free by sheet','Free by cell')
        v=Z['original']['fixed'];tr('Original unmatched',[float(F(a)) for a in v['interval']],v['tv'],'—','—')
        for k,v in Z['regions'].items():
            z=v['fixed'];tr(k,[float(F(a)) for a in z['interval']],z['tv'],*[float(F(T[k][n]['lo'])) for n in ['sheet','cell']])
        title('## '+w+' · scalar ratings')
        s=Y['scalar']
        title('%d comparison positions at the final match. Omissions remove the named unit from that match.'%s['comparators'])
        head('Restriction','Rows','Sheets','E','G','I','G−I')
        for k in ('original','sheets','rows','nonfinal','matched','certain','common'):tr(k,*s[k])
        for k,a in s['oms'].items():
            if k!='all':tr('Remove '+k,*a)
        for rule in ('adjacent','wide'):
            title('## '+w+' · '+rule+' marker changes')
            title('All samples assume perfect detection. N and k count movable and minimally affected units. Sample gives size and exact-law miss chance rounded to six places. Protect gives minimum perfectly checked rows against arbitrary remaining moves. Separation is impossible to defeat in every frame. Zero rows need protection for that margin.')
            head('Removed','Band margin','N rows','k rows','Sample rows','Protect rows','N sheets','k sheets','Sample sheets','Separation margin','Maximum loss of separation')
            for k,t in Y[rule]['frames'].items():
                x=t['band'];y=t['sep'];a=x['rows'];b=x['sheets']
                assert y['rows']['k']==y['sheets']['k']==None and y['rows']['protect']==0
                tr(k,float(F(x['margin'])),a['n'],a['k'],a['sample'],a['protect'],b['n'],b['k'],b['sample'],float(F(y['margin'])),float(F(y['rows']['possible'])))
    return '\n'.join(lines).strip()+'\n'
if __name__=='__main__':
    f.safe();assert all(f.get('independent').values())
    text=render()
    with (f.D/'tables.md').open('x',encoding='utf8',newline='\n') as out:out.write(text)
