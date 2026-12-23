from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for n in ['preregistration','input_freeze','output_freeze','path_api_amendment_v2']:bindings.update(load('data/metadata/E611_'+n+'.json')['bindings'])
verify_bindings(bindings)
for tag in ['E611_EIGHTEEN_INPUT_PREPARATION_V2','E611_EIGHTEEN_ORDINARY','E611_EIGHTEEN_FORMAL_UD','E611_INDEPENDENT_EIGHTEEN_AUDIT']:check_guard(tag)
a=load('results/E611/v1/independent_eighteen_observation_audit.json');o=load('results/E611/v1/ORDINARY/summary.json');u=load('results/E611/v1/FORMAL_UD/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_questions_processed'];report=Path('reports/E611_EIGHTEEN_OBSERVATION_NATIVE_REPORT.md');assert not report.exists();report.write_text(f'''# E611: eighteen-observation native tests

## Plain-language explanation

**Question.** Do candidate letter rules that fit twelve word observations also
fit eighteen, with six more independently ranked training word types added?

**Approach.** We kept the original dictionaries, alphabets and all uncertain
transcription alternatives. Earlier proved failures remain failures when more
requirements are added. Old positive keys were checked without freezing unused
letter guesses; none of those saved keys alone supported every new observation.
We searched unresolved ordinary-code cases and, separately, codes required to
be globally unambiguous at the formal-label level.

**Findings.** Both phases considered all512 questions. The ordinary phase gives
30 possible,216 impossible,266 unknown. The formal-unambiguity phase gives
22 possible,224 impossible,266 unknown. In the fixed word-proposal subset,
ordinary search leaves eight unresolved cases; formal-unambiguity rejects all
224 supplied cases, including two that fit twelve observations. A separate
registered table analysis addresses the eight ordinary unknowns.

**Limits.** Unknown means the available search did not settle the case; it is
not failure. Native base cases with no supplied words have eight ordinary fits
and248 unknowns; all256 formal-UD base cases are unknown. Fewer saved positives
than in the twelve-observation run does not prove the other base families
impossible. None of the fitted words has a verified manuscript meaning.

**Next.** Combine the separately audited complete-branch table analysis with
these outcomes, then examine which observations actually conflict. Preserve
ordinary and formal-UD questions as different models and keep broader language,
encoding and transcription alternatives open.

## Design and distinct result types

E610 supplies272 original models,512 questions and538 lineage references. Every
eighteen-group predicate preserves its twelve-group prefix and old equations;
known supplied equations extend to eighteen while blind queries stay empty.
The E613 qualified adapter checks all authenticated earlier ordinary/formal
certificates and negative premises. A failed key is NEEDS_SEARCH, never negative.
Known supplied teacher keys are not passed into blind or fresh search.

Ordinary positive-existence computation uses256 E600-qualified pattern classes:
108 classes transfer216 completed negatives;148 classes freshly search296
questions via E598 on the exact auxiliary capacity. Original counts are always
recomputed after transport. This bridge does not preserve UD or full-key counts.
No fresh ordinary negative class was found, so its preregistered independent
negative confirmation branch was not needed.

The formal phase transfers222 authenticated negatives and directly checks290
remaining questions on the original full alphabets with E607. All272 models
meet its fresh-atom completion scope. No alphabet classes or old key restrictions
enter that search. All512 questions in each phase are recorded, including266
UNKNOWN results per phase. All fixed-map formal questions are negative; the
only new formal negatives versus the twelve-group results are the two formerly
possible conditional cases. No formal native-base exclusion follows.

Known supplied controls:16 possible in both phases. Blind known controls:6
possible/10 unknown in both. Native bases:8 possible/248 unknown ordinary,
256 unknown formal. Fixed native questions:216 impossible/8 unknown ordinary,
224 impossible formal. Lineage duplicates remain explicit and are not independent
observations or language scores.

## Audit and preservation

Forty scientific fixtures pass. The independent auditor reconstructs premise
coverage, exact prefixes/equations, source-alphabet patterns, auxiliary domains,
all transported original certificates and counts. Formal partial/full keys are
checked by SP and the independent product automaton, including saved fresh-
singleton completions. All five gates pass; no known teacher is rejected and
no old complete negative becomes positive. Ordinary counts are unrestricted
P(D-s,M-s), never total formal-UD counts; fresh-singleton figures are lower bounds.

Ordinary body {o['seconds']:.6f} seconds; formal body {u['seconds']:.6f} seconds;
audit body {a['seconds']:.6f} seconds. Phases overlap; these are descriptive
timings, not a controlled performance comparison. All terminal guards are clean.
The first preparation wrote all data but failed saving its freeze receipt because
the output helper requires a Path. Original code/log/guard/data are preserved;
V2 repairs the receipt API/guard references without regenerating data, changing
models or discarding a research outcome. All V2 source hashes are verified.

No additional corpus or image input, held-out exposure, Azure, publication,
researcher contact, language identification, physical glyph result or decipherment.
Formal structural fit is not translation or a universal human readability rule.

Sources: [protocol](../experiments/E611_EIGHTEEN_OBSERVATION_PROTOCOL.md),
[audit](../results/E611/v1/independent_eighteen_observation_audit.json),
[ordinary summary](../results/E611/v1/ORDINARY/summary.json),
[formal summary](../results/E611/v1/FORMAL_UD/summary.json).
''',encoding='utf8');dump(Path('results/E611/retention_validation.json'),dict(status='pass_eighteen_observation_ordinary_and_formal_native_checks',all_complete=True,questions=1024,questions_per_family=512,fixtures=40,ordinary_counts=a['best_counts']['ORDINARY'],formal_UD_counts=a['best_counts']['FORMAL_UD'],no_language_or_decipherment_claim=True));print(seal('E611',report.as_posix(),'E611all1024eighteen-group checks audited:ordinary30P/216I/266U,formal22P/224I/266U;allfixedformal cases excluded, ordinary eight conditional unknowns left for separate table analysis.',[],'Eighteen-observation ordinary/formal-UD checks with qualified proof reuse; original sources and repair preserved',bindings))
