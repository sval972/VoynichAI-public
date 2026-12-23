"""Post-result reconciliation of existing additive log scores, no new forecasts."""
from pathlib import Path
from fractions import Fraction as F
import sys,json,math

def run():
    root=Path(__file__).resolve().parents[1]/'reports/remote_word'
    for w in ['IT','ZL']:
        case=json.loads((root/('development-'+w+'.json')).read_bytes(),parse_float=F)
        b=case['bins']
        avg=F(0)
        parts=[F(0)]*3
        counts=[0]*3
        positive=0
        for h,v in b['all'].items():
            def amount(label):
                t=b[label].get(h,{})
                return t.get('added',0)-t.get('base',0),t.get('n',0)
            repeat,n=amount('seen')
            first,k=amount('first')
            distant,l=amount('distant')
            assert k>=l and k+n==v['n'] and abs(amount('all')[0]-first-repeat)<F(1,10**7)
            positive+=int(amount('all')[0]>0)
            avg+=amount('all')[0]/v['n']
            for j,(z,q) in enumerate(((repeat,n),(first-distant,k-l),(distant,l))):
                parts[j]+=z/v['n']
                counts[j]+=q
        m=len(b['all'])
        assert abs(sum(parts)-avg)<F(1,10**7)
        for h,x in case['drop'].items():
            left=avg-(b['all'][h]['added']-b['all'][h]['base'])/b['all'][h]['n']
            assert abs(left/(m-1)-x)<F(1,10**9)
        print(w,positive,counts,[round(float(z/m),8) for z in parts],
              float(min(case['drop'].values())),float(max(case['drop'].values())),
              round(math.expm1(math.log(2)*float(avg/m))*100,6))
        for arm in ['topic','shuffle','copy']:
            results=[json.loads((root/f'{arm}-{w}-{i}.json').read_bytes()) for i in range(10)]
            print(arm,[(round(min(a),5),round(max(a),5)) for a in
                       [[r['summary']['all'][term] for r in results] for term in ('gain','net')]])
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==[]
    run()
