"""Plain tables from receipts only."""
from pathlib import Path
import sys,json,math
D=Path(__file__).resolve().parents[1]/'reports/ahead'
def read(k):return json.loads((D/(k+'.json')).read_bytes())
def wilson(k,n=20):
    z=1.96
    a=(k+z*z/2)/(n+z*z)
    d=z*math.sqrt(k*(1-k/n)+z*z/4)/(n+z*z)
    return f'{k} ({max(0,a-d):.3f}–{min(1,a+d):.3f})'
def main():
    out=['# E2425 | Numeric tables, 22 December 2026','',
         'Read-only summaries. No new estimates from the source. See the [decision](../E2425_ONE_ROW_DECISION.md).','',
         '## Paired calibration','','Calls out of 20 with Wilson 95% intervals. Failure counts overlap.','',
         '|Mechanism|IT|ZL|Both|','|---|---|---|---|']
    for k,t in read('calibration').items():out.append('|'+k+'|'+'|'.join(wilson(t['calls'][u]) for u in ('IT','ZL','joint'))+'|')
    out+=['','[All simultaneous failures by criterion](calibration.json). Each caseNN.json records every gain, omission and matched credit by view.']
    for w in ['IT','ZL','recipe']:
        source=read(w)
        for key,z in source.get('result',source).items():
            if key not in ('all','reduced'):continue
            logs=z['log']
            n=sum(t['tokens'] for t in logs)
            chang=[sum(t['changed'][j] for t in logs)/n for j in range(39)]
            out+=['',f'## {w} {key}','',f'Graded {z["graded"]}, marks {z["marks"]}. Unseen held tokens {sum(t["unseen"] for t in logs)}/{sum(t["held"] for t in logs)} before censoring. Across fitting folds {sum(t["movable"] for t in logs)}/{n} movable occurrences. Fraction actually changed across 39 disruptions {min(chang):.4f}–{max(chang):.4f}. Maximum gradient {max(t["gradient"] for t in logs):.2g}.',
              '', 'Sheet means. Losses are bits and gain is base loss minus added loss. Bounds include hypothetical extensions. Each answer is shared for the paired gain.','',
              '|Measure|Estimate|Completion minimum|Completion maximum|','|---|---:|---:|---:|']
            lo,hi=z['bounds']
            for i,x in enumerate(z['losses'][:2]):
                out.append(f'|{["Base","Added"][i]} loss|{x:.7f}|{-hi[i]:.7f}|{-lo[i]:.7f}|')
            out.append(f'|Gain|{z["gains"][0]:.7f}|{lo[2]:.7f}|{hi[2]:.7f}|')
            out+=['',f'Base and added Brier {z["Brier"][0]:.6f} and {z["Brier"][1]:.6f}. Bootstrap {z["bootstrap"][0]:+.6f} to {z["bootstrap"][1]:+.6f}. Beats {z["beats"]}/39 disruptions.',
                  '','Row calibration. Each triplet gives row count, average forecast and observed rate. A dash denotes an empty cell.',
                  '','|Lower edge|Base|Added|','|---|---|---|']
            for i in range(10):
                row=[]
                for b in z['bins']:
                    count,prob,y=b[i]
                    row.append(f'{count}, {prob/count:.4f}, {y/count:.4f}' if count else '–')
                out.append(f'|{i/10:.1f}|'+ '|'.join(row)+'|')
            out+=['','Matched ranking after sealing. Direction refers to the marked example. Gaps count recorded line numbers, bucketed for display. Exact distances are in the linked receipt.',
             '','|Orientation|Sheets|Cells|Pairs|1–3|4–6|7–12|13+|Base|Added|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
            for name,m in z['matched'].items():
                dist=m['separation']
                parts=[sum(v for k,v in dist.items() if l<=int(k)<=r) for l,r in [(1,3),(4,6),(7,12),(13,10000)]]
                assert sum(parts)==sum(dist.values())
                out.append(f'|{name}|{m["sheets"]}|{m["cells"]}|{sum(parts)}|'+ '|'.join(map(str,parts))+f'|{m["credit"][0]:.6f}|{m["credit"][1]:.6f}|')
            out+=['',f'[Exact estimates and grading details]({w}.json) · [41-column probability receipt]({w}_{key}.npz)','',
              '|Omitted unit|Fixed-fit gain|','|---|---:|']
            for k in (['sheet'] if w=='recipe' else ['sheet','gathering']):
                for h,x in sorted(z[k].items()):out.append(f'|{h}|{x:+.7f}|')
    return '\n'.join(out)+'\n'
if __name__=='__main__':
    f=D/'tables.md'
    if sys.argv[1:]==['check']:assert main()==f.read_text(encoding='utf8')
    else:
        with f.open('x',encoding='utf8',newline='\n') as t:t.write(main())
