# E020: Casebooks paired-reading extraction and support, v1

Frozen 2026-09-19 after E019 commit e271d92, before new extraction/support results. E019's failed G3 and its 19 foreign/seg versus five div/div links are known. That gate remains failed. This newly declared source transformation is not a retrospective correction of E019 or a predictive experiment.

## Plain-language explanation

Keep original historical writing separate from its English translations, including translations inside sentences. Produce paired original and regularized word forms only where the XML supports a clear correspondence. Treat damage, uncertain text and unsupported editorial changes as breaks. Check whether enough safe neighboring words survive for the already fixed prediction task.

## Sources and role validation

Use exactly E019's 256 files, canonical manifest v2, pinned Casebooks DTD and existing source groups. No new downloads, source replacements or additional Voynich text. Keep the 32 cases failing E019's group syntax in the inventory but exclude them from benchmark support; do not reinterpret page labels here.

For every body is-translation-of link, require exactly two distinct local IDs resolving to body nodes. Supported ordered tag pairs are (div, div) and (foreign, seg), with the first original and second translation. Nodes may not contain each other. Original and translation roles may not conflict, including ancestor/descendant containment. A #translation declaration must resolve to a header XML id and its node must be a linked translation target; a linked translation target without that declaration is retained with the evidence difference reported. Reject the entire case for extraction if any link/declaration/role check fails. Preserve all failed evidence. All body nodes with valid translation roles are omitted from both reconstructed readings; their source XML and hashes remain intact. Parent text tails remain in their original order. Omission of a translation itself creates no historical text adjacency that was not present in the original reading; later boundaries below remain mandatory.

## Frozen source-event transformation

Traverse the body in document order, preserving each text node exactly, no case folding, Unicode normalization, punctuation stripping or spacing insertion. Emit paired text events (identical unless a permitted choice), omission events for valid translations/empty link pointers, and barrier events. Save full event text locally and public hashes/lengths/paths. Paths identify source elements/text-child positions, not claimed raw-byte spans for entity-generated markup.

Container entry/exit barriers: body, div, p and ab. Milestone barriers: lb, pb, cb, milestone, anchor and figure. Barrier-and-skip subtrees: gap, supplied, unclear, add, del, subst, sic, corr, note, damage, restore, surplus; any other unrecognized tag; any node with a cert attribute (whatever value). Explicitly empty translation link pointers are omitted; other links create barriers. These choices intentionally sacrifice coverage rather than invent continuity. Unknown tags remain inventoried.

Transparent containers: hi, g, foreign, seg, persName, placeName, rs, name, num, date, time, term. Glyph text stays in its exact Unicode representation; glyph references must resolve locally. These are encoding units, not an asserted historical alphabet.

A choice can produce paired text only if it has exactly one orig and either (a) one untyped reg, optionally one reg type=gloss, or (b) one reg type=gloss and no untyped reg. No other branch types, duplicates, non-whitespace direct text or unexpected attributes expressing certainty. Inside each used orig/reg branch, only hi/g descendants are transparent; any other descendant, certainty attribute or unresolved glyph makes the choice a barrier. Both chosen forms must contain non-whitespace text.

For (a), original output is orig and regularized output is the unique untyped reg. A gloss is retained in the audit but never substituted. For (b), output orig in both readings, recording the unused gloss. The pattern (number of non-whitespace tokens, starts-with-whitespace flag, ends-with-whitespace flag) must agree between the paired replacement strings. If it does not, emit a barrier for the whole choice. This prevents opposing multiword changes elsewhere from creating a false token alignment. All rejected choices and their reasons remain saved. Nested choices are unsupported in v1.

## Token/run extraction and representation

Concatenate paired text events only between barriers. Record every block, including empty blocks if convenient through its event indices; tokenize nonempty block readings by maximal Unicode non-whitespace spans. Per-choice topology guarantees equal token counts; any mismatch is a failure to investigate, not align by best fit. Save both token spans into reconstructed block text, complete text hashes and source-event membership.

Discard the first and last token of EVERY block from prospective runs, even at paragraph boundaries. This deliberately removes possible partial words next to a line break, omitted intervention or unsupported choice. One- and two-token blocks supply no words. Interior pairs qualify only when BOTH forms contain solely Unicode letter/mark categories or private-use codepoints (L*, M*, Co). Do not strip punctuation, digits or symbols to make them qualify; excluded pairs break runs. Report these losses explicitly. Whitespace-delimited forms and private-use units are not automatically paleographic words/glyphs.

Within each block, maximal consecutive eligible interior pairs define a run. No adjacency crosses blocks, rejected tokens, source cases or group boundaries. Save full paired tokens/runs locally and a public source inventory. Keep forms' exact case and Unicode. Historical C/M units may later reuse E015 codepoint/combining-mark grouping; no entropy/prediction is computed now.

## Prospective support gates

S1: all 256 sources role-audit and parse without unexplained failures. S2: among cases with accepted E019 group keys, take nonoverlapping four-word blocks from each run at starts 0,4,8,..., dropping tails exactly as E015. Need at least 256 windows across at least ten physical-folio keys. S3: E017 hash-based historical five-fold assignment over the surviving group keys; every fold needs at least 512 fitting windows from at least four groups and 64 evaluation windows from at least two groups. Both paired readings share source indices/support. Record all gates; no threshold reduction, window overlap, line joining or source expansion after results. Even passing these gates would require a separately frozen predictive comparison; no model fitting in E020.

## Verification and operations

Scientific tests cover phrase/section translation omission without loss of original text tails, role conflicts, whitespace-topology rejection, gloss-only preservation, correction/uncertainty barriers, glyph handling, edge-token trimming, punctuation exclusions breaking runs and four-word window boundaries. Independently reconstruct every role, event, block, token span, run, window and support count with another XML implementation. Preserve E019 and all older hashes. No GPU/Azure or long process expected; source transformations should take seconds. Complete accessible report, coverage-loss figure if useful, seal, live state and local commit before continuing or stopping near account exhaustion.
