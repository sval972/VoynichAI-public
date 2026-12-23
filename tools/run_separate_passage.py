"""E071 isolated preparation, fixed-worker execution and score-only key freeze."""
import sys,os,json,time,random,subprocess,gzip
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.separate_passage import VIEWS,LANGS,select
OUT=ROOT/'results/E071/v1'
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E071_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 OUT.mkdir(parents=True);m=dict(status='preparing',created_utc=datetime.now(timezone.utc).isoformat(),hashes={**reg['input_hashes'],**{p:sha(p) for p in ['tools/run_separate_passage.py','src/statistics/separate_passage.py','data/metadata/E071_preregistration.json',reg['protocol']]}},requests={},truth_files={},processes=[],main_holdout_used=False);dump(OUT/'manifest.json',m)
 fit=defaultdict(dict)
 for r in readgz('results/E063/v1/lexicons.jsonl.gz'):
  for c in r['candidates']:fit[r['view']][c['word']]=c['fit_count']
 old={v:set() for v in VIEWS}
 for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
  for r in readgz(path):
   if r['view'] in old:
    for b in r['blocks']:old[r['view']].update(b['token_ids'])
 keys=[]
 for vi,v in enumerate(VIEWS):
  alphabet=sorted(set(''.join(fit[v])));truth=list(range(len(alphabet)));random.Random(71000+vi).shuffle(truth);inverse={alphabet[j]:chr(0xE000+i) for i,j in enumerate(truth)};rows=select(readgz(f'results/E055/v1/{LANGS[v]}_LEV_tokens.jsonl.gz'),v,4000,7000);assert not old[v].intersection(r['token_id'] for r in rows);assert all(set(r['target'])<=set(alphabet) for r in rows);bags=Counter()
  for r in rows:
   r.update(view=v,book='LEV',block=r['position']//500,ciphertext=''.join(inverse[c] for c in r['target']));bags[tuple(sorted(Counter(ord(c)-0xE000 for c in r['ciphertext']).items()))]+=1
  base=max(max(map(len,fit[v])),max(len(r['target']) for r in rows))+1;req=dict(view=v,view_index=vi,alphabet=alphabet,fit_words=[dict(word=w,count=n) for w,n in sorted(fit[v].items())],cipher_bags=[dict(counts=list(b),weight=n) for b,n in sorted(bags.items())],base=base,settings=dict(steps=5000,start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25));rp=OUT/f'request_{v}.json';dump(rp,req);m['requests'][rp.relative_to(ROOT).as_posix()]=sha(rp);ep=OUT/f'estimation_{v}.jsonl.gz';savegz(ep,rows);m['truth_files'][ep.relative_to(ROOT).as_posix()]=sha(ep);keys.append(dict(view=v,alphabet=alphabet,cipher_to_plain_indices=truth))
 dump(OUT/'evaluation_keys.json',keys);m['truth_files']['results/E071/v1/evaluation_keys.json']=sha(OUT/'evaluation_keys.json');m['status']='prepared';dump(OUT/'manifest.json',m);print('Prepared12000 key-estimation tokens; evaluation token files not read.',flush=True)
def execute():
 m=load(OUT/'manifest.json');assert m['status'] in ('prepared','running')
 for p,h in {**m['hashes'],**m['requests'],**m['truth_files']}.items():assert sha(p)==h,p
 for rec in m['processes']:
  assert rec.get('exit_code')==0 and sha(rec['output'])==rec['output_sha256']
 m['status']='running';dump(OUT/'manifest.json',m);env=os.environ.copy();temp=ROOT/'tmp/E071';temp.mkdir(exist_ok=True);env['TEMP']=env['TMP']=str(temp)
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
def freeze():
 m=load(OUT/'manifest.json');assert m['status']=='search_complete' and not (OUT/'selected_keys.json').exists();rows=[]
 for v in VIEWS:
  rr=[json.loads(gzip.decompress((OUT/f'search_{v}_{s}.json.gz').read_bytes())) for s in range(4)];best=min(rr,key=lambda r:(-r['final_score'],r['start']));p=OUT/f"search_{v}_{best['start']}.json.gz";rows.append(dict(view=v,start=best['start'],estimation_hits=best['final_score'],key=best['final_key'],output=p.relative_to(ROOT).as_posix(),sha256=sha(p)))
 dump(OUT/'selected_keys.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),selection_rule='max_estimation_hits_then_min_start',rows=rows));print('Selected keys frozen before evaluation materialization.',flush=True)
if __name__=='__main__':
 assert len(sys.argv)==2 and sys.argv[1] in ('prepare','execute','freeze');dict(prepare=prepare,execute=execute,freeze=freeze)[sys.argv[1]]()
