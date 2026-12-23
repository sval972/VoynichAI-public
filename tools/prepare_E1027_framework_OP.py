"""Create scoped copies of the qualified source-free process framework."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
files={};before={}
for name in ['io','worker','driver','lifecycle']:
 old='tools/E1019_'+name+'.py';before[old]=sha(old);s=(R/old).read_text().replace('E1019','E1027')
 if name=='io':
  a=s.index(' s=read(SPEC);return');b=s.index('\ndef inputs',a)
  s=s[:a]+" s=read(SPEC);return dict(grid=s['grid'])\n\ndef cases(c):\n import itertools\n if 'owned_cases' in c:return c['owned_cases']\n assert c['grid']==[-1,0,1]\n points=[[[x,1],[y,1]] for x in c['grid'] for y in c['grid']]\n return [list(p) for p in itertools.product(points,repeat=3)]\n"+s[b:]
 elif name=='worker':
  a=s.index(' assert len(rows)');b=s.index('\ndef run(',a)
  s=s[:a]+''' expected=io.cases(config);assert len(rows)==len(expected) and [r['source'] for r in rows]==expected
 supported=sum(r['mapped']['status']=='SUPPORTED' for r in rows);unsupported=len(rows)-supported
 keys=['invariance','reflection','swap','order','bounds','collapsed_center'];valid=all(all(type(r['checks'][k])is bool and r['checks'][k] for k in keys) for r in rows)
 stability=all(r['checks']['stability'] is True for r in rows if r['mapped']['status']=='SUPPORTED')
 return dict(primary=valid,secondary=stability,cases=len(rows),supported=supported,unsupported=unsupported,all_transform_domain_checks=valid,all_stability_bounds=stability,source_reads=0,model_scores_computed=0)
'''+s[b:]
  a=s.index("  assert 1<=len(c['epsilons'])");b=s.index('  projection=summarize',a)
  s=s[:a]+'''  cases=io.cases(c);assert 1<=len(cases)<=729
  with io.local(path).open('xb') as f:
   for case in cases:
    row=calculate(case);b=io.canonical(row);assert f.tell()+len(b)<=4*2**20;f.write(b);rows.append(row)
'''+s[b:]
 elif name=='driver':
  s=s.replace("else 10)","else 30)").replace('<=262144','<=4*2**20').replace('NOT_READY_LIMIT_CERTIFICATE','NOT_READY_NEW_MAP_CERTIFICATE')
  a=s.index('    from fractions');b=s.index('    full.append(raw)',a)
  s=s[:a]+'''    for row in rows:
     assert row['mapped']['status'] in ['SUPPORTED','UNSUPPORTED_POINT_CLOUD']
     assert type(row['source'])is list and len(row['source'])==3
     assert (row['mapped']['normalized'] is None)==(row['mapped']['extent']==[0,1])
     assert all(type(row['checks'][k])is bool for k in ['invariance','reflection','swap','order','bounds','collapsed_center'])
    if not owned:assert len(rows)==729 and sum(r['mapped']['status']=='SUPPORTED' for r in rows)==720
'''+s[b:]
  a=s.index(";P1='SOURCE_FREE_CONTINUITY");b=s.index('\n  except',a)
  s=s[:a]+";P1='SOURCE_FREE_NEW_MAP_DOMAIN_AND_STABILITY_CERTIFICATE'"+s[b:]
  s=s.replace('source-free finite limit certificates','source-free new-map certificates')
 else:
  # Keep qualified freeze/launch/whole-return stages; replace the old scientific
  # report and closure completely below, never mutate originals.
  s=s[:s.index('\ndef close():')]
  s=s.replace('source-free collapsed-axis continuity diagnostic','source-free NEW centered isotropic mathematical diagnostic')
  s=s.replace('Constructed limits are not physical stroke/letter/native truth.','Constructed new-map domain/stability is not physical stroke/letter/native truth.')
 files['tools/E1027_'+name+'.py']=s
for p,s in files.items():
 with (R/p).open('x',encoding='utf8',newline='\n') as f:f.write(s)
assert all(sha(p)==h for p,h in before.items())
write('data/metadata/E1027_framework_preparation.json',dict(utc=now(),old_files_unchanged=before,new_files={p:sha(p) for p in files},changes='New scoped namespace; grid/case configuration, complete map predicates/domain ledger audit and bounds; old scientific closure removed. Original files unchanged.'))
print('E1027 scoped source-free process framework prepared; no actual grid evaluated.')
