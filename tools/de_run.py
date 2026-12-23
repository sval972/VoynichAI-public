"""Guarded role release only."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import de_score as s,de_audit as audit
from de_score import f
def main():
    f.safe();f.check('pins');f.check('lock')
    B=f.get('mask')
    task=sys.argv[1]
    if task=='controls':
        f.start(task);C=f.read('reference');f.put('reference',C)
        for w in f.W:
            t=time.monotonic()
            z=s.controls(B,C[w],w)
            f.put('control_'+w,z)
            print(w,round(time.monotonic()-t,1),flush=True)
    elif task=='target':
        g=f.get('gates')
        assert g['allowed'] and g==audit.gates()
        f.start(task)
        C=f.read('target',g['allowed']);f.put('positions',C)
        for w in f.W:
            z=s.target(B,f.get('reference')[w],C[w],w,g['allowed'])
            f.put('result_'+w,z)
            print(w,'complete')
    else:raise ValueError
if __name__=='__main__':main()
