"""Bounded Python-open observations; no universal OS/security or post-snapshot claim."""
from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1]
class Access:
 def __init__(self,read_paths):
  self.read_paths={str((R/p).resolve())for p in read_paths};self.opens=[];self.denied=[];self.descriptor_events=0
  self.runtime_roots=[Path(sys.base_prefix).resolve()/'Lib'];self.base=(R/'results/E955/v1').resolve()
  self.forbidden=[(R/p).resolve()for p in ['data/raw','data/processed','data/images','literature/raw']]
 def hook(self,event,args):
  if event in ['subprocess.Popen','os.system','socket.connect']:
   self.denied.append(dict(event=event,path=None));raise PermissionError('E955 scientific actor external action refused')
  if event!='open':return
  name,mode,flags=args
  if type(name)is int:self.descriptor_events+=1;return
  p=Path(os.fsdecode(name)).resolve();w=type(mode)is str and any(c in mode for c in 'wax+')or type(flags)is int and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT))
  denied=any(p.is_relative_to(x)for x in self.forbidden)
  allowed=not denied and(p.is_relative_to(self.base)or not w and(str(p)in self.read_paths or any(p.is_relative_to(x)for x in self.runtime_roots)))
  row=dict(path=str(p),write=bool(w))
  if not allowed:self.denied.append(row);raise PermissionError('E955 scientific actor path outside explicit code/metadata/owned scope')
  self.opens.append(row)
 def install(self):sys.addaudithook(self.hook)
 def snapshot(self):return dict(observed_open_events=self.opens.copy(),denied=self.denied.copy(),descriptor_open_events=self.descriptor_events,snapshot_before_output_write=True,pre_hook_integrity_reads_not_traced_by_hook=True,Python_open_events_not_universal_OS_or_library_trace=True)
