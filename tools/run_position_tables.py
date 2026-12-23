"""Read only the layout and calibrated ordinary aggregates. No source access or fits."""
from pathlib import Path
from collections import Counter
from statistics import fmean
import sys,math,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run_position_scope as q

def row(*v):
    return '|'+ '|'.join(map(str,v))+'|'
def vec(v):
    return ' / '.join(f'{x:+.4f}' for x in v)

def render():
    meta=q.fetch('layout')
    frame=q.fetch('opportunities')
    results=q.fetch('ordinary')
    assert q.inventory(meta)==frame
    text=['# Ordinary role tables | 21 December 2026','',
          '[Opportunity counts](opportunities.json) · [Structural projection](layout.json) · [Ordinary calibration only](ordinary.json) · [Freeze](../../experiments/RUN_POSITION_CONTROLS.md).',
          '', 'The three numbers in each gain cell compare the fitted position class to global, length alone, and the within-row permutation mean respectively. All are composite bits per usable word, positive for position. Each row is averaged first, then each sheet. Positive counts are numbers of contributing sheets above zero. Role subsets have their own denominators.','']
    for w in ('IT','ZL'):
        rows=q.load(meta,w)
        d=results[w]
        s=d['positions']
        cases=d['cases']
        group=list(q.support(rows))
        plain=[x for x in rows if not x.cut]
        text.extend([f'## {w}','',row('Position or width','Rows','Sheets','Words','Bits vs global / length / permutation','Positive sheets'),
                     '|---|---:|---:|---:|---|---|'])
        cells=['second','penultimate','both','deeper']
        widths=sorted([k for k in s if k.startswith('length')],key=lambda k:int(k[6:]))
        assert sum(s[k]['slots'] for k in cells)==sum(s[k]['slots'] for k in widths)==s['all']['slots']
        for k in ['all']+cells+widths:
            r=s[k]
            z=[(x,i) for x in plain for i in x.use if k in ('all','length'+str(x.n),
                     'both' if x.n==3 else 'second' if i==1 else 'penultimate' if i==x.n-2 else 'deeper')]
            assert (len(z),len({x.key for x,i in z}),len({x.sheet for x,i in z}))==(r['slots'],r['rows'],r['sheets'])
            columns=list(zip(*r['per_sheet'].values()))
            assert all(abs(fmean(col)-v)<1e-10 for col,v in zip(columns,r['bits']))
            text.append(row(k,r['rows'],r['sheets'],r['slots'],vec(r['bits']),' / '.join(str(sum(x>1e-12 for x in col)) for col in columns)))
        text+=['','### Number of slots able to change class','',
               row('Layout','Rows','Sheet counts','Left / total','Right / total','Both informative rows','Equivalent sheets if row weighted'),
               '|---|---:|---|---:|---:|---:|---:|']
        for label,targets in [('admitted',[t for t in rows if t.cut]),('supported',[x[0] for x in group])]:
            g=d['geometry'][label]
            assert g['by_sheet']==Counter(x.sheet for x in targets)
            for j,h in enumerate(g['halves']):
                mask=[(x.cut-1-i if j==0 else i-x.cut) for x in targets for i in x.use if (i>x.cut)==bool(j)]
                assert len(mask)==h['slots'] and sum(k in (1,2) for k in mask)==h['moving']
            text.append(row(label,len(targets),', '.join(map(str,sorted(g['by_sheet'].values(),reverse=True))),
                 *[str(t['moving'])+'/'+str(t['slots']) for t in g['halves']],g['both'],round(g['effective'],3)))
        text+=['','### Constructed panels','',
               'C uses one full control, R uses a stretch of its own length. Letters give the left and right sources in that order. CC uses one record once. Other pairs use two different records. The decisions include omissions. Raw sign patterns ignore omissions. Half estimates are panel averages of equal-sheet means.','',
               row('Truth','Call C / R / abstain','Signs CC / RR / RC / CR','Left / right / combined bits','Available ordered panels','Records touched / available','Mean distinct / uses per panel','Peak uses in one panel / all panels'),
               '|---|---|---|---|---:|---:|---:|---:|']
        for mode,x in cases.items():
            p=x['panels']
            calls=Counter(t['call'] for t in p)
            sides=Counter(t['sides'] for t in p)
            assert len(p)==200 and calls==x['calls'] and sides==x['sides']
            for t in p:
                a,b,c=t['means']
                assert abs((a+b)/2-c)<1e-10
                u=list(t['drops'].values())
                assert len(u)==g['halves'][0]['sheets']
                chosen='?'
                if None not in u:
                    if min(u+[a,b])>1e-12:chosen='R'
                    if max(u+[a,b])< -1e-12:chosen='C'
                assert chosen==t['call']
            choices=1
            sources=set()
            for t,f,l,r,pairs in group:
                legal={'CC':[(u,u) for u in f],'RR':pairs,'RC':[(x,y) for x in l for y in f],'CR':[(x,y) for x in f for y in r]}[mode]
                assert all((u.key==v.key)==(mode=='CC') for u,v in legal)
                choices*=len(legal)
                sources.update(x.key for v in legal for x in v)
            assert sum(int(k)*v for k,v in x['use_histogram'].items())==sum(t['uses'] for t in p)
            fmt=lambda c,n:' / '.join(str(c.get(k,0)) for k in n)
            text.append(row(mode,fmt(calls,'CR?'),fmt(sides,['CC','RR','RC','CR']),
                vec(map(fmean,zip(*(t['means'] for t in p)))),choices,f"{x['distinct']} / {len(sources)}",
                f"{fmean(t['distinct'] for t in p):.3f} / {p[0]['uses']}",f"{max(t['peak'] for t in p)} / {x['max_uses']}"))
        text+=['','Ordered panels count independent choices of **record addresses** per template allowing reuse across rows. Distinct choices may have identical observations. Repeated panel draws never multiply independent sheets.','']
    return '\n'.join(text)+'\n'

if __name__=='__main__':
    if not __debug__:raise SystemExit(2)
    value=render().encode()
    target=q.OUT/'tables.md'
    if sys.argv[1:]==['check']:
        assert target.read_bytes()==value
        print('Matched layout, role, sheet, controls, reuse and decision tables.')
    elif sys.argv[1:]==['write']:
        with target.open('xb') as f:f.write(value)
    else:raise SystemExit(2)
