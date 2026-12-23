from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E842_io as io
def main():
 io.verify();mode,dest=sys.argv[1:];assert dest==io.BASE+'/run/'+mode+'.json';reg=io.read('data/metadata/E842_preregistration.json')
 if mode=='producer':from tools.E842_contract import analyze
 elif mode=='reference':from tools.E842_reference import analyze
 else:raise ValueError('mode')
 rows=analyze(io.R,reg);io.write(dest,dict(utc=io.now(),registration_sha256=io.sha('data/metadata/E842_preregistration.json'),rows=rows));print('annotation parser ended',mode,len(rows))
if __name__=='__main__':main()
