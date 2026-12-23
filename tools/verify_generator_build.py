"""Independent verification of E026 artifacts, adaptation scope, RNG and replay."""
import hashlib,json,re,sys
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.verify_generator_helpers import check_priors as prior
O=R/'results/E026/v1';W=R/'data/processed/E026/v1'
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def body_removed(s,marker):
 a=s.index(marker);a=s.index('{',a);level=1
 for b in range(a+1,len(s)):
  level+=(s[b]=='{')-(s[b]=='}')
  if level==0:return s[:a+1]+'BODY'+s[b:]
 raise AssertionError(marker)
def canonical_stat(s):
 s=s.replace('\r\n','\n')
 s=body_removed(s,'void countGlyphGroup(');s=body_removed(s,'public String vmsCountAsString(')
 return '\n'.join(x.strip() for x in s.splitlines() if x.strip() and 'import de.voynich.text.canfollow.VoynichCanFollow;' not in x and 'private I_CanFollow vmsCanFollow' not in x and '// E026: embedded manuscript diagnostic disabled.' not in x)
def props(s):return dict(x.split('=',1) for x in s.splitlines() if x and not x.startswith('#') and '=' in x)
def main():
 prior()
 for p,v in read(R/'results/E025/report_artifact_manifest.json')['hashes'].items():assert h(R/p)==v,p
 m=read(O/'manifest.json');assert m['status']=='run_complete'
 assert m['protocol_sha256']==h(R/'experiments/E026_build_protocol_v1.md') and m['runner_sha256']==h(R/'tools/run_generator_build.py')
 for p,v in m['artifacts'].items():assert h(R/p)==v,p
 for p,v in m['toolchain'].items():assert h(p)==v,p
 assert len(m['processes'])==10 and len(m['runs'])==4
 assert all(x['exit_code']==0 and 'error' not in x and x['seconds']<x['timeout_seconds'] for x in m['processes'])
 assert len(list(W.rglob('VoynichGroups*.java')))==0 and len(list(W.rglob('*.jar')))==0
 for variant,records in m['adaptations'].items():
  assert len(records)==27
  assert {Path(x['original']).name for x in records if x['changed']}=={'Config.java','StatisticHelper.java'}
  for x in records:
   assert h(R/x['original'])==x['original_sha256'] and h(R/x['adapted'])==x['adapted_sha256']
   a=(R/x['original']).read_text(encoding='utf-8');b=(R/x['adapted']).read_text(encoding='utf-8')
   name=Path(x['original']).name
   if name=='StatisticHelper.java':assert canonical_stat(a)==canonical_stat(b)
   elif name=='Config.java':assert [x.strip() for x in body_removed(a,'    static {').splitlines() if x.strip()]==[x.strip() for x in body_removed(b,'    static {').splitlines() if x.strip()]
   else:assert (R/x['original']).read_bytes()==(R/x['adapted']).read_bytes()
  src=W/variant/'src'
  assert len(list(src.rglob('*.java')))==30
  for f in src.rglob('*.java'):
   relative=f.relative_to(src);other=W/'primary/src'/relative
   if f.name!='StatisticHelper.java':assert f.read_bytes()==other.read_bytes()
  assert (W/variant/'LICENSE').read_bytes()==(R/'data/raw/E024_sources/LICENSE').read_bytes()
  for x in src.rglob('*.java'):
   if x.name not in ['E026Fixture.java','Config.java']:
    s=x.read_text(encoding='utf-8');assert 'VoynichGroups.' not in s and 'InitialContext(' not in s
 # Independently implement the documented Java 48-bit recurrence and bounded rejection.
 expected=[];rejections=0
 for seed in [19,55]:
  state=(seed^0x5DEECE66D)&((1<<48)-1)
  for cycle in range(16):
   for bound in [0,1,2,3,7,100,2147483647,1073741825]:
    if bound==0:value=0
    else:
     while True:
      state=(state*25214903917+11)% (1<<48);bits=state>>17
      if bound&(bound-1)==0:value=(bound*bits)>>31;break
      value=bits%bound
      if bits-value+bound-1 < (1<<31):break
      rejections+=1
    expected.append(f'R,{seed},{cycle},{bound},{value}')
 expected+=['BLOCK,voynich','BLOCK,statistic','P,auto,false','P,19,true','P,+19,true','P,-1,true','P, 19 ,false']
 assert rejections>0
 for variant in ['primary','synthetic']:assert (O/f'fixture_{variant}.stdout.txt').read_text(encoding='utf-8').splitlines()==expected
 original=props((R/'data/raw/E024_sources/conf.properties').read_text(encoding='utf-8-sig'))
 seedline=original['text.initial_line'];display=''
 for word in seedline.split(' '):
  if len(display)<int(original['text.max_line_length']):display=(display+' '+word).lstrip(' ')
 rows=[]
 for run in m['runs']:
  d=O/run['name'];p=props((d/'conf.properties').read_text(encoding='utf-8'))
  wanted=dict(original);wanted['method.random.pseudo.seed']=str(run['seed']);assert p==wanted
  raw=(d/'generate/generated_text.txt').read_bytes();assert len(raw)<=1000000
  lines=[line for line in raw.decode('utf-8').splitlines() if line.strip() and line[0]!='#']
  assert len(lines)==run['lines']==1200 and lines[0]==display
  assert (d/'all_lines.txt').read_text(encoding='utf-8')=='\n'.join(lines)+'\n'
  assert (d/'generated_only.txt').read_text(encoding='utf-8')=='\n'.join(lines[1:])+'\n'
  assert h(d/'all_lines.txt')==run['text_sha256'];assert h(d/'generate/generated_text.txt')==run['raw_sha256'];assert h(d/'generated_only.txt')==run['generated_only_sha256']
  assert sum(len(x.split()) for x in lines[1:])==run['generated_tokens']
  rows.append(lines)
 assert rows[0]==rows[2]==rows[3] and rows[0]!=rows[1]
 assert m['runs'][0]['raw_sha256']==m['runs'][2]['raw_sha256']!=m['runs'][3]['raw_sha256']
 assert not m['gates']['unmodified_original_equivalence']
 size=sum(p.stat().st_size for p in W.rglob('*') if p.is_file());assert size<20000000
 result={'status':'pass','time':datetime.now(timezone.utc).isoformat(),'java_sources_per_build':30,'upstream_unchanged_per_build':25,'modified_upstream_per_build':2,'rng_draws_per_build':256,'rng_rejected_draws_per_seed_pair':rejections,'fixture_builds':2,'fixture_checks_per_build':7,'complete_runs':4,'lines_each_including_seed':1200,'seed_internal_words':len(seedline.split()),'seed_display_words':len(display.split()),'seed_display_characters':len(display),'generated_tokens_seed19':m['runs'][0]['generated_tokens'],'generated_tokens_seed55':m['runs'][1]['generated_tokens'],'work_bytes':size,'manifest_sha256':h(O/'manifest.json'),'verifier_sha256':h(R/'tools/verify_generator_build.py'),'unmodified_original_equivalence':False}
 path=O/'validation.json'
 if path.exists():
  old=read(path);assert all(old[k]==v for k,v in result.items() if k!='time');print('E026 repeat verification passed; original log retained')
 else:path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(result)
if __name__=='__main__':main()
