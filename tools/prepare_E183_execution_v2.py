from pathlib import Path
root=Path.cwd()
p=Path('tools/run_E183_recurrent_precision.py');s=p.read_text(encoding='utf-8-sig');s=s.replace("O=Path('results/E183/v1');", "O=Path('results/E183/v2');")
s=s.replace("rows,P=frozen_inputs();", "amendment=load('data/metadata/E183_execution_v2.json')\nfor p,h in amendment['frozen_files'].items():assert sha(p)==h,p\nprefix=load('data/metadata/E183_preserved_prefix_v1.json')\nfor p,h in prefix['all_partial_files'].items():assert sha(p)==h,p\nrows,P=frozen_inputs();")
old="X=row['X'][kind];vector,vc=forward_bidirectional32(X,P[arm]);scalar,sc=scalar_forward(X,P[arm]);delta=np.abs(vector-scalar);d=float(delta.max());index=len(records);path=O/'matrices'/f'{index:04d}.npz';native_verified_npz(path,dict(vector=vector,scalar=scalar,vector_hf=vc[1],vector_hb=vc[2],scalar_hf=sc[1],scalar_hb=sc[2]));a=greedy_labels(vector);"
new="""X=row['X'][kind];index=len(records)
  if index<prefix['complete_matrices']:
   path=Path('results/E183/v1/matrices')/f'{index:04d}.npz'
   with np.load(path) as F:vector=F['vector'].copy();scalar=F['scalar'].copy();vc=(None,F['vector_hf'].copy(),F['vector_hb'].copy());sc=(None,F['scalar_hf'].copy(),F['scalar_hb'].copy())
  else:
   vector,vc=forward_bidirectional32(X,P[arm]);scalar,sc=scalar_forward(X,P[arm]);path=O/'matrices'/f'{index:04d}.npz';native_verified_npz(path,dict(vector=vector,scalar=scalar,vector_hf=vc[1],vector_hb=vc[2],scalar_hf=sc[1],scalar_hb=sc[2]))
  assert vector.shape==(len(X),32);delta=np.abs(vector-scalar);d=float(delta.max());a=greedy_labels(vector);"""
assert old in s;s=s.replace(old,new);dest=Path('tools/run_E183_recurrent_precision_v2.py');assert not dest.exists();dest.write_text(s,encoding='utf-8')
s=Path('tools/verify_E183_recurrent_precision.py').read_text(encoding='utf-8-sig').replace("O=Path('results/E183/v1');", "O=Path('results/E183/v2');")
s=s.replace("q=subprocess.run", "amendment=load('data/metadata/E183_execution_v2.json')\nfor p,h in amendment['frozen_files'].items():assert sha(p)==h,p\nprefix=load('data/metadata/E183_preserved_prefix_v1.json')\nfor p,h in prefix['all_partial_files'].items():assert sha(p)==h,p\nq=subprocess.run",1)
s=s.replace("z=manifest[n];assert", "z=manifest[n];assert z['path']==str((Path('results/E183/v1/matrices') if n<968 else O/'matrices')/f'{n:04d}.npz').replace('\\\\','/');assert")
dest=Path('tools/verify_E183_recurrent_precision_v2.py');assert not dest.exists();dest.write_text(s,encoding='utf-8')
