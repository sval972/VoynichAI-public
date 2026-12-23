"""Python audit admission, not an OS sandbox or comprehensive security claim."""
from pathlib import Path
import os
def make_policy(allowed, output, runtime_root):
    allowed={Path(p).resolve() for p in allowed};output=Path(output).resolve()
    runtime_root=Path(runtime_root).resolve();denied=[];opened=[]
    def audit(event,args):
        if event=='open':
            raw=args[0]
            if not isinstance(raw,(str,bytes,os.PathLike)):
                denied.append(dict(event=event,kind='file_descriptor'));raise PermissionError('file descriptor open refused')
            p=Path(os.fsdecode(raw)).resolve();mode=args[1];flags=args[2]
            writing=bool((isinstance(mode,str) and any(c in mode for c in 'wax+')) or
                (isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)))
            ok=(p==output) if writing else (p in allowed or p.is_relative_to(runtime_root))
            if not ok:denied.append(dict(event=event,path=str(p),writing=writing));raise PermissionError('unadmitted file')
            if not writing and p in allowed:opened.append(p)
        elif event.startswith(('socket.','subprocess.','os.spawn')) or event in ['os.system','os.exec']:
            denied.append(dict(event=event));raise PermissionError('process/network refused')
    return audit,denied,opened
