"""E060 unchanged original Perl module on preregistered synthetic fixtures only."""
import sys,time,os,subprocess,shutil,json,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
reg=load('data/metadata/E060_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();out=ROOT/'results/E060/v1';assert not out.exists();out.mkdir(parents=True);runtime=ROOT/'data/interim/E060_runtime';assert not runtime.exists();runtime.mkdir(parents=True);start=time.perf_counter();paths=['tools/hk_probability_probe.pl','tools/run_hk_probability_fidelity.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),native_text_accessed=False))
for name in ['ProbDist.pm','langid_probdist.pl','LICENCE']:shutil.copyfile(ROOT/f'data/raw/L001_sources/HK_code_{name}',runtime/name)
(runtime/'ATTRIBUTION.md').write_text('Original unchanged source: Bradley Hauer and Grzegorz Kondrak. 2016. Decoding Anagrammed Texts Written in Unknown Language and Script. TACL4:75-86. CC BY-SA4.0; see LICENCE. Pinned bmhauer/hk-langid e86ef47f79fef9a68438260436050a37e29d4c45. Observation wrapper is separate.\n',encoding='utf-8')
fixtures=load('data/metadata/E060_fixtures.json');request=dict(fixtures=[],distance_cases=fixtures['distance_cases'],joint_cases=fixtures['joint_cases']);files=[]
for case in fixtures['fixtures']:
 p=runtime/(case['id']+'.txt');p.write_text(case['text'],encoding='utf-8',newline='');request['fixtures'].append(dict(id=case['id'],path=p.as_posix(),remove=case['remove'],threshold=case['threshold']));files.append(dict(id=case['id'],path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
dump(out/'fixture_files.json',files);dump(runtime/'request.json',request);env=os.environ.copy();env['PERL_HASH_SEED']='0';env['PERL_PERTURB_KEYS']='0';tmp=runtime/'tmp';tmp.mkdir();env['TMPDIR']=str(tmp);env['TEMP']=str(tmp);env['TMP']=str(tmp);calls=[]
def call(name,args):
 assert time.perf_counter()-start<180
 tick=time.perf_counter();r=subprocess.run(args,cwd=runtime,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30);(out/(name+'.stdout')).write_bytes(r.stdout);(out/(name+'.stderr')).write_bytes(r.stderr);entry=dict(name=name,args=args,returncode=r.returncode,seconds=time.perf_counter()-tick,stdout_sha256=sha(out/(name+'.stdout')),stderr_sha256=sha(out/(name+'.stderr')));calls.append(entry);dump(out/'processes.json',calls);assert r.returncode==0,(name,r.stderr.decode('utf-8','replace'));return r.stdout
try:
 perl=reg['perl'];version=call('runtime',[perl,'-MJSON::PP','-e','print "$^V\\n",JSON::PP->VERSION,"\\n";']);raw=call('module',[perl,'-I',runtime.as_posix(),(ROOT/'tools/hk_probability_probe.pl').as_posix(),(runtime/'request.json').as_posix()]);module=json.loads(raw.decode('utf-8'));dump(out/'module_results.json',module)
 for name in ['query.txt','candidate_a.txt','candidate_b.txt']:(runtime/name).write_text('abba abca abcd aa\n',encoding='utf-8',newline='')
 for mode in ['pattern','unigram']:
  for repeat in [1,2]:call(f'cli_{mode}_{repeat}',[perl,'-I',runtime.as_posix(),(runtime/'langid_probdist.pl').as_posix(),'-c','query.txt','-p','candidate_*.txt','-d',mode,'-s','-r','-v'])
 cache=[p.relative_to(ROOT).as_posix() for p in runtime.iterdir() if p.is_file()];dump(out/'runtime_manifest.json',dict(hashes={p:sha(p) for p in cache},perl_path=perl,perl_sha256=sha(Path(perl)),temporary_directory=tmp.relative_to(ROOT).as_posix(),hash_seed='0',perturb_keys='0'));dump(out/'results.json',dict(status='complete_pending_independent_verification',elapsed_seconds=time.perf_counter()-start,processes=len(calls),fixtures=len(fixtures['fixtures']),original_code_modified=False,language_corpus_used=False,native_text_accessed=False));print(module);print('complete',time.perf_counter()-start)
except Exception:dump(out/'failure.json',dict(traceback=traceback.format_exc(),calls=calls));raise
