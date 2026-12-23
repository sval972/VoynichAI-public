"""E066 prepare truth-separated requests and execute bounded checkpointed workers."""
import sys,os,json,time,random,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
OUT=ROOT/'results/E066/v1';VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E066_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 prior=prior_checks();OUT.mkdir(parents=True);paths=list(reg['input_hashes'])+['data/metadata/E066_preregistration.json',reg['protocol'],'src/models/bag_key_search.py','tests/test_bag_key_search.py','tools/key_search_worker.py','tools/run_unknown_key_control.py']
 manifest=dict(status='preparing',created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),requests={},truth_files={},processes=[],main_holdout_used=False);dump(OUT/'manifest.json',manifest)
 fit=defaultdict(dict)
 for r in readgz('results/E063/v1/lexicons.jsonl.gz'):
  for c in r['candidates']:fit[r['view']][c['word']]=c['fit_count']
 source=readgz('results/E063/v1/occurrences.jsonl.gz');truth=[]
 for vi,v in enumerate(VIEWS):
  alphabet=sorted(set(''.join(fit[v])));index={ch:i for i,ch in enumerate(alphabet)};key=list(range(len(alphabet)));random.Random(66000+vi).shuffle(key);inverse={alphabet[p]:c for c,p in enumerate(key)};rows=[r for r in source if r['view']==v];assert len(rows)==12000 and all(set(r['target'])<=set(alphabet) for r in rows);bags=Counter();encrypted=[]
  for r in rows:
   ciphertext=''.join(chr(0xE000+inverse[ch]) for ch in r['target']);counts=tuple(sorted(Counter(ord(ch)-0xE000 for ch in ciphertext).items()));bags[counts]+=1;encrypted.append(dict(id=r['id'],ciphertext=ciphertext,target=r['target'],view=v,batch=r['batch'],book=r['book'],block=r['block'],token_id=r['token_id']))
  base=max(max(map(len,fit[v])),max(len(r['ciphertext']) for r in encrypted))+1;request=dict(view=v,view_index=vi,alphabet=alphabet,fit_words=[dict(word=w,count=c) for w,c in sorted(fit[v].items())],cipher_bags=[dict(counts=list(b),weight=n) for b,n in sorted(bags.items())],base=base,settings=dict(steps=5000,start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25));path=OUT/('request_'+v+'.json');dump(path,request);manifest['requests'][path.relative_to(ROOT).as_posix()]=sha(path);truth.append(dict(view=v,cipher_symbols=[chr(0xE000+i) for i in range(len(alphabet))],cipher_to_plain_indices=key,alphabet=alphabet));ep=OUT/('evaluation_'+v+'.jsonl.gz');savegz(ep,encrypted);manifest['truth_files'][ep.relative_to(ROOT).as_posix()]=sha(ep)
 dump(OUT/'evaluation_keys.json',truth);manifest['truth_files']['results/E066/v1/evaluation_keys.json']=sha(OUT/'evaluation_keys.json');manifest['status']='prepared';dump(OUT/'manifest.json',manifest);print(dict(status='prepared',requests=4,query_entries=48000),flush=True)
def execute():
 m=load(OUT/'manifest.json');assert m['status'] in ('prepared','running')
 for p,h in {**m['hashes'],**m['requests'],**m['truth_files']}.items():assert sha(p)==h,p
 for rec in m['processes']:
  assert rec.get('exit_code')==0 and sha(rec['output'])==rec['output_sha256']
 m['status']='running';dump(OUT/'manifest.json',m);env=os.environ.copy();temp=ROOT/'tmp/E066';temp.mkdir(exist_ok=True);env['TEMP']=env['TMP']=str(temp)
 for v in VIEWS:
  for start in range(4):
   name=v+'_'+str(start)
   if any(r['name']==name for r in m['processes']):continue
   output=OUT/('search_'+name+'.json.gz');stdout=OUT/(name+'.stdout.txt');stderr=OUT/(name+'.stderr.txt');assert not output.exists() and not stdout.exists() and not stderr.exists();command=[sys.executable,'-u',str(ROOT/'tools/key_search_worker.py'),str(OUT/('request_'+v+'.json')),str(output),str(start)];rec=dict(name=name,command=command,timeout_seconds=180,output=output.relative_to(ROOT).as_posix());m['processes'].append(rec);dump(OUT/'manifest.json',m);t=time.perf_counter()
   try:
    with stdout.open('wb') as so,stderr.open('wb') as se:p=subprocess.run(command,cwd=ROOT,env=env,stdout=so,stderr=se,timeout=180)
    rec['exit_code']=p.returncode;assert p.returncode==0,(name,stderr.read_text(encoding='utf-8'));rec['output_sha256']=sha(output)
   except Exception as e:
    rec['error']=repr(e);m['status']='failed';raise
   finally:rec['seconds']=time.perf_counter()-t;dump(OUT/'manifest.json',m)
   assert sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())<100_000_000;print(stdout.read_text(encoding='utf-8').strip(),flush=True)
 m['status']='search_complete';dump(OUT/'manifest.json',m);print('All sixteen starts completed.',flush=True)
if __name__=='__main__':
 assert len(sys.argv)==2 and sys.argv[1] in ('prepare','execute');(prepare if sys.argv[1]=='prepare' else execute)()
