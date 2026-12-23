from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E237/v1');v=load(O/'validation_v2.json');s=load(O/'summary_v2.json');source=load(O/'source_summary.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E237_iid_emission_qualification_v2.py')
assert s['joint_surrogate_qualification'] and (v['fixtures'],s['short_graph_records'],s['old_disabled_records'],s['long_numeric_records'])==(77,23256,11628,12)
guards=[check_guard(t) for t in ('E237_iid_emission_qualification_v1','E237_independent_iid_emission_qualification_v2')]
failed=load('logs/storage_resume_2026_10_03/E237_independent_iid_emission_qualification_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
p=Path('reports/E237_IID_CODE_EMISSION_QUALIFICATION_REPORT.md');assert not p.exists()
p.write_text(f'''# E237 — Adding an explicitly approximate glyph-choice model

2026-10-04. All seven mathematical qualification gates pass after a registered verifier-only correction. No actual-cipher recovery experiment has been run with this factor.

## Question and construction

Our component and character scores omit how often an encoder chooses each glyph spelling for a letter or pair of letters. The preserved Greshko v2 source chooses from six card tables with counts 28, 14, 11, 11, 7 and 7. It draws without replacement from a shuffled deck, refills it, rejects unsafe bigram spellings and uses the last attempt after a 10,000-attempt fuse.

The qualified surrogate draws tables independently with replacement. For one-letter components it sums the probabilities of all tables yielding the same glyph. For two-letter components it conditions on eventually selecting a safe table pair. Each graph edge gets the resulting exact P(glyph | component), in addition to its existing positive character/component/boundary factors. These are normalized emission rows, but they do not supply a text-length/stopping model or a calibrated posterior. Selection still maximizes one path, rather than the total mass of all paths producing one text.

## Qualification results

All **77 fixtures** pass. An independent literal-path audit checks **23,256 short graph results** across 323 constructed token queries, three context profiles, two context orders, three boundary-loss rates and enabled/disabled component and emission factors. It enumerates **373,536 paths**, including exact best-path lexical extrema and selected-string combined mass. All **11,628 emission-disabled records** reproduce the prior qualified sparse graph. Positive emission factors preserve possible paths and reachable histories. Twelve length-100/500 cases have independent forward numeric and selected-mass checks; independent full lexical extrema for long cases remain unqualified.

The audit independently rebuilds the original CSV catalog and AST-only card constants. All **552 component rows** (23 unary and 529 binary) normalize exactly, with **18,848 glyph/component entries**, on exactly the unchanged supplied v2 book. The smallest IID raw bigram acceptance probability is **283/507**; the largest is one. For the IID surrogate, the worst 10,000-attempt unsafe fallback probability is (224/507)^10000, certified <=2^-1000. This bound does **not** apply to the original dependent deck.

Finite-cap formulas match exhaustive one-, two- and three-attempt examples. A separate two-card example makes the approximation explicit: independent draws give probability 1/4 to AA, while drawing both cards without replacement gives zero. Normalized rows and a tiny IID fuse tail do not remove that difference.

## Preserved setup failure and correction

Verifier v1 finished the short graph checks, then failed with a missing unigram_alpha_k lookup. I had incorrectly assumed the excluded letters were J/V/W. The preserved encoder instead replaces J→I, K→C and W→UU. Production already uses the correct E201 active rows, so no model, primary output, query, rate, gate or probability was changed.

The original failure log, guard, progress, verifier and registration remain preserved. The registered v2 verifier extracts the replacement rule from the source AST, independently checks the declared alphabet and re-runs the full unchanged audit. All primary artifact hashes were frozen in the amendment before that run. This is a verifier setup repair, not an outcome-selected decoding change. [Amendment](../experiments/E237_verifier_amendment_v2.md).

Guarded primary {guards[0]['seconds']:.2f}s, corrected audit {guards[1]['seconds']:.2f}s. The failed audit also had no new storage events. Prior sealed artifacts remain exact. No source passages, E233 outcomes, native/CAL/FINAL data, new download, GPU, Azure, reset, publication or researcher contact entered the experiment.

## Next step and historical limits

Register a supplied-key test that changes only the emission factor against the normalized E235 baseline. Count improvements, regressions and all wrong-profile/shuffled controls. Any hidden-key adaptation must first qualify its key-dependent factors. This modern constructed code remains a practice family; neither its fit nor a reading under a supplied key establishes how Voynich was written.

Source attribution: Michael A. Greshko (2025), _The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext_, [original publication](https://doi.org/10.1080/01611194.2025.2566408). Implementation deductions here use the [preserved pinned source](../data/raw/LR007_naibbe/v2_sources/07_naibbe_v2.py); its license and copyright notice remain intact.

## Plain-language explanation

**Question.** If a coding system can spell the same letter several ways, should our score consider how often each spelling is chosen?

**Approach.** We added that probability in a simplified version of the preserved encoder. We checked small examples by listing every possible reading and rebuilt the probabilities independently from its tables.

**Findings.** The calculations agree throughout the tests. Every letter or letter-pair has a complete probability distribution over its allowed spellings.

**Limitations.** The original encoder's card draws depend on earlier draws; our simplified version treats them as independent. We have not yet tested whether this improves decoded text, and neither version is established as Voynich's coding system.

**Next step.** Run a separately registered practice-text test with the key supplied, preserving failures before considering a hidden-key version.

[Protocol](../experiments/E237_iid_emission_protocol_v1.md), [corrected audit](../results/E237/v1/validation_v2.json), [source probabilities](../results/E237/v1/source_emissions.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,failed_verifier_preserved=True,IID_not_actual_deck=True,no_actual_cipher_or_native_recovery_claim=True))
note='E237 IID emission surrogate qualified after verifier-only alphabet correction:77fixtures/23256literal graph records/373536paths/11628old-disabled matches/12longnumeric/552normalized source rows exact. Original failed verifier preserved; IID not original finite-deck likelihood or recovery.'
paths=['src/statistics/iid_code_emissions.py','src/statistics/iid_emission_channel_graph.py','tests/test_iid_code_emissions.py','experiments/E236_normalized_unknown_key_design_brief.md','experiments/E238_iid_emission_known_key_design_brief.md','tools/update_E235_audit_milestone.py','logs/E235_audit_milestone_state.json','logs/project_state_archives/PROJECT_STATE_pre_E235_audit_milestone.md','logs/project_state_archives/ROADMAP_pre_E235_audit_milestone.md']
n=seal('E237',p.as_posix(),note,paths,'exact IID emission surrogate math only; finite-deck and stopping differences, failed verifier and correction explicit')
print(dict(status='sealed',paths=n))
