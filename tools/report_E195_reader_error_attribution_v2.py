from pathlib import Path
import sys
from fractions import Fraction
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E195/v1');v=load(O/'validation.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E195_reader_error_attribution.py');s=load(O/'summary.json');data=load(O/'attribution_summary.json');p=Path('reports/E195_READER_ERROR_ATTRIBUTION_REPORT.md');assert not p.exists();arms=['paired_coarse','mispaired_coarse','paired_pixel','mispaired_pixel'];modes=['greedy','beam32'];configs=[(a,m) for a in arms for m in modes]
def f(z):return Fraction(z['numerator'],z['denominator'])
t='''# E195 — Reader errors are mostly omissions; optimal letter attribution is often ambiguous

2026-10-04. Exploratory diagnosis registered after E191 aggregate endpoint scores were seen; no refitting, new decoding or new text/pixels.

## Question and exact diagnostic convention

What kinds of errors do the frozen readers make, which declared classes have support, and how often can an edit score be explained in multiple equally good ways? All2,048E191outputs are retained:1,408FITdecodes and640generated-background decodes across four arms/two decoders. Correct literal targets are used even for wrong-label controls. This is adaptive practice diagnosis, not a prospective source-recognition prediction or physical glyph reading.

A minimum edit cost often has multiple alignments. We count every minimum-cost monotone unit-Levenshtein path and attribute operations uniformly over those paths with exact rational weights. This is a declared diagnostic average, not a posterior probability of the actual writing errors. Each edge retains coordinates, labels and integer path counts. The earlier E147 marginal-operation-extrema result remains separate; mean operation values need not be actual integer operations from one alignment.

Before endpoint analysis, an independent exhaustive qualification checks all225binary-sequence pairs of lengths0–3, examining6,185complete paths. E195 also has18scientific fixtures, including40→20repeated-character binomial counts and aggregation controls. No unique alignment or physical letter ownership is forced.

## Complete FIT operation totals

All eight configurations cover the same176practice lines. The table pools codepoints across sources; these are not E191's equally weighted source means. Operation columns are expectations under the declared uniform-path convention, shown to six decimals.

| Arm | Decoder | Reference labels | Predicted labels | Edit errors | Matches | Substitutions | Deletions | Insertions | Ambiguous decodes |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
''';expected=[];cells=0;pooled={}
for a,m in configs:
 rows=[z for z in data['groups'] if z['arm']==a and z['mode']==m and z['role'].startswith('fit')];op={k:sum((f(z['operation_expectations'][k]) for z in rows),Fraction(0)) for k in ('match','substitute','delete','insert')};z=dict(reference=sum(x['reference_labels'] for x in rows),predicted=sum(x['predicted_labels'] for x in rows),errors=sum(x['edit_errors'] for x in rows),ambiguous=sum(x['ambiguous_alignments'] for x in rows),op=op);pooled[a,m]=z;row=[a,m,str(z['reference']),str(z['predicted']),str(z['errors'])]+[f'{float(op[k]):.6f}' for k in ('match','substitute','delete','insert')]+[str(z['ambiguous'])];expected.append(row);t+='| '+' | '.join(row)+' |\n';cells+=8
ambiguous=sum(z['ambiguous'] for z in pooled.values());assert ambiguous==s['ambiguous_endpoint_alignments'];deletion_dominant=all(z['op']['delete']>z['op']['substitute'] and z['op']['delete']>z['op']['insert'] for z in pooled.values());assert deletion_dominant
t+=f'''\nAll eight configurations have more expected deletions than substitutions or insertions. All predicted FIT totals are shorter than their references. The fixed diagnosis supports omission as the dominant computational error type, without establishing why the reader omits information. Capacity/context, the training objective, geometry and annotation policy remain alternatives.

There are{ambiguous:,}ambiguous FITdecodes outof1,408 ({100*ambiguous/1408:.6f}%). Generated empty-target decodes have a unique all-insertion alignment if nonempty; no additional ambiguity comes from those640cases. These are repeated decoder/model evaluations on176lines, not1,408independent manuscripts. A single chosen edit alignment would hide considerable uncertainty.

## Reference support and class error fractions

All32declared class IDs are retained, including CTC blank. Reference support is identical across every configuration; zero support gives an undefined fraction. Error percentages below are expected substitutions-out plus deletions divided by reference occurrences, so they exclude inserted characters. Full insertion counts, substituted pairs and position profiles remain in the complete rational artifact. Unicode labels are the known-script annotations, not sounds or Voynich assignments.

| Class / annotation codepoint | Reference support | Paired coarse greedy % | Paired coarse beam % | Wrong-label coarse greedy % | Wrong-label coarse beam % | Paired pixel greedy % | Paired pixel beam % | Wrong-label pixel greedy % | Wrong-label pixel beam % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
''';classrows=[];alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f,39,58];supportcounts=[]
for cid in range(32):
 counts=[];values=[]
 for a,m in configs:
  rows=[z for z in data['classes'] if z['arm']==a and z['mode']==m and z['role'].startswith('fit') and z['class_id']==cid];N=sum(z['reference_support'] for z in rows);E=sum((f(z['substitute_out'])+f(z['delete']) for z in rows),Fraction(0));assert 0<=E<=N;counts.append(N);values.append('N/A' if not N else f'{100*float(E/N):.6f}')
 assert len(set(counts))==1;supportcounts.append(counts[0]);label=f'{cid} / CTC blank' if cid==0 else f'{cid} / space' if cid==1 else f'{cid} / U+{alphabet[cid]:04X}';row=[label,str(counts[0])]+values;classrows.append(row);t+='| '+' | '.join(row)+' |\n';cells+=1+8*int(counts[0]>0)
