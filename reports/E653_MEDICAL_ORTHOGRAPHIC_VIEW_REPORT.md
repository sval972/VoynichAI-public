# E653: an explicit medical word view and fixed 10,000-token resource

## Plain-language explanation

**Question.** Can the new medical text be represented with the same character
rules as our older Arabic reference, while keeping every change traceable?

**Approach.** Reuse the existing rule for each recorded word candidate. Record
its original bytes and every kept, removed or unsupported character. Keep the
full resource and select10,000tokens at predetermined evenly spaced positions.
No selection is based on a favored manuscript word or model outcome.

**Findings.** All363,618source word candidates are accepted unchanged:
no characters are removed or unsupported in this source view. The full resource
has36,948literal types; the fixed10,000-token sample
has4,098. All entries and sample choices pass independent checks.

**Significance.** We now have a traceable medical development resource for
coverage and known-answer prediction tests. The sample gives a declared token
budget; it does not make two genres or dictionaries equivalent.

**Limitations.** This is one modern digital source with the previously recorded
edition/cleaning/accuracy/rights limitations. Its word boundaries come from our
explicit index, not certified manuscript glyphs. The whole work is development
material. No native comparison, word-name claim, language identification,
translation or active dictionary replacement occurs here.

**Next step.** Register a fresh controlled test that distinguishes vocabulary
coverage, partial-key compatibility and new-word prediction. Keep correct
assignments, unassigned letters, valid alternate readings and word meaning
separate; do not obtain confidence merely from a dictionary fit.

## Frozen view and source support

The adapter calls the unchanged E055
`normalize(surface,'Arabic')['AR_LETTERS']` function. It removes Arabic-named
combining marks and tatweel, keeps allowed Arabic-named Unicode Letters literally
and rejects unsupported input. It does not apply NFC/NFKC, case conversion,
letter folding, transliteration or spelling repair. Even canonical Unicode
equivalents need not be merged by this old rule; the fixtures preserve that fact.

The new source uses E651's WORD boundaries. E055's original whole-verse source
segmentation is not claimed to be the same corpus pipeline. Every one of
363,618source WORD spans has a ledger entry, original
byte interval/span ID and per-character disposition. Status totals:
{'ACCEPTED': 363618}. Character disposition totals:
{'kept_source_characters': 1592820, 'removed_source_characters': 0, 'unsupported_source_characters': 0}. Declared normalization-collision types:
0. Numbers, punctuation and software
markers remain in the original lossless index; they are not silently lost source.

|Development resource|Tokens|Distinct forms|Literal codepoints|
|---|---:|---:|---:|
|MED_AR_LETTERS_FULL_V1|363618|36948|36|
|MED_AR_LETTERS_SYSTEMATIC10000_V1|10000|4098|36|

Literal codepoints are representation units, not an established physical-letter
or phoneme inventory. Sampling uses exactly floor(i*N/10000),i=0..9999, over
accepted source-token order. Every selected token retains its original source
span, byte positions and raw form. Full/sample type counts, raw-form crosswalks
and first supports remain in compressed vocabulary files. The source's
alphabetical organization and systematic spacing are visible design choices.

Equalizing a10,000token budget does not equalize dictionary types, alphabet,
genre, period, source quality, sampling or true-word coverage. No causal genre
or language ranking is estimated. Both resources remain
EXTERNAL_DEVELOPMENT_ENTIRE_WORK; no independent validation/final sample is
manufactured from this work or a related version. E063/E377 fitting resources
and all earlier model alphabets stay unchanged.

## Checks and execution

Ten fixtures and1,000seeded synthetic strings agree with independent literal
Unicode-character rules, including byte offsets, empty/unsupported outcomes,
four-byte scalars, joiners, mark/tatweel deletion and damaged ledgers. Qualification
status counts:{'UNSUPPORTED_SOURCE_WORD': 864, 'ACCEPTED': 86, 'EMPTY_PROJECTED_FORM': 50}. These are software questions, not linguistic rates.

Source outputs freeze before an independent streaming audit. Every input WORD
has exactly one matching ledger row; every conversion, disposition, accepted
sequence position, type frequency, raw-form crosswalk and all10,000sample choices
are recomputed without importing the adapter or old normalizer. All source
identities/roles and complete-source counts agree. Producer37.01s;
source audit23.23s. Unicode15.1.0and exact function
hash are bound. No new package or source download.

All four monitored stages finish cleanly without physical storage events. Raw
sources, failed versions/results, native/protected text and closed image gates
remain. No native fitting, GPU/Azure, publication/contact or reset.

[Protocol](../experiments/E653_MEDICAL_ORTHOGRAPHIC_VIEW_PROTOCOL.md),
source audit,
source summary.
