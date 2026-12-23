"""Readable rendition of the completed E2445 aggregate. No source reader or grade."""
import sys,csv,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cut_receipt import saved
from fractions import Fraction as F
D=Path(__file__).resolve().parents[1]/'reports/cut_inventory'
def table():
    stream=io.StringIO()
    out=csv.writer(stream,lineterminator='\n')
    data=saved()
    metrics=sorted(data['strict']['full']['stats'])
    cols=['population','group','value','rows','offsets','decision']+[f'{k}_{side}' for k in metrics for side in ('lo','hi')]
    cols+=['exclusive_lo','exclusive_hi','covered_lo','covered_hi','sheets','defined_lo','defined_hi',
           'equal_exclusive_lo','equal_exclusive_hi','equal_covered_lo','equal_covered_hi']
    out.writerow(cols)
    def vals(L):return [round(float(F(v)),9) if v is not None else 'undefined' for v in L]
    for k in ['strict','spacing','all']:
        for dim in ('full','split','band','role','sheet','gathering','omit_sheet','omit_gathering'):
            group=data[k][dim]
            for name,r in ({'all':group} if dim=='full' else group).items():
                t=[k,dim,name,r['rows'],r['offsets'],r['decision']]+[n for tag in metrics for n in r['stats'][tag]]
                t+=vals(r['exclusive_rate'])+vals(r['covered'])
                if 'equal' in r:
                    eq=r['equal'];t+=[eq['sheets'],*eq['defined'],*vals(eq['exclusive']),*vals(eq['covered'])]
                else:t+=['']*7
                assert len(t)==len(cols)
                out.writerow(t)
    return stream.getvalue().encode('ascii')
if __name__=='__main__':
    assert __debug__
    x=table();p=D/'summary.csv'
    if sys.argv[1:]==['write']:
        with p.open('xb') as out:out.write(x)
    else:assert sys.argv[1:]==['verify']
    assert p.read_bytes()==x
    print(len(x.splitlines())-1,'aggregate rows')
