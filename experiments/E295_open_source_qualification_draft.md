_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E295 prospective draft: exact open-source spelling evidence

UNREGISTERED PLANNING DRAFT. Written while E294 runs. No producer, fixture or reference has been executed. Register a finalized protocol and freeze implementation/input/runtime hashes only after E294 completes its independent audit and the next intervention is selected. The existing E294 protocol/design brief/proof note and all earlier negative results remain unchanged.

## Scope and rationale

Qualify the prospective reverse source/spelling automaton against exhaustive independent forward original-and-labelled-path enumeration. Evidence and expected writing counts are the objects of interest; no word mode, parameter fit, recovery threshold, historical/native corpus or language identification is involved. The source is a supplied stopped order-two model; copy identities and marker units are supplied. This stage removes finite dictionary enumeration in inference but does not solve unknown Voynich values.

Use exact Fraction arithmetic. Fixed rule weights are rational, not learned log weights. Reject malformed source rows, zero EOS, invalid bounds/rules/units and floating inputs. No beam, target length, dictionary restriction, path maximization or underflow-to-zero fallback. Explicit action/growth resource exceptions preserve incomplete status. Keep the qualified old UnicodeEOSWordSource unchanged.

## Fixed source-free material

Two source word-count fixtures with alpha=1/10, ordertwo:

1. `{a:7,b:2,ab:4,ba:1,aab:3}`.
2. `{a:1,b:6,bb:5,aba:4,baa:2}`.

Four existing E285 channel cases, preserving their units/spellings/rational weights/background and consumption boundtwo. Every observation over `abxy` of lengths0..3 is included:85 per source/channel pair,680 comparisons. Independently enumerate originals over `ab` of lengths0..2*m for each observation of lengthm, including the empty original. This gives69,224 whole-original probability/path terms across the680 comparisons. Bound2*m is derived from the observed length and positive emissions, not a provided true original length.

Separate fixtures include empty/one/two-character EOS factors, source context variations, literal/rule/background collisions, every failure-link output over all binary strings through lengthsix, rules that emit a nonmatching unit but still enter normalization, composite emissions, Unicode source characters, no-rule/no-unit cases, zero support, exact moment conservation, disabled-moment equality and both resource caps. The prospective unit-test file currently has16 named tests; verify the frozen count during registration rather than alter it silently after execution.

Add one declared boundthree overlap case before registration if needed to test a maximum-length rule: units(x,xy,xx), rules(a→x,ab→xy,aba→xx,ba→x), weights(1,2,3,4), background1/5; observations('',a,ab,x,xy,xx), both sources. This is12 extra comparisons with exhaustive originals through3*m. All alternatives enter, including prefix-overlap and nonmatching emissions. It is part of the prospective draft, not a response to an observed failure.

## Producer and independent reference

Producer `src/statistics/reverse_open_spelling_evidence.py` constructs reversed-pattern automaton state and canonical head context. It propagates summed exact source potentials and normalized writing actions, plus first-moment numerators. It returns evidence, length posterior, rule/background/literal counts and opportunity-context counts, with no original mode.

Independent `tools/E295_forward_reference.py` creates source probabilities directly from padded forward count tables and enumerates complete original strings. For each original/observation it enumerates all compatible labelled writing paths with full available-rule denominators. It imports no reverse producer, automaton, potential, state-aggregation or source-probability routine. Keep its code frozen separately before its audit run. Reference runtime is not an external replication; same declared model inputs and internal authorship remain limitations.

On every observation compare exact rational evidence, full length posterior, every rule/background/literal count and all opportunity contexts; exact zero support must agree. Check action counts=sum(context counts) and consumed canonical length=sum(length posterior*length). Compare moment-enabled and evidence-only producer execution exactly. Preserve all680+12 probability vectors and source fixtures/code/runtime bindings before an independent verifier reconstructs them.


For each proposed rule in the four boundtwo cases and each source, evaluate central differences in log evidence at raw(a,aa,x,xx,xy) when supported. Use h=1e-5 and exact rational encodings of lambda*exp(±h); compare with expected chosen-count minus availability-normalization count. Absolute tolerance1e-6. Report the actual number of supported derivative comparisons and retain unsupported cases as such. Finite differences are approximate checks; all main rational evidence/moment comparisons remain exact. No M-step or source fitting is added.

## Proposed predictions and operations

Draft gates to freeze before any execution:

1. Every registered fixture passes, every observation completes within declared caps, and all producer/reference exact evidence and moments agree.
2. Source normalization/boundary/tail and action/consumed-length conservation checks agree, including zero and collision cases.
3. All supported central-difference rule scores meet1e-6 and evidence-only/moment-enabled probabilities agree exactly.
4. Bounded operational gate: producer mathematical calculation<=300seconds, working set<1GiB, each observation<=100,000 action states/1,000,000 growth states. Independent audit hard cap900seconds, no cap mistaken for support failure. A time/resource failure is retained; do not relax gates after seeing outputs.

Use local CPU, all temporary/cache/output files under the project, actual-PID storage guard, whole-observation checkpoints and a plain-language report. Announce duration/storage/checkpoint plan before launch if planned runtime is several minutes or more. No Azure/GPU resource is yet justified. No native/protected text, new downloads, unknown-key search or publication. A successful source-free result permits a separately registered realistic resource pilot; it does not permit historical/native use without that pilot and an explicit new model comparison.

## Plain-language explanation

**Question.** Does the proposed calculation correctly include words that are absent from a dictionary?

**Approach.** Compare its shortcut with a slow method that lists every possible short original and every way it could be abbreviated.

**Findings.** None yet. This is a draft prepared before running either method.

**Limitations.** These artificial examples supply the language model and character meanings. Passing them would validate calculations, not decipher Voynich.

**Next step.** Finish and audit E294, then freeze and run this qualification if it is the selected next intervention.
