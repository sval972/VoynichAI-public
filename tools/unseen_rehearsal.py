"""Five invented folds with flipped labels and gaps. No source imports used for data."""
import sys,time,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unseen_frame as f,unseen_run as r,unseen_verify as v
from dataclasses import replace
def trial():
    rows=[]
    for fold in range(5):
        def make(i,x):
            h=f'q{fold+1}-1'
            return f.src.Line('IT',f'p{fold}','g','train',h,fold,'1',None,None,i,f'p{fold}.{i}','P0','strict',x)
        row=[('all','aaa','bxa'),('all','aca','bza'),('all','aaa','bya'),('all','aca','bwa'),
            ('ccc','ada','bya'),('ddd','aea','bwa'),('ccc','ada','bxa'),('ddd','aea','bza')]
        # Supply fold-specific unseen clues via bridge words.
        row[0]=('all','aaa',f'x{fold}x')
        row[1]=('all','aca',f'x{fold}y')
        for j in range(5):
            row.extend([('ccc','ada',f'x{j}x'),('ddd','aea',f'x{j}y')])
        rows.extend(make(i,x) for i,x in enumerate(row))
        rows.append(replace(make(20,('aaa',None,'aca')),rule='uncertain'))
    s,com=f.panel(rows,'local')
    assert s['summary']['questions']>=5
    r.started=time.monotonic()
    with tempfile.TemporaryDirectory(dir=f.P) as t:
        path=Path(t)
        r.process('toy','IT','local',rows,s,path)
        data,m=r.records(path,'IT','local',s)
        o=r.summarize(data,m,com,'demo')
        (path/'IT-local.json').write_bytes(f.encode(o))
        common={str(z[0]) for z in json.loads(f.encode(s))['positions']}
        v.verify(json.loads(f.encode(s)),path,'IT-local',common)
        print('verified',len(data))
    C,_,questions,_=f.admit(rows,'local',0)
    flipped=[replace(x,slots=(x.slots[0],('aca' if x.order==0 else 'aaa'),x.slots[-1]))
             if x.fold==0 and x.order in (0,1) else x for x in rows]
    C2,_,swapped,_=f.admit(flipped,'local',0)
    assert C2==C
    first=next(t for t in questions if t[0][0][0]=='p0.0' and t[0][1][0]=='p0.1')
    assert (first[0],first[1],not first[2]) in swapped
    print('PASS assessment label reversal and fit isolation')
if __name__=='__main__':
    assert __debug__
    trial()
