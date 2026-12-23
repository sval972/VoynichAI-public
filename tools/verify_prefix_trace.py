"""Verify E028 observation-only source insertions and exact-output trace, then seal report."""
import hashlib,json,re,sys
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_generator_comparison import check_priors
from tools.run_development_models import load,sha,dump
check_priors()
for p,h in load('results/E027/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p
m=load('results/E028/v1/manifest.json');assert m['status']=='run_complete'
assert m['protocol_sha256']==sha('experiments/E028_trace_protocol_v1.md') and m['runner_sha256']==sha('tools/run_prefix_trace.py')
for p,h in m['artifacts'].items():assert sha(p)==h,p
for p,h in load('results/E026/v1/manifest.json')['toolchain'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
changed=[]
decl='    public static final long[] E028_COUNTS = new long[600];\n'
inc='        E028_COUNTS[(j == 0 ? 300 : 0) + (previousGroup == null ? 0 : previousGroup.endsWithDyToken() ? 200 : 100) + rand]++;\n'
assert len(m['sources'])==30
for f in m['sources']:
 assert sha(f['original'])==f['original_sha256'] and sha(f['adapted'])==f['adapted_sha256']
 a=(R/f['original']).read_bytes();b=(R/f['adapted']).read_bytes()
 if a!=b:
  changed.append(Path(f['original']).name);s=b.decode();assert s.count(decl)==s.count(inc)==1
  assert s.replace('\n'+decl,'').replace(inc,'').encode()==a
  assert 'private String choosePrefix(int j, GlyphGroup previousGroup, List<String> prefixesAlreadyTried) {\n        int rand = randomNumberGenerator.rand(100);\n'+inc in s
assert changed==['SlimGroupMorpher.java']
assert len(m['processes'])==3 and all(p['exit_code']==0 and p['seconds']<60 for p in m['processes'])
assert [r['seed'] for r in m['runs']]==[19,55]
for r in m['runs']:
 seed=r['seed'];p=R/f'results/E028/v1/{seed}/generate/generated_text.txt'
 assert sha(p)==r['raw_output_sha256']==sha(f'results/E026/v1/primary_{seed}/generate/generated_text.txt')
 assert (R/f'results/E028/v1/{seed}/conf.properties').read_bytes()==(R/f'results/E026/v1/primary_{seed}/conf.properties').read_bytes()
 rows=[line.split(',') for line in (R/f'results/E028/v1/{seed}.stdout.txt').read_text(encoding='utf-8').splitlines() if line.startswith('E028,')]
 assert [int(x[1]) for x in rows]==list(range(600));bins=[int(x[2]) for x in rows];assert bins==r['bins'] and all(x>=0 for x in bins)
 assert sum(bins)==r['prefix_calls'];assert sum(v for i,v in enumerate(bins) if i//300==1 and (i%300)//100==2)==r['first_dy_opportunities'];assert sum(v for i,v in enumerate(bins) if i//300==1 and (i%300)//100==2 and i%100<90)==r['special_q_proposals']
 assert 0<r['special_q_proposals']<=r['first_dy_opportunities']<=r['prefix_calls']
docs=['experiments/E028_trace_protocol_v1.md','reports/E028_PREFIX_TRACE_REPORT.md','experiments/E029_design_brief.md']
for name in docs:
 p=R/name;s=p.read_text(encoding='utf-8-sig');assert '## Plain-language explanation' in s
 for x in re.findall(r'\]\(([^)]+)\)',s):
  if '://' in x or x.startswith('#'):continue
  q=(p.parent/x.split('#')[0]).resolve();assert q.is_relative_to(R) and (q.exists() or q==R/'results/E028/v1/validation.json')
vp=R/'results/E028/v1/validation.json';v={'status':'pass','time':datetime.now(timezone.utc).isoformat(),'bins_verified':1200,'raw_replays':2,'changed_upstream_files':1,'verifier_sha256':sha('tools/verify_prefix_trace.py'),'manifest_sha256':sha('results/E028/v1/manifest.json')}
if vp.exists():
 old=load(vp);assert all(old[k]==x for k,x in v.items() if k!='time')
else:dump(vp,v)
assert vp.exists()
paths=docs+['logs/E028/verify_prefix_trace_initial.py','logs/E028/verification_note.md','tools/run_prefix_trace.py','tools/verify_prefix_trace.py','results/E028/v1/manifest.json','results/E028/v1/validation.json'];payload={'status':'pass','hashes':{p:sha(p) for p in paths}};seal=R/'results/E028/report_artifact_manifest.json'
if seal.exists():assert load(seal)==payload
else:dump(seal,payload)
print('E028 verified and sealed: 1200 counters, two exact raw-output replays')
