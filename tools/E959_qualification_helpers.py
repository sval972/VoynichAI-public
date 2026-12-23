from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
def hand_cases():
 base=dict(scores=[0,4,0,2],L=8,U=15,min_len=1,max_len=4)
 return [base,{**base,'min_len':2},{**base,'U':8},{**base,'L':15},{**base,'L':10,'min_len':3},{**base,'scores':[0,0,0,0]}]
def hand_expected():
 return [dict(status='PARTIALLY_DEFINED',admissible_count=8,defined_count=7,undefined_count=1,minimum=dict(ratio=[-10,3],mask=13),maximum=dict(ratio=[3,1],mask=10),robust_sign=None),dict(status='DEFINED',admissible_count=2,defined_count=2,undefined_count=0,minimum=dict(ratio=[2,3],mask=8),maximum=dict(ratio=[3,1],mask=10),robust_sign='POSITIVE'),dict(status='DEFINED',admissible_count=1,defined_count=1,undefined_count=0,minimum=dict(ratio=[2,3],mask=8),maximum=dict(ratio=[2,3],mask=8),robust_sign='POSITIVE'),dict(status='UNDEFINED_ONLY',admissible_count=1,defined_count=0,undefined_count=1,minimum=None,maximum=None,robust_sign=None),dict(status='INFEASIBLE',admissible_count=0,defined_count=0,undefined_count=0,minimum=None,maximum=None,robust_sign=None),dict(status='PARTIALLY_DEFINED',admissible_count=8,defined_count=7,undefined_count=1,minimum=dict(ratio=[0,1],mask=8),maximum=dict(ratio=[0,1],mask=8),robust_sign=None)]
def spec(kind='positive'):
 if kind=='refusal':return dict(version='BAD')
 cs=hand_cases()if kind!='undefined'else[hand_cases()[3]]
 return dict(version='E959_FIXTURES_V1',cases=cs,expected_questions=len(cs)+(kind=='negative'),expected_reference_mask_visits=8*len(cs))
def inputs(stem,kind='positive'):
 io.local(stem).mkdir(parents=True,exist_ok=False);source=stem+'/source.json';config=stem+'/config.json';out=stem+'/run';dest=stem+'/final.json';io.write(source,spec(kind));io.write(config,dict(version='E959_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return source,config,out,dest
def fresh(script,args,stem,success=True):
 t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/'+script,*args],stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0 if success else t['returncode']!=0);return t
