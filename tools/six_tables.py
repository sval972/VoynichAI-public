"""Render existing audited results only, check jump bias by breakpoint enumeration."""
import json,hashlib,sys,statistics
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'reports/six_lines'
def read(name):return json.loads((P/(name+'.json')).read_bytes())
def table(cols,rows):
    lines.extend(['|'+'|'.join(cols)+'|','|'+'---|'*len(cols)])
    for row in rows:
        assert len(row)==len(cols)
        lines.append('|'+'|'.join(f'{100*v:.4f}' if isinstance(v,float) else str(v) for v in row)+'|')
    lines.append('')
def render(w,d):
    view=read('geometry')[w]
    z=d['summary']
    lines.append('## '+w+'\n')
    s=view['summary']
    h=s['sheets']
    q=s['gatherings']
    assert len(d['raw'])==s['windows'] and sum(t['N'] for t in d['raw'])==s['indices']
    counts=Counter()
    for t in d['raw']:
        assert 16<=t['N'] and len(t['counts'])==9
        for c in t['counts']:
            assert len(c)==5 and all(type(i)==int and 0<=i<=t['N'] for i in c)
        counts.update({1:1} if t['values'][0]>0 else {0:1} if t['values'][0]==0 else {-1:1})
    assert z['signs']['windows']==[counts[i] for i in (1,0,-1)]
    # Exactly k rows before jump. The cross-boundary lag groups change by 0,2,10,2,0 units.
    totals=Counter()
    for r in view['layout']:
        n=len(r['n'])
        for j in range(n-5):
            totals[r['sheet']]+={2:2,3:10,4:2}.get(n//2-j,0)
    expected=.16/14*statistics.mean(totals[k]/h[k] for k in h)
    assert abs(expected-read('calibration')[w]['jump']['expected'])<1e-12
    names=['D','weighted M','H1','H3','H5','M1','M3','M5','shift 1','shift 3','shift 5']
    table(['Measure','Mean','Lower','Upper'],[[n,v,*t] for n,v,t in zip(names,z['mean'],z['bootstrap'],strict=True)])
    table(['Subset','Windows','Sheets',*names],[[k,v['n'],v['sheets'],*v['mean']] for k,v in d['subsets'].items()])
    for kind,drop,ns in [('gatherings','drop_gathering',q),('sheets','drop_sheet',h)]:
        lines.append('### Individual '+kind+' and removal of each\n')
        table(['Unit','Windows','Unit D','Unit weighted M','D without','Weighted M without','H1 without','H3 without','H5 without'],
              [[k,ns[k],*v[:2],*z[drop][k][:5]] for k,v in z[kind].items()])
    assert all(z['flags'].values())==read('audit')['passed'][w]
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['check'])
    assert hashlib.sha256((P/'result.json').read_bytes()).hexdigest()==read('audit')['hash']
    lines=['# E2422 | Components, fixed-sheet ranges and omissions\n',
           'All rates and contrasts multiplied by 100. Bounds use 2,000 resamples of whole sheets, with windows fixed. M is same-index agreement, shift averages both directions in both orders, H subtracts shift from M. Within each lag use absolute weights. See the [decision](../E2422_SIX_LINES_DECISION.md) and [integer counts and full readback](result.json).\n']
    for w,d in read('result').items():render(w,d)
    p=P/'tables.md'
    raw=('\n'.join(lines)+'\n').encode()
    if len(sys.argv)==1:
        with p.open('xb') as fp:fp.write(raw)
    assert p.read_bytes()==raw
    print('PASS both panels, raw counts, analytic jump and omissions')
