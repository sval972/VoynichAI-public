# E692: exact common-key inference without supplied plaintext word boundaries

After E691 synthesis, qualify a finite inference capability before native use.
This experiment is SOURCE-FREE only. E687–690 closed result matrices/windows
are unchanged. The new question is whether one consistent key can generate a
letter stream belonging to a fixed whole-word language, without requiring
cipher gaps to equal its word boundaries.

Input: one nonempty ordered stream of opaque source units; finite action
domains for exactly its observed distinct units; a finite set of nonempty
literal dictionary strings; fixed eligible-copy character set. Actions are
LITERAL(nonempty string), NULL(epsilon preserving memory), COPY(immediate
eligible previous outputcharacter). Initial memory undefined. One action per
source unit is shared across the WHOLE stream. Optional explicit constraint:
nonempty literal values must be distinct; it does not imply UD, and NULL/COPY
roles may be shared. No external dictionary or plaintext target in search input.

The accepted plaintext language is W+ (one or more complete dictionary words),
with boundaries inferred between output characters, including inside a literal
chunk. These lexical boundaries emit no character and do not reset the decoder's
letter memory. This is a defined letter-view control, not the authentic Copiale
space instruction. Empty output is not W+; all-null streams are retained as
incompatible, not deleted. Dictionary completeness is an explicit assumption.

Compile a word trie with terminal-to-root epsilon transitions; retain terminal
and root alternatives when a word prefixes another. Search unknown actions
only on first unit occurrence; reuse assigned action thereafter. Reject a
branch only when its output is outside the prefix language or copy context is
undefined. Enumerate ALL compatible observed-unit maps within fixed limits.
Save decoded strings, legal action paths, exact segmentation counts and up to
two boundary witnesses. Deduplicate equal plaintext strings separately from
keys/segmentations. Multiple keys with one string is not unique-key recovery.
No unobserved alphabet padding; domains must match observed units exactly.

Cipher gap positions are optional annotations. Continuous inference ignores
them. A separate frozen comparator requires each nonempty cipher-gap group's
decoded letters to be exactly one dictionary word, using the same carried
letter memory and no inserted spaces. Its compatible maps must be a subset
of continuous maps. Do not conflate inferred boundaries with physical glyphs.

Qualification >=24fixtures plus1024seed692 finite questions, <=3source units,
<=10positions, domains from LITERAL(A/B/AB/BA),NULL,COPY, both explicit literal-
distinctness settings and several fixed small dictionaries. Independently
enumerate every full key, decode directly, and enumerate all possible plaintext
boundary bitmasks; compare exact accepted keys/strings/segmentation counts and
legal certificates. Cover prefix words, duplicate paths, epsilon/all-null,
unknown/copy contexts, inside-chunk boundaries, repeated-unit key consistency,
literal collision constraint, missing-word false exclusion/ambiguity, unused
domain rejection, arbitrary gaps and node-cap censor. Include a planted unique
AB/ABB example whose shifted cipher gaps defeat the aligned comparator.

Retain all positive/empty/ambiguous outcomes. Do not choose a favorite key by
frequency/LM or tune dictionary to a teacher. A test with an omitted word must
show the coverage assumption can exclude a known teacher; no language claim.
No native input/key fitting or genuine historical recovery in this stage.

Freeze code, then qualification outputs before independent full replay; no
producer trie/search/segmentation imports in auditor. Perquestion1,000,000search
nodes, phase600s/256MiB, marker cache/E692_STOP_AFTER_CURRENT_QUESTION. Node cap
returns CENSORED with found maps/unexplored count, never unique/empty assertion.
Phase stop keeps completed question prefixes, no capraises/rescue. CPUexpected
under3min; notify before run. STOPDisk154/NTFS140. No newrawsource/protected/image,
LM/GPU/Azure/install/contact/publication/reset. Plain report/state/seal/localcommit.

P1all complete finite questions equal exhaustive independent answers; P2aligned
maps subset continuous maps and continuous outcomes invariant to annotation gaps;
P3every map/decoded string/segmentation witness independently verifies. No key-
recovery rate predicted. Next only a separately registered known-source transfer,
with its finite-resource/OOV/split/anchor assumptions stated before execution.
