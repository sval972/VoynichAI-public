"""Width-only common-support ceilings; does not compute a duplicate or cipher profile."""
from collections import Counter
from itertools import groupby
from pathlib import Path
import json
from tools.wheel_page_survival import geometry

def main():
    out={}
    for (w,page),lines in geometry().items():
        row=out.setdefault(w,dict(words=0,sheet_counts=Counter(),windows=Counter(),spanning=Counter()))
        for n,sheet,widths,strict in lines:
            runs=[sum(1 for _ in g) for ok,g in groupby(widths,key=lambda x:x is not None) if ok]
            assert widths[0] is None and widths[-1] is None
            row['words']+=sum(runs);row['sheet_counts'][sheet]+=sum(runs)
            for k in (3,5,7,9,11,13,15,17,19,21):
                row['windows'][k]+=sum(max(0,length-k+1) for length in runs)
                row['spanning'][k]=0
    for r in out.values():
        r['sheets']=sum(v>0 for v in r['sheet_counts'].values())
        r['largest_sheet']=max(r.pop('sheet_counts').values())
    Path('results/preparation/law_and_graph_layout.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':main()
