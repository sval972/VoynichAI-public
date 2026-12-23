from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E844_io as io,E844_contract as p,E844_reference as q

def main():
 mode,regpath,out=sys.argv[1:];reg=io.read(regpath);io.local(out).mkdir(exist_ok=False)
 io.write(out+'/start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,registration_sha256=io.sha(regpath)))
 if reg.get('SYNTHETIC'):
  samples=reg['samples'];assert all(x['view'].startswith('SYNTHETIC') for x in samples)
 else:samples=(p if mode=='producer' else q).actual_selection(reg)
 rows=[dict(sample=s,summary=(p if mode=='producer' else q).analyze(s,reg['run_length'])) for s in samples]
 io.write(out+'/complete.json',dict(utc=io.now(),mode=mode,registration_sha256=io.sha(regpath),rows=rows,all_views_complete=True,SYNTHETIC=bool(reg.get('SYNTHETIC'))));print('complete '+mode)
if __name__=='__main__':main()
