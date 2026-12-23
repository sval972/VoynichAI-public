"""Layout-only Currier A/B volumes; exclude every mixed sheet from the comparison."""
from collections import Counter,defaultdict
import json
from pathlib import Path
from tools.wheel_page_survival import geometry

OUT=Path('results/preparation/relative_key_volume.json')

def main():
    info={r['page']:r for r in json.loads(Path('results/feasibility/hand_section_crossing.json').read_bytes())['pages']}
    data=geometry()
    sheets=defaultdict(set)
    for (w,p),lines in data.items():
        r=info[p]
        if any(any(x is not None for x in q[2]) for q in lines):
            sheets[r['sheet']].update(v[0] for v in r['labels'])
    results={}
    for w in ('IT','ZL'):
        totals=defaultdict(Counter);cells=defaultdict(lambda:defaultdict(Counter))
        for (v,p),lines in data.items():
            if v!=w:continue
            r=info[p];sheet=r['sheet']
            if len(sheets[sheet])!=1 or len(r['labels'])!=1:continue
            variety,_,section=r['labels'][0]
            if variety not in ('A','B'):continue
            n=sum(x is not None for _,_,widths,_ in lines for x in widths)
            if n:
                totals[variety][sheet]+=n
                cells[variety][str(r['davis'])+'/'+section][sheet]+=n
        results[w]={}
        for v,c in totals.items():
            order=sorted(c)
            results[w][v]=dict(fit=sum(c[s] for s in order[::2]),held=sum(c[s] for s in order[1::2]),
                sheet_words=dict(c),hand_section={k:dict(z) for k,z in cells[v].items()})
    OUT.write_text(json.dumps(results,indent=2)+'\n')
    print({w:{v:[q['fit'],q['held'],len(q['sheet_words'])] for v,q in a.items()} for w,a in results.items()})

if __name__=='__main__':main()
