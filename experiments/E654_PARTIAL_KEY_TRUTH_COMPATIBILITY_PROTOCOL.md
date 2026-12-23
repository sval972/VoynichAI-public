# E654: partial assignments versus known truth and arbitrary completion

Retrospective after E650/E652, no new decoder, candidate search or native data.
E652 proves ambiguity between selected complete keys; some differences involve
a previously unassigned generating unit. It does not establish that every
completion of a returned partial key is wrong. Resolve that distinction directly.

Use all67 saved positive partial keys, exact E644 teacher full keys and original
models/hints. Evaluate two fixed agreement questions: can the partial key extend
to the complete teacher key, and can it extend to a full key agreeing with the
teacher on every unit actually present in the42generating words?

The decision is a literal injective-union check, not a word/key search. A bound
requested unit with a different code is UNIT_DISAGREEMENT. A requested teacher
code already owned by a different bound unit is CODEWORD_OWNERSHIP_CONFLICT.
Preserve the explicit conflicting assignments. Otherwise merge the requested
teacher bindings and fill remaining units with the first unused original-domain
codes (length then original alphabet order). Original D=sum(A^ell),ell1..L;
completion count P(D-|union|,M-|union|). No unique key/probability claim.

The new extension deliberately uses oracle teacher assignments and cannot be
called recovered information or substituted for the old first witness. Verify
its full key, original model/hints and all intended true-raw equations in the
observed-agreement case. A conflict excludes only agreement with this teacher
restriction within this one partial cylinder, not its ordinary word-fit family,
any language or the actual manuscript. Existing positives/gates stay unchanged.

Classify original saved partial maps into fully recovered observed teacher
mapping, compatible but incomplete, or contradicted observed mapping. Preserve
agreement with unobserved full-teacher padding separately. Neither consistency
nor oracle completion resolves ambiguous word meanings under a non-UD code.

Before saved traces, qualify all43 injective partial keys on two units and six
a/b/L2 codes, all30full teacher keys and all4requested-unit subsets:5160questions.
Independent enumeration of all30full keys must verify existence, exact counts,
returned completions and conflict witnesses. Fixtures include ownership across
an unrequested unit, same-unit disagreement, unassigned observed unit, empty
requested set and malformed domains. Freeze outputs before independent audits.

Then all67original positive queries/two agreement questions(134) must be covered,
or report explicit partial coverage. Frozen code/input/output and independent
literal audits, plain-language report, preserve old scores and failures. Local
CPU <=600s/phase, <=128MiB, checkpoint per query, stop marker
cache/E654_STOP_AFTER_CURRENT_QUERY. No native/protected/image/word-view change,
GPU/Azure, publication/contact/reset. This closes the interpretation issue;
return to independent evidence/fresh prediction tests rather than key-padding
tuning or another decoder rescue.
