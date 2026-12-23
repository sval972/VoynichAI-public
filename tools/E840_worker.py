from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E840_io as io
def main():
 io.verify();mode,source,dest=sys.argv[1:];reg=io.read('data/metadata/E840_preregistration.json');assert source==reg['source_path'] and io.sha(source)==reg['source_sha256'] and dest==io.BASE+'/run/'+mode+'.json'
 if mode=='producer':from tools.E840_contract import inspect
 elif mode=='reference':from tools.E840_reference import inspect
 else:raise ValueError('mode')
 value=inspect(io.local(source));io.write(dest,dict(utc=io.now(),source_sha256=io.sha(source),value=value));print('metadata parser ended',mode,len(value['outline_rows']))
if __name__=='__main__':main()
