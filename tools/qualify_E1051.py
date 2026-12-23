from pathlib import Path
import sys,ast,copy,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1051_io as io
from tools.E1051_contract import resolve,render
from tools.E1051_context_A import validate as A
from tools.E1051_context_B import validate as B
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]
 assert resolve(b'{"a":[7]}',['a',0],7)==7
 for raw,path,expected in [(b'{"a":true}',['a'],1),(b'{"a":7}',['a'],True),(b'{}',['a'],1),(b'{"a":[7]}',['a',True],7),(b'{"a":7}',['a','x'],7),(b'{"a":8}',['a'],7),(b'{"a":7,"a":7}',['a'],7),(b'{"..":7}',['..'],7),(b'{"a":NaN}',['a'],7)]:
  try:resolve(raw,path,expected);raise RuntimeError('invalid selector accepted')
  except (ValueError,KeyError):pass
 checks.append('strict_selector_bool_missing_container_index_duplicate_unsafe_nonfinite_refusals')
 owned=[dict(label='A',id='C1',value=1234)];assert render('{{A}}',owned)=='1,234 (C1)'
 for template,rows in [('{{OTHER}}',owned),('{{A}}',owned+owned),('{{A}} {{broken}}',owned)]:
  try:render(template,rows);raise RuntimeError('bad claim rendering accepted')
  except ValueError:pass
 checks.append('exact_placeholder_ID_rendering_refusals')
 context=io.context();assert A(context) is True and B(context) is True
 mutations=[('absence', ['original_scientific_predictions'], [False, None]), ('E1034_assessment', ['support', 'pen_contact_boundary_semantics'], True), ('E1043', ['projection'], {}), ('E1045', ['prediction_pass'], True), ('E1045', ['projection', 'provided_label_development_not_physical_or_native'], False), ('E1046', ['oracle_fit_not_predictive_accuracy'], False), ('E1046', ['physical_or_native_reference_admission'], True), ('E1047', ['prediction_pass'], False), ('E1047', ['semantic_observers'], 1), ('E1047', ['projection', 'status'], 'COMPLETE'), ('E1047', ['projection', 'source_scalars'], 0), ('E1047_assessment', ['support', 'collection_identity'], False), ('E1048', ['projection', 'provided_identities_only'], False), ('E1049', ['projection', 'adaptive_descriptive_not_causal_or_predictive'], False), ('E1050', ['projection', 'serialization_not_acquisition_time'], False), ('E1050', ['projection', 'adaptive_design_algebra_not_causal'], False), ('output_clarification', ['source_decompositions'], 1), ('proof_retention', ['committed_after_actual_without_backdating'], False), ('freeze_preservation', ['original_missing_freeze_remains_absent'], False)]
 for key,path,value in mutations:
  c=copy.deepcopy(context);v=c[key]
  for part in path[:-1]:v=v[part]
  v[path[-1]]=value
  for fn in [A,B]:
   try:fn(c);raise RuntimeError('invalid context accepted')
   except (AssertionError,ValueError,KeyError):pass
  checks.append('context_refusal_'+key+'_'+str(path[-1]))
 # Read-only metadata/template qualification; no actual paper or ledger produced.
 reg=io.read(io.REG);claims=[dict(s,value=s['expected']) for s in reg['claims']];text=render(io.local(reg['template']).read_text(),claims);tree=ast.parse(io.local('tools/audit_E1051.py').read_text());nodes=[n.value for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='required' for t in n.targets)];assert len(nodes)==1;required=ast.literal_eval(nodes[0]);normalized=' '.join(text.lower().split())
 for phrase in required:
  key=' '.join(phrase.lower().split());assert key in normalized,phrase;assert key not in normalized.replace(key,'');checks.append('omission_refused_'+phrase)
 matches=re.findall(r'([0-9][0-9,]*) \((C[0-9]+)\)',text);byid={c['id']:c for c in claims};assert {cid for _,cid in matches}==set(byid) and all(number==format(byid[cid]['value'],',') for number,cid in matches)
 first=claims[0];bad=text.replace(format(first['value'],',')+' ('+first['id']+')',str(first['value']+1)+' ('+first['id']+')',1);assert any(number!=format(byid[cid]['value'],',') for number,cid in re.findall(r'([0-9][0-9,]*) \((C[0-9]+)\)',bad));checks.append('changed_display_rejected')
 assert not io.local(io.PAPER).exists() and not io.local(io.BASE+'/claims.json').exists();assert all(p.is_file() for p in io.local(io.OLDPAPER).iterdir());checks.append('new_paper_ledger_absent_old_flat_files_preserved')
 paths=[p.relative_to(R).as_posix() for p in(R/'tools').glob('*E1051*.py')]+['tools/E1000_frame_A.py','tools/E1000_frame_B.py'];io.write('data/metadata/E1051_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,no_actual_paper_or_builder_or_auditor=True,no_source_payload_reads=True,bindings={p:io.sha(p) for p in paths}));print('E1051 strict count/context/None/development/exposure/omission qualification PASS; actual paper and ledger absent.')
if __name__=='__main__':main()
