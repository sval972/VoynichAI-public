"""Verify the new internal edition directly from immutable saved selectors."""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E200/v1');P=Path('papers/language_fingerprints/v0.3');r=load('data/metadata/E200_preregistration.json');assert not (O/'validation.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];old=Path('papers/language_fingerprints/v0.2/manuscript.md').read_text(encoding='utf8');new=(P/'manuscript.md').read_text(encoding='utf8');oldtables=re.findall(r'(?m)^\|[^\n]+\n(?:\|[^\n]+\n)+',old);newtables=re.findall(r'(?m)^\|[^\n]+\n(?:\|[^\n]+\n)+',new);assert len(oldtables)==3 and len(newtables)==6 and newtables[:3]==oldtables
for extension in ('png','svg'):assert sha(P/'figures'/('ranking_and_rejection.'+extension))==sha(Path('papers/language_fingerprints/v0.2/figures')/('ranking_and_rejection.'+extension))
ledger=load(O/'numeric_evidence.json');entries=ledger['entries'];assert len(entries)==71;checked=0
for z in entries:
 assert sha(z['source'])==z['source_sha256'];v=load(z['source'])
 for k in z['selector']:v=v[k]
 assert v==z['value'];form=z['format'];expected=str(v) if form=='integer' else f'{100*v:.6f}' if form=='percent6' else 100*v if form=='percentage_float' else f'{v:.12g}';assert z['display']==expected;checked+=1
assert ledger['original_manuscript_sha256']==sha('papers/language_fingerprints/v0.2/manuscript.md') and ledger['original_ledger_sha256']==sha(ledger['original_ledger_path']);A=load('results/E194/v1/summary.json');B=load('results/E199/v1/summary.json');C=load('results/E192/v2/summary.json');D=load('results/E193/v1/summary.json');tables=load(O/'tables.json')
def data_rows(block):return [[x.strip() for x in line.split('|')[1:-1]] for line in block.splitlines()[2:]]
inv=[['Archive bytes',str(C['archive_bytes'])],['Archive headers',str(C['members'])],['Regular files',str(C['regular_files'])],['Literal base IDs',str(C['literal_base_ids'])],['Nonempty allocated body references',str(D['nonempty_both_reference_view_rows'])]];assert tables['table6']==inv and data_rows(newtables[3])==inv
rows=[]
for view in ('LITERAL_WS','LETTER_RUN_NFC_LOWER'):
 for method in ('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY'):
  z=A['configurations'][view+'__'+method];rows.append([view,method,str(z['unique_correct_base_ID_queries']),f"{100*z['nominal_accuracy']:.6f}",str(z['eligible_queries']),f"{z['max_known_minimum']:.12g}",f"{z['min_absent_minimum']:.12g}"]);assert not z['absence_gate_pass'] and z['threshold'] is None
assert tables['table4']==rows and data_rows(newtables[4])==rows;enc=[]
for scenario in ('MONO','TOP5_QUERY_ONLY','ALL_QUERY_ONLY','TOP5_BOTH','ALL_BOTH'):enc.append([scenario]+[str(B['scenarios'][scenario+'__'+m]['correct_base_ID_queries']) for m in ('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY')])
assert tables['table5']==enc and data_rows(newtables[5])==enc;F=load(O/'figure_data.json');bars=0
for panel,source in [('E194',A),('E199',B)]:
 for g in F[panel]['groups']:
  for method in ('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY'):
   key=g+'__'+method;z=source['configurations' if panel=='E194' else 'scenarios'][key];assert F[panel]['values'][key]==100*z['nominal_accuracy'] and z['nominal_queries']==388;bars+=1
assert bars==21 and load(O/'figure_build.json')['bars']==21;assert all(B[k] for k in ('primary_ALL_query_pattern_degrades','secondary_TOP5_query_pattern_degrades','secondary_ALL_both_pattern_restores','all_length_matrices_bit_exact'))
for anchor in ('No threshold is chosen','source variants','not a new mathematical theorem','partial','Plain-language explanation','Human','unsubmitted'):
 assert anchor.lower() in (new+(P/'READINESS.md').read_text(encoding='utf8')).lower(),anchor
assert '## 9. Limits' in new and '## 7. Recovered' in new and '## 8. Terminal' in new;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),new_numeric_evidence_entries=checked,old_table_blocks_unchanged=3,new_table_rows_verified=16,figure_bars_verified=bars,copied_old_figure_bytes_unchanged=True,old_manuscript_sha256=sha('papers/language_fingerprints/v0.2/manuscript.md'),new_manuscript_sha256=sha(P/'manuscript.md'),prior_unique_hash_checks=len(prior),new_measurements_or_exposure=False,scope='prose/artifact evidence checks, no new scientific-test claim',visual_QA_separate=True));print(load(O/'validation.json'))
