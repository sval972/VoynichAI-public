# E653: explicit medical source view and a fixed token-budget comparison resource

Prospective after E651's complete lossless EXTERNAL_DEVELOPMENT index and E652's
saved-key diagnosis. Source acquisition/index counts are prior exposure. No
native fitting, language ranking, word-name search or new decoder. Original
E063/E377 dictionaries, witnesses, protected roles and all failed gates remain.

## Fixed transformation and provenance

Reuse the unchanged `normalize(surface,'Arabic')['AR_LETTERS']` in
src/corpus/control_views.py. It removes Arabic-named combining marks and tatweel,
retains accepted Arabic-named Unicode Letters literally, and rejects unsupported
characters. No NFC/NFKC, case/letter folding, transliteration, spelling repair or
additional script exception. Record exact function hash/Python/Unicode versions.

Apply to EVERY E651 WORD span in source order. This new source uses E651's
provisional word boundaries, not E055's original whole-verse segmentation;
that distinction must remain explicit. A full ledger retains raw text, original
span index/byte positions, status, result, every declared removed character's
original byte interval and every unsupported character. Empty projected forms
are separate from unsupported forms. Nothing is silently discarded from source.
Retain all raw-to-view collisions and occurrence support; no witness merge.

Construct two named development resources:

- MED_AR_LETTERS_FULL_V1: all accepted nonempty projected tokens/types/counts.
- MED_AR_LETTERS_SYSTEMATIC10000_V1: if N>=10000 accepted tokens, select sequence
  indices floor(i*N/10000), i=0..9999, frozen before projection outcomes. This
  spans the entire alphabetically organized work instead of selecting convenient
  words. If insufficient, record NOT_READY without changing the rule.

The 10000-token resource matches only the declared token budget of the earlier
GEN/EXO fitting sample. It does not equalize type count, alphabet, text history,
genre, word distribution, sampling or quality. Neither resource is a replacement
active dictionary or an independent validation/final corpus. Any actual fitting
and source-size/omission comparison requires a later registered experiment.

## Scientific checks and limits

Before corpus projection, qualify the adapter against independent literal
Unicode-character rules on1000seed653 strings, including Arabic letters/marks,
tatweel, other scripts/marks, joiners, composed/decomposed forms, unsupported and
empty results. Fixtures check original byte offsets, deletion provenance,
rejection, explicit merging and unchanged source. Freeze code before execution,
outputs before independent audit. No source-aware rule repair after outcomes.

After qualification audit, stream the complete E651 source index. Freeze all
outputs, then independently verify every ledger entry, literal character rule,
source byte interval, status, accepted sequence index, full type/count/raw-form
crosswalk and all10000systematic selections. Partial outputs are CENSORED and
never a complete vocabulary. No source-body retokenization, hidden exclusion,
dictionary matching against native material or morphology/translation claim.

Local CPU <=600s/phase, <=128MiB new artifacts; checkpoint each10000source words,
stop marker cache/E653_STOP_AFTER_CURRENT_BLOCK. No new download/package/GPU/
Azure, publication, contact or reset. Report plain-language question/approach/
findings/limitations/next; preserve failures, seal and commit locally. Use the
resource for fresh known-source/context/coverage tests, not a favorable native
reading or an extra clue chosen to rescue E650.
