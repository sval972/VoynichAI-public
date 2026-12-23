# E984 — Reading the distance, ambiguity and character counts

22October2026 UTC. Additive explanation; original report/result unchanged.

## Plain-language explanation

**Question.** What does the failed uniqueness criterion mean, and why do the
character counts differ by one from E004a?

**Approach.** Interpret the saved E984 result using its frozen edit costs and
raw-character policy, alongside E004a's documented final-line-terminator removal.
No source text is reopened or new alignment computed for this note.

**Findings.** The minimum cost is1,806 and at least two optimal transition paths
exist. The forecast of multiple paths was borne out. The machine field
prediction_pass=False records failure of the uniqueness criterion, not a
software/correctness failure. The saturated count2 never means exactly two.

E984retains the original one final LF in each file:14,647diplomatic and15,196
normalized Unicode scalars. E004a's respective14,646and15,195counts exclude that
terminator under its earlier protocol. The sources were not replaced or cleaned.

**Limitations.** A cost of1,806 is not1,806abbreviations or copying errors. It
combines unit-cost substitutions, insertions and deletions of literal codepoints.
Neither tied paths nor a unique path would independently establish original
glyph alignment, editorial intent, abbreviation expansions or manuscript meaning.

**Next step.** Seek source-controlled editorial/physical correspondence before
learning an expansion model. Preserve the fixed costs, ties, source versions,
cache/rights limits and closed scopes. No language/key/decipherment is established.
