"""Final aggregate-only checkpoint. Does not access any word or generate a study case."""
import sys,math,csv,json
from pathlib import Path
from statistics import mean
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance_receipts as lock

def close(a,b):
    if a is not None or b is not None:
        assert abs(a-b)<1e-8,(a,b)

def check(d,near):
    by=d['by_sheet']
    assert len(by)==d['sheets']
    pairs=['earlier','later']
    for j,k in enumerate(pairs):
        group=[r[k] for r in by.values() if k in r]
        y=d['directions'][k]
        assert len(group)==y['sheets'] and sum(r['windows'] for r in group)==y['windows']
        for item in ['offers','hits']:
            assert [sum(r[item][i] for r in group) for i in range(2)]==y[item]
        for item in ['same','across','delta']:
            close(mean(r[item] for r in group),y[item])
        close(y['same']-y['across'],d['means'][j])
    for field in ['same','across','delta']:
        close(mean(d['directions'][k][field] for k in pairs),d['balanced'][field])
    assert d['windows']==sum(v['windows'] for v in d['directions'].values())
    z=d['token_pooled']
    for item in ['offers','hits']:
        assert z[item]==[sum(d['directions'][k][item][i] for k in pairs) for i in range(2)]
    close(z['delta'],1000*(z['hits'][0]/z['offers'][0]-z['hits'][1]/z['offers'][1]))
    close(d['means'][2],d['balanced']['delta'])
    for h,values in d['drop'].items():
        for j,k in enumerate(pairs):
            close(values[j],mean(r[k]['delta'] for x,r in by.items() if x!=h and k in r))
        close(mean(values[:2]),values[2])
    assert set(by)==set(d['drop']) and d['undefined']==0
    close(min(v[2] for v in d['drop'].values()),d['low'])
    close(max(v[2] for v in d['drop'].values()),d['high'])
    if not near:
        assert all(n==4000 and x<=y for n,x,y in d['ranges'])
        assert d['call']==(d['means'][2]>=1 and min(d['means'][:2])>0 and d['low']>0)

def main():
    lock.check()
    get=lock.q.fetch
    assert {p.stem for p in lock.q.p.OUT.glob('*.start')}==set(lock.q.ARMS)|{'geometry_draws','farmer','development'}
    inv=get('inventory')
    for w,x in get('development').items():
        for k,d in x.items():
            for metric in ['exact','unequal_one']:
                z=d[metric]
                check(z,metric!='exact')
                if k=='all':
                    for rank,t in z['directions'].items():
                        given=inv[w]['counts']['all-'+rank]
                        assert (t['windows'],t['sheets'])==(given['windows'],given['sheets'])
                else:
                    assert (z['windows'],z['sheets'])==(728,34)
            assert not d['exact']['call']
    for k in ('true','shift'):
        d=get('farmer')[k]
        for a in ['exact','unequal_one']:check(d[a],a!='exact')
        assert sum(d['widths'].values())==657
    for k,n in zip(('geometry_draws','drift','copy','reset'),(19,2,1,17)):
        z=get(k)
        assert len(z)==20 and sum(t['both'] for t in z)==n
        for case in z:
            assert case['both']==all(case[w]['call'] for w in lock.q.VIEWS)
            for w in lock.q.VIEWS:
                assert case[w]['windows']==inv[w]['counts']['all-both']['windows']
    root=lock.q.p.OUT.parent/'remote_word'
    def table(k):
        with (root/('accounting_'+k+'.csv')).open(encoding='utf8') as f:
            return list(csv.DictReader(f))
    cases,sheets,folds=map(table,('cases','sheets','folds'))
    assert (len(cases),len(sheets),len(folds))==(40,1800,200)
    for t in cases:
        name=t['case']
        a,w,i=name.split('-')
        assert a in ['shuffle','copy'] and w in ('IT','ZL') and int(i) in range(10)
        raw=json.loads((root/(name+'.json')).read_bytes())
        ss=[r for r in sheets if r['case']==name]
        ff=[r for r in folds if r['case']==name]
        assert len(ss)==45 and len(ff)==5
        for field,control in [('gain','base'),('net','disrupted')]:
            base=raw['bins']['all']
            rates={h:(v['added']-v[control])/v['n'] for h,v in base.items()}
            close(mean(rates.values()),float(t[field]))
            for r in ff:
                chosen=[rates[v['sheet']] for v in ss if r['fold']==v['fold']]
                close(sum(chosen)/45,float(r[field+'_contribution']))
    print('Verified original pins, 80 paired controls, two recipe layouts, two readings and common set, all omissions, 40 negative-control decompositions')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit(2)
    main()
