"""Summarize the frozen simulations and illustrate the exact decomposition on three fixed books."""
from collections import Counter
from pathlib import Path
import json,statistics
from unittest.mock import patch
from tools import length_edit_controls as control
from tools.length_edit_stat import CLASSES,COLS,summarize
def run():
    out=control.OUT
    frame=json.loads((out/'frame.json').read_bytes())['lines']
    answer={}
    for mode in range(3):
        books=json.loads((out/f'synthetic_{mode}.json').read_bytes())
        examples=[]
        def record(tables,sup):
            grouped={}
            for i,c in enumerate(CLASSES):
                sums=[sum(v[i][j] for v in tables.values()) for j in range(6)]
                grouped[c]=dict(zip(COLS,sums))
            den=sum(v['observed_count'] for v in grouped.values())
            total=sum(v['reference_gap_sum']-v['observed_gap_sum'] for v in grouped.values())
            comp=sum(v['composition'] for v in grouped.values())
            within=sum(v['within'] for v in grouped.values())
            assert abs(total-comp-within)<1e-8
            examples.append(dict(edges=den,total_gain=total/den,composition=comp/den,within=within/den,
                                 parts=grouped))
            return summarize(tables,sup)
        with patch.object(control,'summarize',record):
            first=control.panel(frame,mode,0)
        assert first==books[0]
        answer[mode]=dict(joint=sum(all(a['admit'] for a in b.values()) for b in books),
                          views={w:dict(admit=sum(b[w]['admit'] for b in books),
                          support=sum(b[w]['adequate'] for b in books),lower_positive=sum(b[w]['low']>0 for b in books),
                          mean_min=min(b[w]['mean'] for b in books),mean_max=max(b[w]['mean'] for b in books),
                          mean=statistics.mean(b[w]['mean'] for b in books)) for w in first},
                          first_book=dict(zip(first,examples)))
    (out/'summary.json').write_text(json.dumps(answer,indent=2)+'\n')
    for k,v in answer.items():
        print(k,v['joint'],v['views']['itraw'],[(p,round(v['first_book']['itraw'][p],4)) for p in ['total_gain','composition','within']])
if __name__=='__main__':run()
