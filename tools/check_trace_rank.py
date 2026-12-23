"""Entirely invented sufficient records. Run under python -I -B -S."""
from pathlib import Path
from copy import deepcopy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trace_rank import measure,report
from trace_verify import verify

def site(h,line,keep,gap,wordgap=0,cls='within',offset=1):
    face='page'+str(h)
    return dict(face=face,sheet='sheet'+str(h),split='train',line=face+'.'+str(line),offset=offset,
        kept=keep,reason='usable',cls=cls,pic='p',trust=['auto','auto'],
        ends=[20,20+gap,25,25+wordgap if cls=='between' else 3])

def reject(f,*args):
    try:f(*args)
    except ValueError:return
    raise AssertionError('failed to refuse')

def confirm(rows,n,m):
    inv=dict(reasons={'usable':dict(kept=len(rows)//2,omitted=len(rows)//2)},
        strata={'class':{'within':n*m},'trust':{'auto/auto/auto/auto':n*m},'split':{'train':n*m}},
        comparisons=dict(eligible=n*m),by_sheet={'sheet'+str(h):dict(eligible=m) for h in range(n)})
    out=report(rows)
    assert verify(rows,out,inv)['passed']==out['passed']
    broken=deepcopy(out)
    broken['ranges'][1][0]=-1
    reject(verify,rows,broken,inv)
    return out

def main():
    assert __debug__
    w=[dict(word=str(i+1),word_id=str(i),image='p',reading=s,box_x0=x,box_x1=y)
       for i,(s,x,y) in enumerate([('ab c',1,10),('d',9,18)])]
    z=[dict(letter=i,eva=t,image='p',trust='auto',x0=a,x1=b)
       for i,t,a,b in [(1,'ab',2,6),(2,'c',5,9),(1,'d',9,16)]]
    proj={p:('usable',c,'p',('auto','auto')) for p,c in [(2,'within'),(3,'between')]}
    d={'0':z[:2],'1':z[2:]}
    assert measure(proj,w,d,'p')=={2:[6,5,10,1],3:[9,9,10,9]}
    reject(measure,{1:proj[2]},w,d,'p')
    reject(measure,proj,w,d,'wrong')
    # Every true strip has identical ink, with ten identical touching columns.
    # A placement template inherited by both editors drops two columns when marked.
    truth=[1]*10
    data=[]
    for h in range(3):
        for i in range(4):
            template=i%2
            assigned_right=5+2*template
            assert sum(truth)==10 and all(truth[5:assigned_right])
            data.append(site(h,i,template,assigned_right-5))
    out=confirm(data,3,4)
    assert out['passed'] and out['stats']['all']['credits']==[1,.5,.5]
    reverse=report([dict(x,kept=1-x['kept']) for x in data])
    assert reverse['stats']['all']['credits']==[0,.5,-.5] and not reverse['passed']
    reject(report,data+[data[0]])
    # One hard pair and one tie among two other sheets. Reuse the first row ten times.
    a=[site(0,1,1,-1)]+[site(0,i,0,-2) for i in range(2,12)]
    a+=[site(1,1,1,0,1,'between'),site(1,2,0,0,0,'between'),site(2,1,1,0),site(2,2,0,1)]
    a+=[site(2,2,1,5,offset=2)]  # no extra pair on the same line
    q=report(a)
    assert q['stats']['all']==dict(pairs=12,sheets=3,ties=[1,11],credits=[.5,2/3,-1/6])
    assert not q['passed'] and q['omissions']['sheet0'][0]==.25
    # Observing only the easy sites hides 12 errors per sheet on the same class.
    all_rows=data+[site(h,i,i%2,-2 if i%2 else 4) for h in range(3) for i in range(4,8)]
    wide=report(all_rows)
    assert wide['stats']['all']['credits'][0]==.25 and not wide['passed']
    # Exactly 13 of 20 and 12 of 20 wins per sheet, no ties.
    boundary=[]
    for h in range(2):
        boundary.append(site(h,'x',1,0,0,'between'))
        boundary.extend(site(h,i,0,-1 if i<13 else 1,-1 if i<12 else 1,'between') for i in range(20))
    assert report(boundary)['passed']
    print('PASS signed, tied, reversed, dominant, missing, shared, exact thresholds, duplicate, audit and artifact cases')
    print('Same ink, template placement only:',out['stats']['all'],out['gates'])
    print('Missing hard cases restored:',wide['stats']['all'])
if __name__=='__main__':main()
