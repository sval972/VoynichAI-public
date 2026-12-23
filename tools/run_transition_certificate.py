"""Executable first-order feasible-path lower-bound certificate, E102."""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
from collections import Counter,defaultdict
import sys,random,subprocess,time
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,readgz,savegz,sha
from tools.run_selected_key_order import model
from src.models.known_key_context import decode
from src.statistics.transition_certificate import euler_order,edges,path_probability,movement
from src.statistics.context_score import rational_hash,normalized_log_ratio
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];OUT=root/'results/E102/v1'
def prepare():
 reg=load('data/metadata/E102_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 assert not OUT.exists();test=subprocess.run([sys.executable,'-m','unittest','tests.test_transition_certificate','tests.test_context_score'],check=True,capture_output=True,text=True);OUT.mkdir(parents=True);(OUT/'tests.txt').write_text(test.stdout+test.stderr,encoding='utf-8');paths=['src/statistics/transition_certificate.py','tools/run_transition_certificate.py','tests/test_transition_certificate.py'];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}))
def run(view,seed):
 out=OUT/f'{view}_S{seed}';assert not out.exists();freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 out.mkdir();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));start=time.perf_counter();req=readgz(f'results/E097/v1/requests/{view}_U.jsonl.gz');original=readgz(f'results/E097/v1/{view}_U_ALL/paths.jsonl.gz')[:len(req)];m=model(view);assert m.state()==load('results/E079/v1/models.json')[view];rng=random.Random(1020000+1000*VIEWS.index(view)+seed);records=[];tot=defaultdict(Counter);products=defaultdict(lambda:[Fraction(1),Fraction(1),Fraction(1)])
 for r,o in zip(req,original):
  assert r['segment']==o['segment'];old=decode(m,r['candidates']);assert all(old[k]==o[k] for k in ['bigram','best_probability','optimal_paths']);w=old['bigram'];p=euler_order(w,rng);cs=[r['candidates'][i] for i in p];witness=[w[i] for i in p];assert all(word in cand for word,cand in zip(witness,cs));oldp=Fraction(*old['best_probability']);wp=path_probability(m,witness);assert wp==oldp;new=decode(m,cs);np=Fraction(*new['best_probability']);assert np>=oldp
  mm=movement(w,r['candidates'],p);mm.update(equal_maxima=int(np==oldp),greater_maxima=int(np>oldp));tot[r['group']].update(mm);products[r['group']][0]*=oldp;products[r['group']][1]*=np;products[r['group']][2]*=Fraction(*r['unigram_probability']);records.append(dict(segment=r['segment'],group=r['group'],order=p,token_ids=[r['token_ids'][i] for i in p],lengths=[r['lengths'][i] for i in p],candidates=cs,witness=witness,original_probability=old['best_probability'],witness_probability=[wp.numerator,wp.denominator],new_optimum=new,transitions=[[a,b,n] for (a,b),n in sorted(Counter(edges(w)).items())],metrics=mm))
 groups=[]
 for g in sorted(tot):
  oldp,np,u=products[g];n=tot[g]['slots'];groups.append(dict(view=view,seed=seed,group=g,**dict(tot[g]),old_probability_sha256=rational_hash(oldp),new_probability_sha256=rational_hash(np),unigram_probability_sha256=rational_hash(u),old_score=normalized_log_ratio(oldp,u,n),new_score=normalized_log_ratio(np,u,n),maximum_ratio=[(np/oldp).numerator,(np/oldp).denominator]))
 savegz(out/'certificates.jsonl.gz',records);dump(out/'groups.json',groups);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,segments=len(records),slots=sum(x['slots'] for x in tot.values()),hashes={p.relative_to(root).as_posix():sha(p) for p in out.iterdir() if p.is_file()}));print(view,seed,{k:sum(x[k] for x in groups) for k in ['identity_moved','candidate_values_changed','witness_values_changed','greater_maxima']},flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1],int(sys.argv[2]))
