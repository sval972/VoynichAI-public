from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E186/v1');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');p=Path('reports/E186_SOURCE_FREE_LEARNABILITY_REPORT.md');assert not p.exists()
t='''# E186 — Simple symbols learn; changed geometry remains difficult

2026-10-03. An adaptive engineering diagnostic using invented images and opaque symbol IDs. No manuscript translation or historical glyph claim.

## Question, fixed training and results

E177's historical practice reader failed its registered performance predicates. E186 asks whether the same coarse local and recurrent architectures can learn a much simpler visual task with certain answers. Four invented symbols use separate horizontal bands, without assigning them sounds or language. FIT contains24wide-spaced sequences (52reference labels); two probe sets contain all64ordered triples (192labels each), with full target sequences disjoint fromFIT but shared symbols/substrings. One probe uses training-like width and spacing; the other changes both width and gaps. There are11white and11artificial-noise empty controls.

Two fixed Adam rates .01/.001 for each architecture share initialization within architecture. All four arms run300rounds/14,400updates each, using onlyFIT and matched white empty images. The endpoint is fixed, with no probe-driven fitting or checkpoint selection. RealCTCloss is normalized by target length and emptyloss by frames with coefficient4. Parameter counts are4688recurrent and4704local; architecture/initialization differences prevent a pure causal recurrence comparison. Greedy decoding only.

| Arm | Set | Lines | Reference labels | Edit errors | CER | Exact lines | Empty decodes |
|---|---|---:|---:|---:|---:|---:|---:|
'''
for arm,groups in s['arms'].items():
 for role,z in groups.items():
  cells=[str(z[k]) for k in ('lines','reference_labels','edit_errors')]+['n/a' if z['CER'] is None else f"{z['CER']:.9f}"]+[str(z[k]) for k in ('exact_lines','empty_decodes')];t+='| '+arm+' | '+role+' | '+' | '.join(cells)+' |\n'
t+='''
All four arms pass their registered joint predicate:24/24FIT exact, wide-probe CER<=.05 and all white empty controls decode empty. Three arms read all64wide probes exactly; recurrent.001 makes2edits over192labels. All noise controls also decode empty, a fixed secondary observation rather than a test of real blank paper.

Changing geometry increases errors to46–59over192labels (23.96–30.73%), with17–27of64lines exact. Lower rate does not uniformly improve this stress test: recurrent.001 is better than recurrent.01, while local.01 is better than local.001. These are all reported outcomes, not a selected recommendation based on CAL. Width and gap changes are combined, so this does not isolate their separate effects.

## Verification and interpretation

31scientific fixtures pass. Independent construction verifies174rasters/features. Separately written derivative and Adam formulas replay all57,600updates, saved losses/norms and all16full parameter/moment/step checkpoints bit-exactly. Seed initialization and low-level CTCgradients are shared qualified primitives; replay is not a second independent RNG or a full second derivative engine. Separately explicit CTCgraph sums check1,392reference/selected probabilities, greedy/editmetrics and all predicates against the frozen1e-10probability tolerance. Guards report no new storage errors; training took about60seconds, shorter than the conservative advance estimate.

The numerical reader can learn this simple known-answer task at both rates. That weakens a claim that E177failed simply because learning is impossible in this implementation. It does not explain E177's actual failure: narrow idealized band symbols, short lines and certain labels differ substantially from handwriting, support masks, uncertain glyphs and long historical lines. The geometry stress failure motivates source-faithful geometry checks, not fitting or selecting on already exposedCAL. White/artificial-noise refusal does not certify real paper refusal. No native/global corpus, historical pixels or new external sources were used. OriginalE177failure and E174poorCAL results remain unchanged.

## Plain-language explanation

**Question.** Can our image-reading software learn easy symbols whose correct answers we know?

**Approach.** We invented four simple shapes, trained on short strings, and asked the readers to read new strings. We also changed the shapes' widths and spaces and showed them blank images. We checked every training step independently.

**Findings.** All four readers learned the easy task, and almost all new strings with familiar spacing were correct. Changing width and spacing caused many mistakes. The basic learning machinery works on this task, but its reading is sensitive to how the image is laid out.

**Limits.** These shapes are much easier than real handwriting. Passing this test does not mean we can read Voynich symbols or that any sound, word or language has been identified.

**Next step.** Preserve these results and investigate geometry before more historical reader optimization. In the structural research lane, first qualify nested line/page repetition controls with invented texts, then separately register a TRAIN-only manuscript test that distinguishes line vocabulary from immediate word order.

[Protocol](../experiments/E186_source_free_learnability_protocol_v1.md), [validation](../results/E186/v1/validation.json), [complete metrics](../results/E186/v1/summary.json), [next design](../experiments/E187_design_brief.md), [E177negative result](E177_RECURRENT_FIT_REPORT.md).
'''
p.write_text(t,encoding='utf-8');lines=[x.split('|')[1:-1] for x in t.splitlines() if x.startswith('| ') and not x.startswith('| Arm')];assert len(lines)==20
for line,(arm,role,z) in zip(lines,[(arm,role,z) for arm,groups in s['arms'].items() for role,z in groups.items()]):
 cells=[str(z[k]) for k in ('lines','reference_labels','edit_errors')]+['n/a' if z['CER'] is None else f"{z['CER']:.9f}"]+[str(z[k]) for k in ('exact_lines','empty_decodes')];assert [x.strip() for x in line]==[arm,role]+cells
for link in re.findall(r'\]\(([^)]+)\)',t):
 if '://' not in link:assert (p.parent/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_and_table_audit_sha256=sha(__file__),rows_verified=20,numeric_or_na_cells_verified=120,scientific_verifier='tools/verify_E186_synthetic_learnability.py'));print(dict(report=p.as_posix(),rows=20))
