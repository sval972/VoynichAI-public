from pathlib import Path
import sys,time,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.E335_manuscript_prose import manuscript
T=time.perf_counter();reg=load('data/metadata/E335_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E335/v1');P=Path('papers/component_cipher_controls/v0.5');assert not R.exists() and not P.exists();R.mkdir(parents=True);P.mkdir(parents=True);rows=[]
for c in reg['claims']:
 obj=load(c['source'])
 def get(path):
  z=obj
  for k in path:z=z[k]
  return z
 op=c['operation'];value=get(c['path'])
 if op=='length':value=len(value)
 elif op=='count_true':value=sum(r[c['field']] is True for r in value)
 elif op=='sum_true':value=sum(value.values())
 elif op=='sum_paths':value=sum(get(p) for p in c['paths'])
 elif op=='difference_paths':value=get(c['paths'][0])-get(c['paths'][1])
 else:assert op=='value'
 assert value==c['expected'] and type(value)==type(c['expected']);rows.append(dict(**c,value=value,source_sha256=sha(c['source'])))
dump(R/'claims.json',rows)
table='| ID | Exact value | Claim and denominator | Sealed input |\n|---|---|---|---|\n'+'\n'.join(f'| {r["id"]} | {r["value"]} | {r["description"]} | [{r["source"]}](../../../{r["source"]}) |' for r in rows)+'\n'
(P/'claim_table.md').write_text(table,encoding='utf-8');(R/'claim_table.md').write_text(table,encoding='utf-8');dump(R/'ledger_frozen_before_manuscript.json',dict(claims=len(rows),inherited_claims=237,ledger_sha256=sha(R/'claims.json'),retrospective_not_predictive=True))
(P/'manuscript.md').write_text(manuscript(rows),encoding='utf-8')
(P/'readiness.md').write_text('Internal, unsubmitted and unpublished. Independent arithmetic/document audit pending. Human authorship/responsibility, novelty, source redistribution rights, external replication and peer review unresolved. No semantic interpretation, publication or researcher contact. Prior editions preserved.\n',encoding='utf-8')
(P/'audit_status.md').write_text('Pending independent exact claim and document audit. [Ledger](claim_table.md).\n',encoding='utf-8')
report='reports/E335_INTERNAL_METHODS_V05_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E335: internal methods edition v0.5

Retrospective editorial synthesis of already audited outcomes. {len(rows)} exact claim bindings: 237 preserved unchanged and {len(rows)-237} new. [Manuscript](../papers/component_cipher_controls/v0.5/manuscript.md); [ledger](../papers/component_cipher_controls/v0.5/claim_table.md). Audit pending. Prior editions and all negative results remain. No new corpus query, native pair count, experiment, translation or publication.

The edition foregrounds source/key aliases, original E327 and E329 failures, adaptive versus fresh refusal controls, all close-case misses, the E341 failed below-half prediction, complete native representation arms and causal predictor limitations. It remains internal, unsubmitted and unpublished; novelty, human authorship, source rights and external replication unresolved.

## Plain-language explanation

**Question.** What separates improved calculations from a reliable reading?

**Approach.** Link every numerical claim to saved results and explain what was supplied, what was learned and what failed.

**Findings.** Artificial pattern recovery and warning tests improve, but letter labels, subtle changes and manuscript meanings remain unresolved. Neighboring-word predictors now have qualified controls.

**Limitations.** The paper is a methods record, not a translation or external peer review. It includes unsuccessful predictions and small reused training samples.

**Next step.** Independently audit this edition, then separately register the limited manuscript neighboring-word prediction question and seek physical or historical constraints.
''',encoding='utf-8')
seconds=time.perf_counter()-T;assert seconds<=300;dump(R/'summary.json',dict(status='draft_complete',claims=len(rows),inherited_claims=237,new_claims=len(rows)-237,seconds=seconds,no_new_corpus_analysis=True,old237_definitions_unchanged=True,retrospective_editorial=True));print(dict(status='drafted',claims=len(rows),seconds=seconds))
