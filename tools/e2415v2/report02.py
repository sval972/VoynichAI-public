"""Fixed unselected tables. Flags first encountered after predictions and decisions."""
from statistics import mean,pstdev,median
from environ02 import require
def report(obj,order,roster):
    bad={roster[p]['sheet'] for p in order if roster[p]['flag']}
    require(len(bad)==8 and sum(roster[p]['flag'] for p in order)==11)
    file_rows=[]
    for p,(n,d) in zip(order,obj['images'],strict=True):
        a=roster[p]
        file_rows.append(dict(face=p,count=n,total=d,share=n/d,old_failure=a['flag'],sheet=a['sheet'],affected=a['sheet'] in bad))
    contrast=[]
    for p,v,y in zip(order[::2],order[1::2],obj['y'],strict=True):
        a=roster[p]
        contrast.append(dict(leaf=a['leaf'],sheet=a['sheet'],quire=a['quire'],recto=p,verso=v,y=y,
                             affected=a['sheet'] in bad,old_failures=[t for t in [p,v] if roster[t]['flag']]))
    def extremes(seq):
        return dict(low=min(seq),high=max(seq),average=mean(seq),median=median(seq),population_sd=pstdev(seq))
    maxima={}
    for role,files in zip(('all','recto','verso'),(file_rows,file_rows[::2],file_rows[1::2])):
        top=max(x['share'] for x in files)
        maxima[role]=dict(share=top,faces=[x['face'] for x in files if x['share']==top])
    blocks={}
    for w,r in obj['result'].items():
        blocks[w]={}
        for label,skip,z in [('main',None,r['main']),('quire',None,r['quire']),*[
                ('drop-'+s,s,k) for s,k in sorted(r['omit'].items())]]:
            rows=[]
            for x,pred in zip([x for x in contrast if x['sheet']!=skip],z['pred'],strict=True):
                y=x['y']
                rows.append(dict(leaf=x['leaf'],sheet=x['sheet'],quire=x['quire'],affected=x['affected'],
                                prediction=pred,residual=[p-y for p in pred],squared=[(p-y)**2 for p in pred]))
            gain=z['reduction']
            ref=r['main']['reduction']
            blocks[w][label]=dict(losses=[z['base'],z['full']],gain=gain,correct=z['correct'],ties=z['ties'],
                               leaves=len(rows),sheets=len({u['sheet'] for u in rows}),rows=rows,
                               omitted=skip,omitted_affected=skip in bad,
                               deletion_minus_main=gain-ref if skip and gain is not None and ref is not None else None)
    return dict(files=file_rows,maximum=maxima,contrasts=contrast,spread=extremes(obj['y']),
                share_spread=extremes([x['share'] for x in file_rows]),blocks=blocks,joint=obj['joint'],
                view_calls={w:r['hit'] for w,r in obj['result'].items()})
