"""Rebuild the output arithmetic from the immutable roster and complete receipt."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import binding
from independent import load,audit,close,need

def spread(xs,t):
    a=math.fsum(xs)/len(xs)
    close(a,t['average'])
    close(t['population_sd'],math.sqrt(math.fsum((x-a)**2 for x in xs)/len(xs)))
    close(min(xs),t['low'])
    close(max(xs),t['high'])
    m=len(xs)//2
    close(sum(sorted(xs)[m-1:m+1])/2,t['median'])

def check(out,order,r):
    result=load((out/'complete.json').read_bytes())
    t=load((out/'tables.json').read_bytes())
    alignment=load((out/'alignment.json').read_bytes())
    rec=[(r[p]['leaf'],p[-1],r[p]['sheet'],r[p]['quire'],r[p]['height']) for p in order]
    summary=audit(result,rec)
    need(t['joint']==result['joint'] and set(t['blocks'])=={'IT','ZL'})
    bad={r[p]['sheet'] for p in order if r[p]['flag']}
    fractions=[]
    for p,a,pair,line in zip(order,t['files'],result['images'],alignment,strict=True):
        n,d=pair
        need(line==[p,r[p]['digest'],pair])
        need(a==dict(face=p,count=n,total=d,share=n/d,old_failure=r[p]['flag'],sheet=r[p]['sheet'],affected=r[p]['sheet'] in bad))
        fractions.append(n/d)
    for role,start,step in [('all',0,1),('recto',0,2),('verso',1,2)]:
        m=max(fractions[start::step])
        need(t['maximum'][role]==dict(share=m,faces=[order[k] for k in range(start,len(order),step) if fractions[k]==m]))
    spread(fractions,t['share_spread'])
    spread(result['y'],t['spread'])
    for k,(a,y) in enumerate(zip(t['contrasts'],result['y'],strict=True)):
        p,v=order[2*k:2*k+2]
        need(a==dict(leaf=r[p]['leaf'],sheet=r[p]['sheet'],quire=r[p]['quire'],recto=p,verso=v,y=y,
                     affected=r[p]['sheet'] in bad,old_failures=[i for i in (p,v) if r[i]['flag']]))
    for w,z in result['result'].items():
        blocks=t['blocks'][w]
        need(t['view_calls'][w]==z['hit'])
        need(set(blocks)=={'main','quire'}|{'drop-'+s for s in z['omit']})
        for key,a in blocks.items():
            skip=key[5:] if key.startswith('drop-') else None
            x=z['omit'][skip] if skip else z[key]
            need(a['losses']==[x['base'],x['full']] and a['gain']==x['reduction'])
            need(a['ties']==x['ties'] and a['correct']==x['correct'])
            need(a['omitted']==skip and a['omitted_affected']==(skip in bad))
            if skip and None not in (a['gain'],z['main']['reduction']):
                close(a['deletion_minus_main'],x['reduction']-z['main']['reduction'])
            else:need(a['deletion_minus_main'] is None)
            keep=[k for k in range(len(order)//2) if r[order[k*2]]['sheet']!=skip]
            need(a['leaves']==len(keep) and a['sheets']==len(z['omit'])-int(skip is not None))
            for k,b,pred in zip(keep,a['rows'],x['pred'],strict=True):
                _,_,h,q,_=rec[2*k]
                need(b['leaf']==rec[2*k][0] and b['sheet']==h and b['quire']==q and b['affected']==(h in bad))
                need(b['prediction']==pred)
                for val,e,sq in zip(pred,b['residual'],b['squared'],strict=True):
                    close(e,val-result['y'][k])
                    close(sq,e*e)
    return summary

if __name__=='__main__':
    binding.credentials()
    print(check(binding.DEST,*binding.index()))
