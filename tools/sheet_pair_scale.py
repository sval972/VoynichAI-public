"""Two invented engineering controls per strict layout. No reading outcomes."""
import sys,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_layouts as l


def main():
    sec=l.sections()
    for w in ('ZL','IT'):
        design=l.layout(w)
        n=sum(x['slots'] for x,h in design)
        for mode in ('repeat','link'):
            path=l.OUT/('engineering_'+w+'_'+mode+'.json')
            if path.exists():
                continue
            start=time.process_time()
            fake=l.overlay(w,design,l.invented(n,mode,24120001),sec)
            out=l.report(fake,'strict')
            summ=out['support']['all']
            truth=l.read('coverage',l.PIN)['strict'][w]['all']
            l.need(summ['n']==truth['pairs'] and summ['sheets']==truth['sheets'])
            summary=dict(layout=w,mode=mode,seed=24120001,inventory_pin=l.PIN,
                         support=summ,shifts=[out['fit'][i]['training_shifts'] for i in range(5)])
            with path.open('xb') as f:
                f.write((json.dumps(summary,sort_keys=True)+'\n').encode())
            print(w,mode,round(time.process_time()-start,2),summ['gain'],summ['net'],flush=True)


if __name__=='__main__':
    if sys.argv[1:]!=['synthetic'] or not __debug__:
        raise SystemExit(2)
    main()
