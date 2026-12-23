from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E514_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E514_output_binding_v1.json')['bindings']);o=Path('results/E514/v1');checked=0;surf=0
for c in load(o/'finite_cases.json'):
 text=c['text'];rows=[]
 for ordinal,line in enumerate(text.split('\n'),1):
  if not line or line.startswith('#'):continue
  f=line.split('\t');assert len(f)==10;id=f[0]
  if '.' in id:continue
  if '-' in id:a,b=map(int,id.split('-'));rows.append(dict(ids=list(range(a,b+1)),kind='MWT',form=f[1],no=f[9]=='SpaceAfter=No',line=ordinal))
  else:rows.append(dict(ids=[int(id)],kind='TOKEN',form=f[1],no=f[9]=='SpaceAfter=No',line=ordinal))
 containers=[r for r in rows if r['kind']=='MWT'];members={i for r in containers for i in r['ids']};chosen=[r for r in rows if r['kind']=='MWT' or r['ids'][0] not in members];surface=[dict(token_ids=r['ids'],FORM=r['form'],SpaceAfterNo=r['no'],kind=r['kind']) for r in chosen];assert surface==c['expected_surface'];reconstructed=''
 for i,r in enumerate(chosen):
  reconstructed+=r['form']
  if i<len(chosen)-1 and not r['no']:reconstructed+=' '
 assert reconstructed==c['expected_reconstruction'];b=next(z for z in c['result']['blocks'] if z['status']=='ACCEPTED_STRUCTURAL_FORM');assert b['reconstructed_FORM_text']==reconstructed and [t['source_line_ordinal'] for t in b['surface_tokens']]==[r['line'] for r in chosen];assert ''.join(s for z in c['result']['blocks'] for s in z['raw_lines'])==text;checked+=1;surf+=len(surface)
q=subprocess.run([sys.executable,'-m','unittest','tests.test_conllu_surface_preserving'],capture_output=True,text=True);(o/'audit_fixture_replay.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 25 tests' in q.stderr
dump(o/'independent_coverage_projection_audit.json',dict(status='pass',finite_cases=checked,surface_tokens_checked=surf,fixtures_replayed=25,independent_interval_membership_projection=True,no_production_projection_imported_by_audit_logic=True,fixture_suite_still_exercises_production=True,no_natural_corpus_or_protected_data=True))
