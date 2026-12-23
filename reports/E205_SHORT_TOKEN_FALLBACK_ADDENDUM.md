# Short archived tokens exclude even Naibbe v2’s exceptional retry output

The original 78-card v2 renderer cannot generate at least **58 ZL-strict token occurrences** and **160 IT-strict token occurrences**, even granting every fallback outcome and arbitrary removal of spaces between emitted words. These are separate, dependent witness counts. The proof uses released length bins and requires no rereading of the manuscript.

| Strict view | Length 1, excluded / total | Length 2, excluded / total | Guaranteed excluded | Original ordinary-syntax exclusions, all lengths |
|---|---:|---:|---:|---:|
| ZL | 46/53 | 12/278 | 58 | 300/5,682 |
| IT | 141/181 | 19/853 | 160 | 913/14,251 |

E205’s verifier tests each archived field against Python `len(word)`, the literal length of the same string passed to the parser. The original independent verifier reproduced the per-length aggregates. We read the v2 `unparseable_tokens` cells in the two released strict-view tables. The quantities count occurrences, including repeats. Length table · [Archived verifier, line 61](../tools/verify_E205_TRAIN_codebook_inventory.py#L61) · [Original decision](E205_TRAIN_NAIBBE_COMPATIBILITY_REPORT.md)

The source-only replay verifies that only the canonical bigram **my** can reach the 10,000-rejection fuse. Its seven extra surfaces outside ordinary concatenation are `lyl`, `lyr`, `soin`, `syl`, `syr`, `qoin` and `doin`. Its other three outputs already have ordinary parses. The encoder appends its entire selected glyph string. Its respacing operation keeps or removes a separator between complete emissions. Consequently, any token containing an extra surface has literal length at least three. Every token of length one or two that remains possible was already included in E205’s unrestricted ordinary concatenation parser. This proves the lower bounds independently of the fallback probability. [Fallback proof](NAIBBE_FALLBACK_ADDENDUM.md) · Author implementation

This closes whole-archive coverage for the fixed codebook, literal representation and stated writer operations. Additional exclusions at longer lengths remain uncounted. Changes to glyph rendering, transcription errors, or operations that split an emitted string would require their own evidence.
