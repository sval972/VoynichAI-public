import copy,json
from tools import E999_io as io

def problem(folder,kind='positive'):
 io.local(folder).mkdir(parents=True,exist_ok=False);spec=copy.deepcopy(io.read(io.SOURCE));spec['raw_path']=folder+'/raw.json';value='https://ufal.mff.cuni.cz/muscima'
 if kind=='negative':value='No eligible literal returned.'
 if kind=='service':value=dict(isError=True,message='private '+value)
 envelope=dict(index=0,call_args=copy.deepcopy(spec['call']),started_utc='2026-10-22T01:00:00+00:00',finished_utc='2026-10-22T01:00:01+00:00',return_value=value,tool_raised=kind=='raised')
 if kind=='nonpass':envelope['index']=True
 io.write(spec['raw_path'],envelope)
 if kind=='refusal':spec['version']='WRONG_OWNED_VERSION'
 return spec

def inputs(folder,kind='positive'):
 s=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,s);io.write(config,dict(version='E999_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest

def fresh(config,stem,good=True,fault=''):
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E999.py','--owned',config]+([fault]if fault else[]);t=io.owned(command,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
