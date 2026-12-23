from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E461_preregistration.json');f=load('data/metadata/E461_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E461/v1/summary.json');a=load('results/E461/v1/independent_context_audit.json');assert a['status']=='pass';check_guard('E461_FIXED_CONTEXTS');check_guard('E461_CONTEXT_AUDIT');table='| ID | Patches | Candidate score | Paired shifted gap | Decision | Nominal gap supported |\n|---|---:|---:|---:|---|---|\n'
for r in s['rows']:table+='| '+' | '.join(str(r.get(k)) for k in ['id','patches','candidate_score','paired_gap','status','nominal_gap_supported'])+' |\n'
report='reports/E461_ALL_TRACE_CONTEXT_LOCAL_AGREEMENT_REPORT.md';Path(report).write_text('''# E461 — Seventeen local regions support the candidate and all nineteen beat the nominal map

All19existing E438trace contexts retained; P2/P3/P4 prospective predictions supported. Seventeen principal local-agreement decisions support the frozen candidate, including ID1. All19secondary candidate-versus-published comparisons exceed the fixed0.10paired median gap. This is reused TRAIN image evidence, not a native protected validation, translation, original ink boundary or intrinsic script-unit label.

'''+table+f'''
ID1has four fixed patches, candidate median0.962491 and paired shifted gap0.829236, both poses fully defined. This is new local evidence after E459's zero existing local odd-patch/keypoint coverage; it does not erase that earlier scope limitation. The local selector includes all spatial parities, with method/boxes fixed before values. No fitting/selection by forthcoming scores.

ID16and17 remain REFUSE_LOCAL_IMAGE_AGREEMENT because wrong-shift defined fractions0.60and0.875miss90%. Candidate scores0.958702and0.970947and paired gaps1.145485and1.167500do not override that failure. Missing target samples remain; high candidate agreement alone is insufficient. This limits the specified alternative comparison, not proof of a misaligned form. No alternative pose, enlarged image or filtered patch rescues these results.

Seventeen fixtures pass; independent rational box planning and source identities preserve every ID/source-index/raw39pixel margin. Scalar selection/coverage/target sampling/centered correlations/gates reproduce {a['scalar_samples']}samples and {a['scalar_correlations']}correlations, maxsample discrepancy {a['max_sample_discrepancy']}<=1e-10. All source/global candidate/wrong/nominal poses unchanged. Completed outputs bound before audit; guards4.95/5.00seconds clean. No new views, class strings, transcriptions, source/witness/corpus/model changes, GPU/Azure/network/contact/publication/reset.

Inference: evidence supports the candidate source-frame linkage across most inspected local contexts, and a systematic same-source shape inspection is now justified. Limits: all19dependent contexts share one source group and fitted global pose; overlapping windows reuse pixels, source-mask and author-processed text. Similarity scores are not probabilities. Dated tracing versions/processing history and author pixel-edge conventions remain uncertain. All19nominal-gap supports do not certify every published annotation wrong. E456original keypoint-support refusal remains unchanged.

Next: freeze a bounded paired display of the same19contexts in processed reference and institutional original, with numericIDs only and every refused case retained. Describe joining/shape variety and exact-boundary uncertainty; no letter names, sound values, word meanings, intrinsic unit counts or OCR training labels from the inspection. H012joining andH013illustration/name hypotheses remain untested.

## Plain-language explanation

**Question.** Does the corrected location work near all19previously recorded outlines?

**Approach.** We fixed a small region around every outline before checking it. Each region had to match well and beat a deliberately shifted location. We also compared the published location.

**Findings.** Seventeen regions pass. Every region matches the candidate better than the published map. The two refused cases have too little valid shifted-image coverage, so they remain refused despite good candidate matches.

**Limitations.** These are related regions from one image, not19independent discoveries. Matching pictures locates writing but does not identify its language, boundaries or meaning.

**Next step.** Compare the fixed regions with the original handwriting to study shapes and joining before proposing a reading.

[Protocol](../experiments/E461_ALL_FIXED_TRACE_CONTEXTS_PROTOCOL.md), [summary](../results/E461/v1/summary.json), [audit](../results/E461/v1/independent_context_audit.json).
''',encoding='utf8');dump(Path('results/E461/retention_validation.json'),dict(status='pass_local_evidence_with_two_refusals',contexts=19,supported=17,nominal_gap_supported=19,refused_ids=[16,17],E456_primary_refusal_preserved=True,physical_units=False,manual_views=0));print(dict(sealed=seal('E461',report,'E461 all19local contexts retained:17support candidate,19beat nominal;ID1local support,IDs16/17refused for wrong-pose coverage.17fixtures/347136samples/339correlations audit pass. Next bounded paired original-shape views.',['tools/E461_context_plan.py','tests/test_E461_context_plan.py','tools/local_context_execution.py','tools/independent_local_context_audit.py'],'Fixed all19 local image evidence, no units and original refusal preserved',bindings)))
