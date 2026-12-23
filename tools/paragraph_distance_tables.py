"""Render saved anonymous or structural receipts only. No source or model calls."""
import sys,math,json,statistics as st
from pathlib import Path
from collections import Counter
OUT=Path(__file__).resolve().parents[1]/'reports/paragraph_distance'
def get(k):
    return json.loads((OUT/(k+'.json')).read_bytes())
def fmt(x):
    return '—' if x is None else f'{x:+.3f}'
def triple(x):
    return ' / '.join(map(fmt,x))
def pct(rows):
    k=sum(rows)
    n=len(rows)
    z=1.95996398454
    a=k/n+z*z/(2*n)
    b=z*math.sqrt(k*(n-k)/n**3+z*z/(4*n*n))
    v=100/(1+z*z/n)
    return f'{k} ({max(0,(a-b)*v):.1f}–{min(100,(a+b)*v):.1f}%)'
def file(k,lines):
    (OUT/(k+'.md')).write_bytes(('\n'.join(lines)+'\n').encode())

def controls():
    lines=['# E2414 | Controls before manuscript outcomes','',
           '**Calibration failed.** A geometry-only vocabulary gave 19 joint calls in 20, above the limit of one. Drift gave two. Calibration failed before the geometry output correction on drift alone. The registered descriptive comparison may proceed. No follow-up nomination.','',
           'Each row uses 20 paired seeds. Counts show calls and Wilson 95% intervals for this generator. Contrasts per thousand are means over draws in earlier-same, later-same, balanced order. Positive favors the flank within the recorded paragraph.','',
           '|Generator|IT|ZL|Both|IT contrasts|ZL contrasts|','|---|---|---|---|---|---|']
    for mode in ['geometry_draws','drift','copy','reset']:
        z=get(mode)
        assert len(z)==20
        for r in z:
            assert r['both']==(r['IT']['call'] and r['ZL']['call'])
            for w in ['IT','ZL']:
                t=r[w]
                a,b,m=t['means']
                assert t['call']==(m>=1 and a>0 and b>0 and t['undefined']==0 and t['low']>0)
        fields=[pct([r[w]['call'] for r in z]) for w in ['IT','ZL']]+[pct([r['both'] for r in z])]
        fields+=[triple([st.mean(r[w]['means'][j] for r in z) for j in range(3)]) for w in ['IT','ZL']]
        lines.append('|['+mode+']('+mode+'.json)|'+'|'.join(fields)+'|')
    lines+=['','The reset is deliberately large. Copying misses and drift calls vary across seeds. The geometry mechanism gives similar lines similar word classes purely by flags, width and position. Two directions do not undo that dependence. A simple example has every opening and closing line use a distinctive vocabulary, while middles use another. A center in the middle often faces an across-flank that opens or closes a paragraph and a same-flank that is also in the middle. Reversing all such examples preserves this contrast. These are possibilities, not estimates of scribal behavior. [Frozen definitions](../../experiments/E2414_CONTROL_LOCK.md) · [filename incident](write_failure.md).',
            '', '## Farmer directions','',
            'The [fixed public edition](../../literature/notes/E2412_COOKBOOKS_20261221.md) supplies 688 ordered first directions, 32,536 words and 4,348 imposed lines. No list, heading, chapter crossing or invented filler. Later paragraphs and recipes outside the fixed markup are absent. Each contributing chapter gets equal weight per direction. The ends of the selected paragraphs stand for changes of recipe, without assuming that the end is the final instruction. [Full denominators, widths, losses, omissions and resampling](farmer.json).','',
            '|Division|Windows|Used marks|Chapters|Earlier / later / balanced|Omission range|Bootstrap range|','|---|---:|---:|---:|---|---|---|']
    f=get('farmer')
    for k in ['true','shift']:
        x=f[k]['exact']
        lines.append(f"|{k}|{x['windows']}|{f[k]['geometry']['marks']}|{x['sheets']}|{triple(x['means'])}|{fmt(x['low'])} to {fmt(x['high'])}|{triple(x['ranges'][2][1:])}|")
    lines+=['','The real divisions failed the single-reading check, including opposite directions. The much lower shifted value cannot isolate the role of recipe identity. Of 657 internal marks, 95 real versus 633 shifted follow eight-word lines. Of 1,693 and 1,662 windows respectively, only 1,170 centers coincide. There were 428 versus 456 short-interior losses after the one-mark test.','',
            'Below, each cell gives window count and within minus across per thousand. A missing direction has no mean. No chapter-specific criterion.','',
            '|Chapter|Recipes|Rows|Real earlier|Real later|Shift earlier|Shift later|','|---|---:|---:|---|---|---|---|']
    def roman(x):
        n=last=0
        for c in x[::-1]:
            a={'X':10,'V':5,'I':1}[c]
            n+=a if last<=a else -a
            last=a
        return n
    for h in sorted(f['true']['chapter'],key=roman):
        def cell(z):
            return f"{z['windows']} ({fmt(z['delta'])})" if z else '—'
        entries=[cell(f[k]['exact']['by_sheet'].get(h,{}).get(d)) for k in ['true','shift'] for d in ['earlier','later']]
        lines.append('|'+h+'|'+'|'.join(map(str,f['true']['chapter'][h]+entries))+'|')
    file('controls',lines)

if __name__=='__main__':
    controls()
