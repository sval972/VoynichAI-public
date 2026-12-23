"""Read-only replay of feasibility arithmetic, never an evaluation or observer dispatch."""
import subprocess,sys,hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def run():
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and BASE==Path.cwd().resolve()):raise RuntimeError
    for item in ['check_development_groups_20261220','ink_stock test','ink_packs verify','ink_audit',
                 'ink_exposure check','ink_catalogue check','ink_sign verify','ink_fixed verify','ink_risk verify',
                 'ink_editor','pen_checks','pen_verify check','pen_detail check','pen_packet verify']:
        k,*args=item.split()
        subprocess.run([sys.executable,'-I','-B',str(BASE/'tools'/(k+'.py')),*args],
                       stdout=subprocess.DEVNULL,check=True,timeout=180)
        print(item,flush=True)
    p=BASE/'reports/pen'
    for k,v in json.loads((p/'bindings.json').read_bytes()).items():
        assert hashlib.sha256((BASE/k).read_bytes()).hexdigest()==v,k
    q=json.loads((p/'summary.json').read_bytes())
    assert all(not a['clean']['location_pass'] and not a['touch']['order_pass'] for a in q['instruments'].values())
    print('All checks passed. Both methods missed the engineering gate. No release.')
if __name__=='__main__':run()
