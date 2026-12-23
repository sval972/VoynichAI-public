"""Aggregate and cross-check receipts only. All rates printed in percentage points."""
import json,sys,math
from fractions import Fraction as F
from statistics import median
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'reports/unspaced_end'
def read(k):return json.loads((D/(k+'.json')).read_bytes())
def pct(x):return f'{100*float(F(x)):.3f}'
def ran(xs):
    a=list(xs)
    return f'{min(a)} / {median(a):g} / {max(a)}'
def Wilson(k,n=20):
    p=k/n
    d=1+1.96**2/n
    a=p+1.96**2/(2*n)
    b=1.96*math.sqrt((p*(1-p)+1.96**2/(4*n))/n)
    return f'{max(0,100*(a-b)/d):.1f}–{min(100,100*(a+b)/d):.1f}%'
def check(t,n):
    raw=F(t['base'])*t['den']
    assert raw.denominator==1
    for k,p in [('fixed','fixed'),('scores','')]:
        assert len(t[k])==n and t[p+'wins']==sum(x<raw for x in t[k]) and t[p+'ties']==t[k].count(raw)
    if n==39:assert t['scores']==t['fixed']
    checks=[raw*100>=3*t['den'],F(t['without20'][2])>0,t['wins']>={39:38,199:190}[n]]
    for v in t['drop'].values():checks.append(bool(v) and all(x and F(x[2])>0 for x in v.values()))
    assert all(checks)==t['passed']
    return all(checks)
def panel():
    c=read('calibration')
    rows=[]
    for law,z in c.items():
        counts=[0]*3;single=[[],[]]
        for j in range(20):
            x=read('trial%02d'%j)[law]
            a,b=[check(x[w],39) for w in ('IT','ZL')]
            counts=[v+y for v,y in zip(counts,[a,b,a and b])]
            for j,w in enumerate(('IT','ZL')):
                single[j].append(x[w]['counts'].get('ordinary_single_sheet_types',0))
        assert counts==z['calls'] and (counts[2]>=16 if law=='plant' else max(counts)<=1)==z['passed']
        rows.append([law,*[f'{k} ({Wilson(k)})' for k in counts],*map(pct,z['mean']),*map(ran,single)])
    return rows
def render():
    text=['# E2428 | Detailed results','','[Decision](../E2428_UNSPACED_ENDINGS_DECISION.md) · [Lock](../../experiments/E2428_LOCK.md). Rates are percentages. Differences are terminal minus interior in percentage points. Controls count comparisons before weighting. Each subgroup averages its eligible rows within each contributing sheet, then sheets equally.','']
    def table(name,h,L):
        text.extend(['## '+name,'','| '+' | '.join(h)+' |','|'+'---|'*len(h)])
        for row in L:text.append('| '+' | '.join(map(str,row))+' |')
        text.append('')
    table('Known answers, calls per 20 with Wilson 95% intervals and single-sheet ordinary types (min / median / max)',
         ['Mechanism','IT','ZL','Joint','IT S Δ','ZL S Δ','IT singleton shapes','ZL singleton shapes'],panel())
    wraps=read('readable')
    table('Constructed word stream', ['Panel','Rows','Admitted','Fraction %','Controls','D Δ','P Δ','S Δ','Wins rebuilt','Wins fixed','Changed scores / 199'],
          [[k,t['rows'],t['summary']['rows'],pct(F(t['summary']['rows'],t['rows'])),t['summary']['controls'],
              *(pct(t['summary']['rates'][i][2]) for i in 'DPS'),t['ref']['wins'],t['ref']['fixedwins'],sum(a!=b for a,b in zip(t['ref']['scores'],t['ref']['fixed']))] for k,t in wraps.items()])
    s=read('score')
    head=['Panel','Rows','Controls','Sheets','Gatherings','Strict','D Δ','P Δ','S Δ','Possible only Δ','Enclosed with cuts Δ','Inside token Δ']
    def parts(k,t):
        if not t:return [k,'unavailable']+['']*10
        rr=t['rates']
        for j in range(3):
            assert F(rr['D'][j])==sum(F(rr[c][j]) for c in ('optional','internal_cut','inside_token','S'))
        return [k,*(t[x] for x in ('rows','controls','sheets','gatherings','strict')),
             *(pct(rr[c][2]) for c in ('D','P','S','optional','internal_cut','inside_token'))]
    for w in ('IT','ZL'):
        z=s[w];r=z['disrupt']
        assert z==read('sealed_'+w)
        check(r,199)
        table(w+' absolute rates',['Class','Final','Interior','Difference'],[[k,*map(pct,t)] for k,t in z['main']['rates'].items()])
        rows=[parts(k,z[k]) for k in ('main','less','length','both','strict')]
        for k in ('suffix','suffix_less'):
            v=parts(k,z[k])
            rows.append(v[:6]+['','',v[8],'','',''])
        for mode in ('matched_offsets','all_slots'):
            for ref in ('own','common'):rows.append(parts(mode+' '+ref,s['shared'][mode][w][ref]))
        table(w+' diagnostics (less excludes gathering 20 from both sides)',head,rows)
        text.extend(['The raw suffix comparison uses S only.',''])
        table(w+' structural breakdown',head,[parts(k+' '+str(b),v) for k,t in z['diagnostics'].items() for b,v in t.items()])
        table(w+' assessment omissions, original references',['Deleted','Rows','Sheets','S Δ'],[[k+' '+b,*v[:2],pct(v[2])] if v else [k+' '+b,0,0,'undefined'] for k,t in r['drop'].items() for b,v in t.items()])
        table(w+' donor matches, summed per slot including reuse',['Role','Slots','D','P','Enclosed','S','Start only','End only','Whole line only','Internal only','Mixed','Absent'],
             [[k,t['slots'],*t['hits'],*(t['locations'].get(v,0) for v in ['start','end','whole','internal','mixed','absent'])] for k,t in z['locations'].items()])
    return '\n'.join(text)
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    if sys.argv[1:]==['controls']:print(panel())
    elif sys.argv[1:]==['write']:
        t=render()
        with (D/'tables.md').open('x',encoding='utf8',newline='\n') as h:h.write(t)
    elif sys.argv[1:]==['check']:assert render()==(D/'tables.md').read_text(encoding='utf8')
    else:raise ValueError
