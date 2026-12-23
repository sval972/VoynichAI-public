from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E975_io as io
def problem():return dict(version='E975_OWNED_REDIRECT_V1',clients=['E969','E973'],methods=['GET','HEAD'],redirect_codes=[301,302,303,307,308],policies=['deny','follow-control'],variant='frozen')
def inputs(stem,kind='positive'):
 io.local(stem).mkdir(parents=True,exist_ok=False);v=problem()
 if kind=='negative':v['variant']='allowing-canary'
 if kind=='refusal':v['extra']=True
 if kind=='narrow':v['clients']=['E973'];v['methods']=['GET'];v['redirect_codes']=[302]
 source=stem+'/source.json';io.write(source,v);c=stem+'/config.json';out=stem+'/run';dest=stem+'/final.json';io.write(c,dict(version='E975_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return c,source,out,dest
def fresh(config,stem,expected=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E975.py','--owned',config]+([fault]if fault else[]);t=io.owned(cmd,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)is expected;return t
