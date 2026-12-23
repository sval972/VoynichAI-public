# E676: a partial, source-audited supplied Copiale key

## Plain-language explanation

**Question.** Can we accurately connect the cipher codes in the published
Copiale transcription chart to the letter values in its published key?

**Approach.** Read the two tables in the original paper, preserving every
cell, the original font objects and the exact bytes that draw each sign.
Join identical signs within the same font object. Retain uncertain labels,
alternatives and missing entries rather than guessing from German answers.

**Findings.** Of92populated chart entries,76have source-linked supplied values
and16remain unmapped. The table also has28empty pairs, all retained. Several
accepted entries have multiple alternatives: this is a partial relationship,
not a complete deterministic reader. Three umlaut key rows remain unqualified
because the PDF text layer includes extra bars that the visible table does not
clearly show. Similar-looking signs stored in different fonts are not merged.

**Why this matters.** A real, already deciphered cipher lets us check whether
our machinery respects actual historical complications before applying it to
Voynich. This step recovers information explicitly supplied by the paper; it
does not discover a secret key or provide a Voynich reading. It prevents a
misread PDF table from becoming an apparently precise but incorrect benchmark.

**Limitations.** Both tables and their interpretation are exposed development
material. Raw font identities are documentary evidence, not verified physical
glyph identities in manuscript images. The paper omits logograms from its key.
No ciphertext was decoded here, and no match against German answer text was
used to decide a value. The partial key alone cannot yet certify answer fidelity.

**Next step.** Review the independently published2026Copiale dataset/repository
for explicitly documented codebooks, paired data and source/rights information.
Then register a supplied-reader/source-correspondence check with explicit
unknowns and contextual operations. Never treat a supplied-key run as recovery.

## Complete table accounting

|Outcome|Chart pairs|
|---|---:|
|Source-linked supplied alternatives|76|
|Populated, unmapped under strict font/label policy|16|
|Empty, preserved|28|
|Total|120|

All312cells from Figure2and Figure6are retained, including the key header and
all35value rows. The unmapped chart labels are `no`, `pipe`, `grl`, `tri..`,
`lip`, `nee`, `o..`, `.`, `ni`, `star`, `…`, `bigx`, `smil`, `gat`, `smir`,
`toe`. These have different causes: unqualified labels, omitted logograms,
punctuation or lack of a strict same-font key match. Do not give them all one
historical explanation. The chart's Unicode ellipsis is not automatically the
same spelling as a ciphertext field containing three periods.

Multiple supplied alternatives occur for `gam`(H/K), `f`(X/space),
`grc`(S/SS), and `uu`(EN/EM). These are retained as alternatives, not resolved
by context. A space value represents the key's literal space instruction,
not a null-letter deletion. The colon has the supplied contextual instruction
to repeat the previous consonant, not an invented constant output chunk.

Two key-font units do not match a chart unit under the strict policy:
font84CID0020andCID0003. The latter may represent layout. Their presence is
retained; no visual alias or generic space filter was silently introduced.
The chart's and key's different embedded font objects remain separate even
when an observer sees apparently similar signs. The umlaut rows2/17/23are
unqualified under the frozen exact label gate. Ä's glyph also appears with
qualified A, so the A link survives without acquiring an Ä alternative.

## Corrections and preserved failures

The original framing script had a syntax error before output. An additive
one-character repair produced the first inventory. That parent-only inventory
missed fonts inside PDFForm resources; a separate recursive reader preserved
both versions and enumerated15resource bindings/10font objects.

The first table association accepted zero entries and was diagnosed as a
reader failure. PDFstring Unicode heuristics misdecoded short labels such as
`ah`, while parser-local coordinates omitted the actual outer Form translation
of(0.001,5.67)points. This shifted origins into neighboring rows. V4explicitly
composes the recorded Form transforms and decodes labels through their actual
font maps. V2association changes only those two locator/label inputs. The old
failed output, freezes and source annotations are retained unchanged. Neither
repair uses the source German answer or selects desired table values.

The first independent auditor wrongly assumed every retained cell had no
foreign-font text, including the documentary header `Ciphertext`. Its failure
is preserved. V2recognizes that one header, without changing source association
or scientific gates. These are logical implementation defects, not disk errors.

## Qualification and independent audit

Twelve resource/font fixtures, six grid fixtures, twelve exact-identity join
fixtures and seventeen affine/encoding fixtures pass. The latter include
noncommuting transforms, nested translation/rotation/scale, rawASCII versus
UTF16heuristics, fixed-width CID decoding, unmapped units and table boundaries.

Independent raw content-stream replay checks979text-show operations across
four source streams: exact bytes, resource-scoped global font identities,
transforms, labels and page origins. It imports neither the producer locator
nor the table join; the external pypdf parser/CMap reader is shared and disclosed.
All312cells,176encoded non-layout glyph units,363label pieces and120chart
pairs are checked.600operations fall inside tables;379outside operations stay
in the full inventory. Every accepted value links back to an original key
row and source byte unit. Exact entry accounting and all three failed label
gates reproduce. P1same-font linkage/P2source-cell evidence/P3uncertainty
retention pass; complete decoder/target readiness remains incomplete.

One new full paper-page view(page3), the earlier page7view and exactly two
fixed unresampled crops were used. The crop budget is closed. These are source
guided single-reader observations, not blind independent visual transcriptions.
The earlier LR080embedded manuscript Figure1exposure remains recorded.

All stages were short monitored CPU work. Physical storage guards were clean.
No source replacement, download, native/protected exposure, training, language
ranking, recovered key, GPU/Azure, contact/publication or reset occurred.

[Original paper](https://aclanthology.org/W11-1202.pdf),
[protocol](../experiments/E676_PUBLISHED_SYMBOL_CODE_VALUE_BRIDGE_PROTOCOL.md),
all cell evidence and supplied alternatives,
independent audit.
