# E111 — Arabic Canon hierarchy recovered in a distinct primary version

Completed 2026-09-30. Documentary and structural audit; no model, decoding or language-ranking experiment.

## Plain-language explanation

**Question:** Can we divide the Arabic medical comparison text into meaningful source sections without inventing boundaries?

**Approach:** We checked the old conversion byte by byte, then followed the original corpus's explicit download link to its XML source. We kept the two versions separate and examined their structure.

**Finding:** The old conversion still lacks dependable named headings. The newer primary source explicitly marks five books, with thousands of headings and paragraphs. This is useful progress toward a better comparison corpus, not evidence that Voynich is Arabic.

**Limits:** The source versions differ. We have not proved which passages correspond, and the XML contains editorial brackets and corrections that need a careful reading policy. Five books from one work are not five independent authors or language samples.

**Next:** Extract the newer XML with exact source references, retaining headings and editorial alternatives separately. Do not train on it until its reading view and source-group split have been registered.

## Retained conversion audit

[Protocol](../experiments/E111_arabic_structure_protocol_v1.md); [registration](../data/metadata/E111_preregistration.json).

The pinned OpenITI ALCorpus00024 source declares version0.2.0. It has 7,310,582 bytes,68,293 losslessly indexed lines and5,922 paragraph blocks, matching the earlier E085 structural ledger. No named mARkdown heading lines were found. Its lone PageV marker is at the end, so it cannot supply a useful page partition.

A literal search for الكتاب in paragraph first lines returns17 matches. The registered first/last six include both heading-shaped strings and prose cross-references. This is not a reliable automatic book classifier. Twelve sampled prefixes preserve exact byte/character spans and checksums. The conversion's1,184 angle-delimited and2,832 square-delimited regex matches are mechanical counts, not a verified inventory of editorial additions.

## Primary XML acquisition and version separation

The retained primary index contains an explicit [XML download](https://www.arabic-latin-corpus.philosophie.uni-wuerzburg.de/text/Avic_Canon_ar.xml). It returned8,143,502 bytes and declares edition0.4.0. The older URL named by the conversion header returned404; its236-byte response is retained. Only two HTTP attempts occurred,8,143,738 bytes total. Acquisition is closed.

The XML identifies the same printed basis, the five-volume New Delhi1981–89 edition, but credits additional transcribers and differs in version. It states CC-BY-SA4.0. The retained OpenITI conversion has its own corpus terms; these are not silently replaced by the primary XML's licence. No byte equivalence or cross-version paragraph concordance is claimed.

| Explicit XML book | Divisions including book | Head elements | Paragraph elements | Page breaks | Line breaks |
|---|---:|---:|---:|---:|---:|
|1|303|303|273|304|8584|
|2|847|846|817|417|10961|
|3|901|901|835|931|24601|
|4|552|552|536|443|12218|
|5|501|501|500|221|5811|

The hierarchy has3,104 divisions,3,103 heads and2,961 paragraphs. Five top-level divisions explicitly have type=book;3,099 nested divisions have no type attribute. Nested divisions cannot automatically be called chapters or independent groups.

The XML also includes one add and one choice containing sic/corr, with the correction marked medium certainty. Literal angle brackets remain in decoded text despite the markup; square-bracket counts are unequal (2,840 opening,2,854 closing). This does not by itself prove corruption or identify editorial semantics. A future parser must not simply strip brackets or select corrections without a declared policy.

## Gate decision

- **Old version:** hierarchy/editorial gate remains unresolved. No headings imported from the newer source.
- **New version:** explicit hierarchy is sufficient to register a traceable extraction. Statistical eligibility, reading policy, splits and training budget are not yet established.
- **Cross-version alignment:** not attempted. Removing conversion markers or normalizing whitespace to improve matches would require an explicit comparison view, which this audit did not register.
- **Native research:** no new Voynich text, holdout computation or language claim.

## Verification and operational limitations

Validation replays all68,293 raw line spans,5,922 paragraph blocks,12 sampled spans,9,172 selected XML nodes, five book inventories and the acquisition hashes. Expat callbacks independently reconstruct the production ElementTree paths, attributes and decoded-text hashes; both share the underlying Expat engine. Eight line/span correctness fixtures pass, and all6,805 prior unique artifact hashes remain unchanged.

Initial result-directory creation was omitted, causing two log writes to fail after successful raw downloads. No source bytes were lost or replaced. Statuses200/404 were recovered from tool output; exact request timestamps, headers and final redirect URLs were not retained. The reconstructed log identifies that limit. An initial link printout was truncated; the complete3,129-link inventory was subsequently saved. Operations preserves these failures.

Local summary, XML inventory, source-node registry, [next design](../experiments/E112_design_brief.md).
