# E675: a fixed-chunk reader cannot satisfy this authentic paired-source contract

## Plain-language explanation

**Question.** Could replacing every recorded cipher code with one fixed output
chunk reproduce the paired answer lines, even with empty chunks and shared values?

**Approach.** Count each cipher code and answer character in every paired line.
Fixed replacements would have to satisfy consistent counting equations. Check
two explicit answer views and two fixed arithmetic systems, retaining every
source row and independently verifying any contradiction.

**Findings.** All four checks produce exact contradictions within the first97
body-line candidates. The proof survives both retaining punctuation/case and
keeping letters with a fixed limited case fold. No longer chunk limit, larger
dictionary, homophone allowance or null output can fix this particular contract:
those restrictions were already relaxed in the test.

**Significance.** Before training on the published answers, we know this simple
reader contract is insufficient. A known deciphered manuscript can expose
model/representation assumptions; a structural failure is not evidence that
a document lacks language. This is useful calibration, not a Voynich reading.

**Limitations.** The result jointly assumes recorded-code units, fixed chunks,
physical-line pairing and the chosen literal answer views. Contextual signs,
line-boundary shifts, notation or editorial changes could contribute. It does
not identify which cause explains the mismatch or prove the whole historical
cipher has no constant part. Both views/primes reuse the same exposed work.

**Next step.** Qualify the supplied published symbol/code/value bridge and
contextual operations, then check source-faithful answer correspondence.
Keep supplied-key reconstruction distinct from recovery. Do not enlarge an
uninformed decoder or remove troublesome lines to force a fit.

## Complete registered matrix

|Answer view|Prime|Rows processed before proof|Output-character witness|Nonzero source-row coefficients|
|---|---:|---:|---|---:|
|NONLAYOUT_LITERAL_V1|101|97|':'|84|
|NONLAYOUT_LITERAL_V1|1009|97|':'|85|
|LETTER_LITERAL_FOLD_V1|101|97|'a'|84|
|LETTER_LITERAL_FOLD_V1|1009|97|'a'|85|

All1769body pairs and136distinct recorded code columns remain in the input.
Catchwords stay separately retained in E674and are not fitted as independent
body observations. Each certificate references original pairs from pages1–6.
An early proof excludes the full conjunction: later rows cannot repair a
contradiction already implied by a subset. No favorable subset or output
character was selected after the result; elimination uses fixed row/column order.

NONLAYOUT_LITERAL deletes only Unicode whitespace; LETTER_LITERAL_FOLD keeps
categoryLletters and applies only A..ZandÄÖÜfixed substitutions. It preservesß
and other letters without NFC, casefold or contextual lowercase. Answer
notation's letters remain literal characters, not certified German words.
Every kept/folded/deleted codepoint has a raw byte-origin ledger:172624origin
records across the two overlapping views. Neither view edits original sources.

## Exact mathematical scope

If integer chunk-count matrixXexists, source countsAand answer countsBmust
satisfyAX=Bover integers, hence over each declared prime field. A saved
coefficient vector cancels every one of136source-code columns but leaves a
nonzero answer-column residue. This is a directly checkable impossibility
certificate for the assumed integer contract. It does not rely on a language
model, dictionary completeness, search failure or approximate numerical rank.

Passing this modular relaxation would not prove integer/nonnegative count
feasibility, actual string assignments, order agreement or a decoded key. The
method explicitly labels that limit; no such positive native inference occurs.

## Qualification and audit

Sixteen fixtures,4096finite cases and256constant-chunk controls pass independent
checks. Small-case exhaustive enumeration inspects155858assignments, with no
disagreement. The controls include nulls, shared values and multi-letter
outputs under both explicit projections; none is falsely excluded. A known
four-line contextual-repeat construction is correctly incompatible with the
constant contract. That fixture is not a claim about Voynich.

Input audit replays all source pairs, code-count columns, both character views,
byte origins, alphabets and matrices. Every negative certificate is checked
against all source columns and the exact answer residue without importing the
elimination producer. P1/P2/P3pass. Code/qualification/input/matrix freezes
precede the declared evaluations. Six monitored CPU stages finish in seconds,
physically clean, with no logical repair or computational censor.

Whole authentic work is exposed DEVELOPMENT. No new source/image, native/
protected exposure, LM/training, recovered key, language ranking, GPU/Azure,
download/install, publication/contact or reset. No automatic contextual reader
is adopted merely because the constant contract fails.

[Protocol](../experiments/E675_AUTHENTIC_CONSTANT_CHUNK_NECESSITY_PROTOCOL.md),
all proof references,
qualification audit.
