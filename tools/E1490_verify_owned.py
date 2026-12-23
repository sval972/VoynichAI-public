"""Enforce E1490's original strict tolerance on its newly owned outputs only."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1490 as study

def verify():
    producer=study.base.readgz(study.OUT+'/producer.json.gz')
    auditor=study.base.readgz(study.OUT+'/auditor.json.gz')
    maximum=[0.,''];numbers=[0]
    def compare(x,y,path='root'):
        if isinstance(x,dict):
            assert isinstance(y,dict) and x.keys()==y.keys()
            for key in x:compare(x[key],y[key],path+'.'+str(key))
        elif isinstance(x,list):
            assert isinstance(y,list) and len(x)==len(y)
            for j,(u,v) in enumerate(zip(x,y,strict=True)):compare(u,v,path+f'[{j}]')
        elif isinstance(x,float):
            delta=abs(x-y);numbers[0]+=1
            if delta>maximum[0]:maximum[:]=[delta,path]
            assert delta<=1e-10,(path,x,y)
        else:assert x==y,(path,x,y)
    compare(producer,auditor)
    recorded=study.base.load(study.OUT+'/strict_protocol_audit.json')
    assert recorded['maximum_absolute_difference']==maximum[0]
    assert recorded['maximum_path']==maximum[1] and recorded['floats_compared']==numbers[0]
    assert all(study.base.sha(p)==h for p,h in recorded['inputs'].items())
    return dict(maximum_absolute_difference=maximum[0],floats_compared=numbers[0],native_reads=0)

if __name__=='__main__':print(verify())
