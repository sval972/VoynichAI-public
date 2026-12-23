from pathlib import Path
from itertools import product
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.conllu_surface_preserving import parse_document
p=load('data/metadata/E514_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E514/v1');o.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_conllu_surface_preserving'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 25 tests' in q.stderr
def row(id,form,misc='_'):
 return '\t'.join([str(id),form,'lemma','X','_','','_','_','_',misc])+'\n'
cases=[]
for n in range(1,6):
 forms=[p['forms'][i%3] for i in range(n)]
 for cuts in product([False,True],repeat=n-1):
  spans=[];start=1
  for boundary,cut in enumerate(cuts,2):
   if cut:spans.append((start,boundary-1));start=boundary
  spans.append((start,n))
  for flags in product([False,True],repeat=len(spans)):
   lines=['# sent_id = synthetic\n'];tokens=[]
   for (a,b),flag in zip(spans,flags):
    form=''.join(forms[a-1:b]);misc='SpaceAfter=No' if flag else '_';tokens.append(dict(token_ids=list(range(a,b+1)),FORM=form,SpaceAfterNo=flag,kind='MWT' if a<b else 'TOKEN'))
    if a<b:lines.append(row(str(a)+'-'+str(b),form,misc))
    for i in range(a,b+1):
     lines.append(row(i,forms[i-1],misc if a==b else '_'))
     if i==2:lines.append(row('2.1','ellipsis'))
   expected=''.join(t['FORM']+('' if t['SpaceAfterNo'] or i==len(tokens)-1 else ' ') for i,t in enumerate(tokens));text=''.join(lines)+'\n';result=parse_document(text);assert result['status']=='STRUCTURAL_FORM_COMPLETE' and result['accepted_blocks']==1;block=next(b for b in result['blocks'] if b['status']=='ACCEPTED_STRUCTURAL_FORM');actual=[{k:t[k] for k in ['token_ids','FORM','SpaceAfterNo','kind']} for t in block['surface_tokens']];assert actual==tokens and block['reconstructed_FORM_text']==expected and ''.join(s for b in result['blocks'] for s in b['raw_lines'])==text
   cases.append(dict(text=text,expected_surface=tokens,expected_reconstruction=expected,result=result))
assert len(cases)==242;dump(o/'finite_cases.json',cases);dump(o/'summary.json',dict(status='pass_execution',fixtures=25,finite_cases=242,all_raw_sources_roundtrip=True,all_surface_tokens_and_strings_exact=True,no_natural_corpus_parsed=True));print(load(o/'summary.json'),flush=True)
