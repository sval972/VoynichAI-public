from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E971_io as io
def problem(N=2,M=2,repeat=2):return dict(version='E971_NAMESPACE_PROBLEM_V1',namespaces=list('ABCD')[:N],keys=['k'+str(i)for i in range(M)],repetitions=repeat,assignments=[dict(namespace=n,key=k,entity_id=i*M+j)for i,n in enumerate(list('ABCD')[:N])for j,k in enumerate(['k'+str(i)for i in range(M)])])
def inputs(stem,kind='positive'):
 io.local(stem).mkdir(parents=True,exist_ok=False);v=problem(1)if kind=='negative'else problem(2,1,1)if kind=='edge'else problem()
 if kind=='refusal':v['extra']=True
 source=stem+'/source.json';io.write(source,v);c=stem+'/config.json';out=stem+'/run';dest=stem+'/final.json';io.write(c,dict(version='E971_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return c,source,out,dest
def fresh(config,stem,expected=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E971.py','--owned',config]+([fault]if fault else[]);t=io.owned(cmd,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)is expected;return t
