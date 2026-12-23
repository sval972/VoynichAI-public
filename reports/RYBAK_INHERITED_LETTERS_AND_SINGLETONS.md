_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# One word the copying wheel cannot build from a fresh start

The first word in the already published f22v.8 example is `qotchy`. All six letters belong to Rybak's wheel alphabet. Nevertheless, even after arbitrarily many copying and editing operations, the wheel cannot generate this spelling from its normal empty history. This adds a within-alphabet exclusion to the earlier 16-letter inventory proof. It uses the named literal EVA rendering in the published E033 case on the eligible f22 sheet. Only the released report was consulted at this address. Its prior exposure, including overlap with the later E2401 allocation, earns no independent test credit. [E033, case C4](E033_IMAGE_CASE_AUDIT_REPORT.md#c4-f22v8--dam) · [Earlier alphabet exclusion](RYBAK_FRESH_WORD_EXCHANGE.md)

## What an edit can transmit

Manual Add appends a legal nonempty displayed word. Spin and the twelve-word line action can also append the stand-alone display marker ∅ after an all-empty spin. The recent-word list stores the emitted result, retains up to 40 and allows copying from the last eight after four outputs. The line break preserves this list. Clear erases it. Each edit of a donor longer than two removes one literal character, then inserts a randomly chosen suffix at that position. Every raw suffix label is truthy in JavaScript, including ∅. The alternative core draw is unreachable. Cleaning the marker yields a deletion. The other replacements contain only `adeilmnory`. [Pinned HTML, controls and handlers](https://github.com/karolrybak/voynichese/blob/7224d020ff6e91d9e2ceae30794838d37310b63a/analysis/volvelle-poc.html#L234-L284)

Keep only `chkqst` in each word. The projected sequence stays unchanged or loses one character at an edit. Each copy has one donor, so induction traces every surviving character of this projection, in order, to one ancestor. A normal start makes that ancestor a legal fresh spin. The 550 sector combinations yield exactly these 15 possible projections, including the empty sequence:

    ε  c  ch  h  k  kk  kt  q  qk  qt  s  sh  t  tk  tt

Here ε denotes an empty projection. Membership is necessary for a whole spelling. All 15 projections themselves are attainable. An enumeration of all fresh triples and an independent subsequence search agreed. The check also visited every one-step replacement from every fresh spelling and 4,000 generated history tokens. Changing the insertion rule to allow `q` gave an explicit counterexample to the original invariant. The historical example projects to `qtch`, longer than the maximum of two. A global renaming would move the six constrained letter identities. This particular named-word exclusion cannot be carried over to an unknown mapping. An arbitrary external seed could also supply its own projection. [Verifier](../tools/wheel_ancestry.py) · Computed language

## Singletons and arbitrary starting words

One edit of a donor with length at least three leaves at least two characters, even when the replacement is empty. Shorter donors are never edited. Thus an emitted singleton is either fresh or an exact copy of that same singleton. The fresh stock has just `k`, `o` and `y`, plus ∅ if the display marker is counted. An independent check recovered these from the archived list of rendered triples. E205's released literal strict tables count nine singleton types in IT and nine in ZL. A fixed one-to-one renaming preserves the shortfall. From an empty start **at least six distinct singleton types in each witness require an exception**, or five if the display marker counts. These are lower bounds on exceptional introductions as well as on uncovered types under the unmodified wheel. Repeated descendants need not be exceptional introductions. [E205 released type counts](NAIBBE_GLOBAL_OUTPUT_RENAMING_COROLLARY.md) · Original wheel enumeration

With arbitrary initial words a singleton preceded by eight consecutive outputs different from it still requires a fresh introduction. Seven preceding outputs cannot generally certify this, since the eighth donor may be the singleton. Eight known non-singletons certify the condition without revealing any singleton's identity. For forced counts by type, the minimum number of exceptions **among these sites** is the total count less the sum for the three most frequent types, or the four most frequent under the marker convention. Assign the available fresh labels to those types to attain this local bound. Other wheel constraints can increase the full-history cost. With four slots, five distinct forced types would be the shortest exclusion.

| Released E180 strict widths on allowed lines | Lines with clear positions | Clear token positions | Visible singletons | Full eight-output histories before one | Forced sites |
|---|---:|---:|---:|---:|---:|
| IT | 573 | 2,031 | 31 | 0 | 0 |
| ZL | 194 | 754 | 16 | 0 | 0 |


For general use, the elementary ceiling in the preflight notes, max(0,n−c), can be tightened when n forced sites outnumber the nine known types. If at most m types occur and m>c, balance n occurrences over min(m,n) types to maximize the uncovered mass. With d=min(m,n), write n=qd+r. The ceiling is n−cq−min(c,r) when d>c, and zero otherwise. Moving one occurrence from a larger to a smaller bin cannot increase the sum of the largest c bins. The fixture checked this by enumeration. Both forms give zero on the actual empty opportunity sets.
