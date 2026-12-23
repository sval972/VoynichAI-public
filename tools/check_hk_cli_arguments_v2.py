"""Preserve E060 wildcard argv discrepancy; repeat tie check with one explicit file-list argument."""
import sys,subprocess,os,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
out=ROOT/'results/E060/v1';runtime=ROOT/'data/interim/E060_runtime';reg=load('data/metadata/E060_preregistration.json');env=os.environ.copy();env.update(PERL_HASH_SEED='0',PERL_PERTURB_KEYS='0',TMPDIR=str(runtime/'tmp'),TEMP=str(runtime/'tmp'),TMP=str(runtime/'tmp'));calls=[]
def call(name,args):
 assert not (out/(name+'.stdout')).exists();start=time.perf_counter();r=subprocess.run(args,cwd=runtime,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30);(out/(name+'.stdout')).write_bytes(r.stdout);(out/(name+'.stderr')).write_bytes(r.stderr);calls.append(dict(name=name,args=args,returncode=r.returncode,seconds=time.perf_counter()-start,stdout_sha256=sha(out/(name+'.stdout')),stderr_sha256=sha(out/(name+'.stderr'))));assert r.returncode==0;return r.stdout.decode('utf-8')
perl=reg['perl'];argv=call('argv_wildcard',[perl,'-MJSON::PP','-e','print encode_json(\\@ARGV);','--','-p','candidate_*.txt']);explicit=call('argv_explicit',[perl,'-MJSON::PP','-e','print encode_json(\\@ARGV);','--','-p','candidate_a.txt candidate_b.txt'])
for mode in ['pattern','unigram']:
 for repeat in [1,2]:call(f'cli_{mode}_{repeat}_v2',[perl,'-I',runtime.as_posix(),(runtime/'langid_probdist.pl').as_posix(),'-c','query.txt','-p','candidate_a.txt candidate_b.txt','-d',mode,'-s','-r','-v'])
dump(out/'cli_v2_processes.json',calls);dump(out/'cli_argument_resolution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),initial_check_failed=True,reason='Original intended two-candidate wildcard invocation exposed only candidate_a in CLI header; runtime argv probes retained.',wildcard_argv=argv,explicit_argv=explicit,original_source_changed=False,repair_sha256=sha('tools/check_hk_cli_arguments_v2.py')));print(argv,explicit);print((out/'cli_pattern_1_v2.stdout').read_text(encoding='utf-8'))
