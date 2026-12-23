# E682: a conditional black-caption supplied relation, with all white text retained

## Plain-language explanation

**Question.** If we explicitly read the black text instructions in the printed
key's captions, do they agree with our original source-guided table labels?

**Approach.** Separate every label operation by its exact declared color and
painting state. Keep white text and uncertain operations in the evidence.
Compare the black-caption text with the labels frozen before earlier key joins.
Use only matching source rows and the already proved single font alias.

**Findings.** All78label operations are accounted for:75black and3white. All35
value rows match under the black-caption instruction view. The original
all-text view still passes32and fails the three umlaut rows. The new conditional
relation has79mapped chart codes: grlgainsÜ, nogainsÖ, and femgainsÄalongside A.
No existing supplied value is removed.13populated chart entries remain unmapped.

**Significance.** This makes a clear source-format assumption testable and
reviewable, rather than quietly deleting inconvenient characters. The umlaut
values come from the already printed key and frozen labels, not German answers.
Adding an alternative may make a formerly unique reading ambiguous; that is
better uncertainty accounting, not automatically better prediction.

**Limitations.** The channel is defined by nominal black-fill instructions.
It does not prove visibility, no occlusion, physical glyph identity or that
white text has no effect. The ordinary font remains unembedded. Existing strict
gates/results remain unchanged. No ciphertext-body or answer scoring occurred.

**Next step.** Register a fresh reader comparison using this conditional source
relation. Freeze source outputs first, retain every abstention/mismatch and
measure loss of uniqueness as well as compatibility. No blind-discovery claim.

## Two explicit source views

|Property|Original all-extracted text|Black-fill instruction view|
|---|---:|---:|
|Caption cells retained(header+35values)|36|36|
|Source operations retained in evidence|78|78|
|Qualified value rows|32|35|
|Unknown operation channels|Not a color selection|0|
|Extra bars|Included in labels|3white instructions retained separately|

BLACK_FILL_INSTRUCTIONrequires mode0, fillalpha1, qualified Normalblend/no
softmask, and exactDeviceGray0orDeviceRGB(0,0,0). WHITE_FILL_INSTRUCTIONuses
corresponding exactwhite values. Anythingelse, including missing decoding,
censors the row. No threshold, CMYKconversion, stroke/invisible-mode inference
or sourceglyph substitution. Ordered black strings are compared using the old
E676whitespace-only label gate. No sourceword/punctuation normalization changes.

White operations are excluded from the black-caption string by this explicit
definition, not because E681proved them invisible(it did not). All rawpieces,
colors, paintrefs, strictcell text and original label statuses remain saved.
The conditional instruction view is compatible with the already source-guided
table annotation, but remains a documentary interpretation rather than a fresh
blind visual transcription. E676two-cropbudget stays closed.

## Exact source relation changes

|Cipher chart code|Previous E680values|Conditional E682values|Published row|
|---|---|---|---:|
|fem|A|AorÄ|1and2|
|grl|Unmapped|Ü|23|
|no|Unmapped|Ö|17|

All other semantic values are unchanged. The previously qualified niUalias
remains the only cross-font link. Same-font joins and direct alias extension
reuse frozen code unchanged. No emptyglyph filter, capitalexception, logogram,
punctuation or semantic guess. The result preserves120chartpairs:79mapped,
13populated/unmapped and28empty. A/Äis explicit ambiguity, never an automatic
choice based on neighboring German words or an answer score.

The source values/row/glyphreferences are all retained in the conditional
keyrows and bridge. A typed manifest binds the payload and its instruction-view
assumption, the retained all-text failures2/17/23and the original evidence.
It must accompany any later reader run; the79entries are not unconditional
physical-reading ground truth. Both source editions and strict key remain intact.

## Qualification, audit and bounds

Eighteen fixtures and2048seed682artificial cases test exactgray/RGBchannels,
intermediate colors/opacity, unsupported modes, softmasks, missing decoding,
operation order, strict-label preservation and unknowncensoring. A focused case
shows a retained whitebar can leave strictmatching false and conditional
blackcaption matching true, without calling the bar invisible.

Independent audit imports neither producer caption helper, table join nor
alias extension. It checks all2048cases, all36sourcecells/78paint records,
every conditional/strict labelgate, all120same-font chartentries and the single
alias addition using direct source-row/value lookup. It confirms exactly the
three semantic differences and preservation of every old supplied value.
P1complete retention/P2unknowncensor and strict preservation/P3source-only values
pass. Channel outputs are frozen before the new join; alloutputs precede audit.

All short guarded CPUstages complete without logical repair or physical disk
event. No new image/render/crop, sourcefont/download, ciphertext-body/answer
evaluation, protected/native exposure, training/LM, GPU/Azure, installation,
contact/publication or reset. No key recovery, native reading or invisibility
claim. Source-channel construction is closed; later evaluation requires its
own prospective protocol.

[Protocol](../experiments/E682_BLACK_CAPTION_CHANNEL_PROTOCOL.md),
typed conditional relation manifest,
all caption evidence,
[independent audit](../results/E682/v1/independent_audit.json).