assert sum(supportcounts)==pooled['paired_pixel','beam32']['reference'];t+='''
Class/position attributions depend on all optimal sequence alignments and documentary target units. They cannot establish that a particular drawn letter is missing, substituted or a final form. A rare class or a high mean error is not a diagnosis of mislabeled images. CTC blank is a path state, whereas the space annotation is a sequence class; an output gap and no-writing background are not the same labelled event.

## Verification and remaining limits

Independent suffix/prefix shortest-distance successor graphs reconstruct all2,048endpoints and70,068exact edge attributions. All80group summaries,2,560class profiles,2,776position profiles and6,866substitution-pair rows agree exactly in rational arithmetic. Error and both sequence-length identities hold; every endpoint edit cost matches E191. All225small cases match complete enumeration, and all18fixtures pass. Raw sources, frozen decodes, model states and old reports remain unchanged. Both guarded CPU workers finish without new storage faults; no newGPU/Azure/data acquisition/native or heldout exposure occurred.

A correct diagnostic does not make the reader ready: E191source-fit/background-refusal/joint predicates still FAIL. This does not diagnose causal contributions of learning rate, context or physical label policy. Do not tune a threshold or report uniform-path averages as measured physical glyph frequencies.

## Plain-language explanation

**Question.** What is the reader getting wrong, and can we tell exactly which letter caused each error?

**Approach.** We used every saved prediction. Instead of choosing one convenient edit explanation, we counted every equally good explanation and kept their uncertainty. We checked the calculation on small cases by listing all possibilities.

**Findings.** Omissions dominate all eight reader/decoder combinations: the programs usually produce too few characters. Most practice decodes also have several equally good edit explanations, so assigning each error to one particular letter would give false precision. The full tables retain common and rare characters as well as the wrong-label controls.

**Limits.** An averaged edit explanation does not show what happened to the ink on the page. Omissions could reflect image context, model capacity, training priorities or annotation differences. These are known-script practice images, not Voynich translations.

**Next step.** Form a bounded, testable reader-design hypothesis before another long run. A useful candidate is broader horizontal image context with the same parameter budget, qualified on generated images before historical practice. Continue source/mechanism/anchor research separately and keep unseen data closed until its own frozen evaluation.

[Protocol](../experiments/E195_reader_error_attribution_protocol_v1.md), [exact profiles](../results/E195/v1/attribution_summary.json), [validation](../results/E195/v1/validation.json), [small-grid qualification](../results/E195/v1/qualification_validation.json), [fixed reader results](E191_HISTORICAL_PIXEL_FIT_REPORT.md), [earlier marginal diagnosis](E147_PATH_DIAGNOSIS_REPORT.md).
''';actual=[[x.strip() for x in line.split('|')[1:-1]] for line in t.splitlines() if line.startswith('| ') and line.split('|')[1].strip() in arms];assert actual==expected;actualclass=[[x.strip() for x in line.split('|')[1:-1]] for line in t.splitlines() if line.startswith('| ') and line.split('|')[1].split('/')[0].strip().isdigit()];assert actualclass==classrows and len(classrows)==32;p.write_text(t,encoding='utf8');dump(O/'report_validation_v2.json',dict(status='pass',report_sha256=sha(p),report_writer_sha256=sha(__file__),original_selector_failure_preserved=True,selector_correction_only=True,FIT_operation_table_rows=8,class_support_table_rows=32,numeric_cells_verified=cells,omission_dominant_all_eight=True,ambiguous_FIT_decodes=ambiguous,uniform_weight_not_physical_posterior=True))
