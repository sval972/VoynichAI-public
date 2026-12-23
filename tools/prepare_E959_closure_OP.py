from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
a=io.read(io.BASE+'/independent_audit.json');x=a['analysis'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and x['questions']==74648 and x['reference_mask_visits']==2171624
draft='data/metadata/E959_report_draft.md'
text=f'''# E959 — Exact ranges preserve uncertain terminal roles and empty groups

21 October 2026. CLOSED P0 {a['P0']}; P1 {a['P1']}; prediction True.
SOURCE FREE. No manuscript or historical-source observation, H006 confirmation,
physical paragraph truth, language, key, sound, meaning or decipherment.

## Plain-language explanation

**Question.** If some paragraph boundaries are uncertain, can a future comparison
keep every allowed interpretation instead of silently treating unknown marks as
absent or selecting the interpretation with a pleasing score?

**Approach.** Use invented ordered records with integer scores, required/possible
boundaries and declared segment-size limits. One program calculates exact bounds
by a dynamic program; another tries every candidate partition. Keep the score
undefined when a comparison group is empty. Check attaining witnesses separately.

**Findings.** All74648 registered artificial questions agree exactly. For one
hand case, the single-required-boundary choice gives a positive2/3 contrast,
but other allowed partitions give values from-10/3 to3. Another allowed partition
leaves no nonterminal records, so that case cannot certify a robust sign. With a
different explicitly supplied artificial minimum segment length, the range is
2/3 to3 and all allowed partitions are defined. That restriction is an input
assumption, not a discovered fact or a constraint to impose on manuscript data.

**Limitations.** This qualifies a conditional mathematical calculation on small
ordered lists, not an annotation procedure, a probability distribution, confidence
interval or historical finding. The real meaning, completeness and reliability
of certain/possible boundaries remain unsupported. This line-score comparison
is not E002's token contrast or E037's reassignment statistic. Neither its binary
score grid nor these invented size limits can be calibrated from old manuscript
results to rescue them. Empty groups, impossible partitions and ambiguous signs
are different outcomes; none becomes zero evidence for a preferred mechanism.

**Next step.** Retain the exact algorithm for a future separately justified
boundary study ONLY after its physical inputs and score have independent support.
No native execution or source acquisition follows this PASS. H006 remains
physically unverified; E037/E329/E741 negative gates and E957's closed paragraph
branch remain unchanged. Before another methods extension, address a specific
remaining evidence gap; another artificial success alone is not decipherment.

## Exact target and proof scope

For terminal set K, k=|K|, terminal-score sum S, all-score sum T and n records,
D=(n*S-k*T)/(k*(n-k)) when0<k<n. k=n is undefined. The dynamic program stores
count and minimum/maximum S for each prefix endpoint and k. An edge is permitted
only when its length is allowed, its endpoint possible, and no required boundary
is skipped. Each increasing endpoint path is one allowed partition and vice versa.
Thus recurrence counts all partitions; at fixed k the coefficient of S in D is
positive. Comparing the per-k extremes gives the exact global ratio extremes.
Do not optimize sums across different denominators without retaining k.

The direct reference enumerates internal masks independently and checks boundary
inclusion and run lengths. Each output retains per-k counts/sum extremes, smallest
numeric attaining masks and reduced rational global bounds. The certificate
checker validates attaining masks/lengths/counts/sums, ratio aggregation, ties,
undefined status and robust-sign policy; reference agreement supplies completeness.
Certificate attainment alone does not establish how many partitions exist or
authenticate physical boundaries. Shared Fraction/JSON/hash/runtime assumptions,
one agent and no independent physical reader remain explicit limitations.

Finite universe n1..6, all binary score vectors/all ternary internal-boundary
statuses/four frozen length policies:74648 questions. Reference candidate-mask
range cardinalities sum2171624. That tally is accumulated by the shared worker
wrapper from each declared enumeration range, not an instrumentation counter
inside the reference loop or an OS execution trace. The reference source iterates
each such range without a loop break; exact output agreement is separately tested.

|State|Finite grid questions|
|--|--:|
|INFEASIBLE|{x['status_counts']['INFEASIBLE']}|
|UNDEFINED_ONLY|{x['status_counts']['UNDEFINED_ONLY']}|
|PARTIALLY_DEFINED|{x['status_counts']['PARTIALLY_DEFINED']}|
|DEFINED|{x['status_counts']['DEFINED']}|

Among DEFINED questions: POSITIVE10940, NEGATIVE10940, ZERO3772,
SIGN_NOT_IDENTIFIED12188. All other36808 questions have null robust sign.
These are counts of the declared finite universe, not frequencies or probabilities
of manuscript phenomena, independent replications, population power or effect sizes.

Six hand cases include exact ranges/attaining masks, a fixed partition,
undefined-only, infeasible and zero-valued-but-partly-undefined cases. Qualification
also checks344 small-grid questions/1256 candidate-mask slots, six offset/scale/
sign/negative-integer/reversal controls,26 input/spec refusals and16 corrupted
certificate refusals. Four complete fresh driver outcomes include an intentionally
wrong expected-count negative and a caught exception. Six real worker failure/
missing/deadline controls cover both positions; exact outer qualification has
four full outcomes and five failure/refusal cases. StrictJSON, duplicate final,
standalone success, complete write and strict reread pass. Owned partial controls
do not count as new original research partials.

## Artifacts, process and preservation

Separate retained A/B canonical row streams each26183768 logical bytes,
gzip963231 bytes. Logical SHA256:
{x['logical_stream_SHA256']}.
No uncompressed26MB file was created. Both stream hashes, byte counts, complete
input order/row coverage, raw stdio, PIDparent chains, source/config/frozen hashes
and actual child terminal receipts verified. Both scientific actors, controller
and checked stage guards0-ended; no pending reading intent. Config created once
at freeze and read by the qualified exact outer; no actual rerun or backfill.

259closed scopes/19 original P0partials; E901/E933 separate technical nonpasses.
All source/witness versions/checksums/uncertainty/frozen negative results/splits/
exposure logs/LFS/old-new commit map and old missing originals preserved.
47TRAIN28VAL26FINAL/exclusions unchanged. No corpus, image, rawsource, external
dataset, model, native score/calibration/training/role change, GPU/install/cloud/
push/publish/contact/reset. New artifacts/TEMP/cache projectlocal, existing
runtimes read-only. Structural fit is not translation. Research goal ACTIVE
towardabout1% allowance with finish/checkpoint reserve, latest24%remaining.

Protocol experiments/E959_UNCERTAIN_TERMINAL_ROLE_BOUNDS_PROTOCOL.md.
Final results/E959/v1/independent_audit.json.
Kernels tools/E959_bounds_A.py and tools/E959_bounds_B.py.
'''
io.local(draft).open('xb').write(text.encode('utf8'));io.write('data/metadata/E959_closure_plan.json',dict(utc=io.now(),P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],latest_state_text='## Latest E959 — exact conditional ranges for uncertain artificial partitions\n\nSOURCEFREE P0PASS/EXACT_TERMINAL_ROLE_RANGES_VERIFIED/True. DP/reference agree\non74648questions/2171624candidate-mask range slots; counts/witnesses/exactfractions\nchecked. Undefined-only/partial/infeasible distinct; no favored partition or zero\nimputation. Directrange-10/3..3 despitepositive2/3chosenpartition, emptygroupalso\npossible. Conditional tool only, not E002/E037/H006/native test or physicaltruth.\nreports/E959_UNCERTAIN_TERMINAL_ROLE_BOUNDS_REPORT.md. Two actors/controller0-ended,\ncomplete rows retained separately/gzip963231B each/no source-corpus-image access.',next_state_text='## Immediate next — resolve a specific evidence gap before more methods\n\nE959 conditional uncertainty calculation qualified; physical inputs still unverified,\nno native execution/admission. E957paragraph branch/E958mechanism locator closed.\nReview whether historical E002 code provenance can resolve E955\'s current-versus-\nexecuted-version uncertainty using saved metadata/Git commit mapping only, without\nold source bodies or rerunning statistics. No closed-native/threshold/source rescue.'))
print('E959 plain-language proof/range/undefined limitations report and closure plan prepared.')
