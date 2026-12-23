from pathlib import Path
import sys,os,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E843_io as io
def main():
 io.verify();mode,out=sys.argv[1:];assert mode in ['producer','reference'] and out==io.BASE+'/run/'+mode;reg=io.read('data/metadata/E843_preregistration.json');io.local(out).mkdir(exist_ok=False)
 io.write(out+'/start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,registration_sha256=io.sha('data/metadata/E843_preregistration.json')))
 if mode=='producer':from tools.E843_contract import cell as calculate
 else:from tools.E843_reference import cell_bounds as calculate
 rows=[];files=[]
 for m in reg['alphabet_sizes']:
  for n in reg['stream_lengths']:
   j=len(rows);params=dict(m=m,r=reg['run_length'],n=n);io.write(out+f'/intent_{j:03}.json',dict(utc=io.now(),ordinal=j,parameters=params))
   value=calculate(**params);p=out+f'/cell_{j:03}.json';io.write(p,dict(utc=io.now(),ordinal=j,parameters=params,value=value));rows.append(value);files.append(dict(path=p,sha256=io.sha(p)))
 io.write(out+'/complete.json',dict(utc=io.now(),registration_sha256=io.sha('data/metadata/E843_preregistration.json'),mode=mode,rows=rows,cell_files=files,all_registered_cells_complete=True));print(json.dumps(dict(mode=mode,completed_cells=len(rows))))
if __name__=='__main__':main()
