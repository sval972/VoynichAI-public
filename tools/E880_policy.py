from tools.E877_policy import Policy as BasePolicy,redirect,CACHE_VARIABLES
from tools.E880_observe import DEFAULT,observe
PROCESS={'subprocess.Popen','os.system','os.posix_spawn','os.spawn','os.exec'}
class ProcessObservationCap(BaseException):pass
class Policy(BasePolicy):
 def __init__(self,*args,limits=None,**kwargs):
  super().__init__(*args,**kwargs);self.limits=DEFAULT if limits is None else limits;self.process_observations=[];self.process_observation_overflow_count=0;self.current_stage='INITIAL'
 def deny(self,event,kind,path=None):
  self.denied.append(dict(event=event,kind=kind,path=None if path is None else str(path)));raise PermissionError('E880 audit denied '+kind+': '+event)
 def audit(self,event,args):
  if event in PROCESS:
   if len(self.process_observations)>=self.limits['process_event_cap']:
    self.process_observation_overflow_count+=1;self.denied.append(dict(event=event,kind='UNOWNED_PROCESS_EVENT_CAP',path=None));raise ProcessObservationCap('E880 process observation cap; all attempts denied')
   value=observe(event,args,self.current_stage,len(self.process_observations),len(self.denied),self.limits);self.process_observations.append(value);self.deny(event,'UNOWNED_PROCESS')
  return super().audit(event,args)
