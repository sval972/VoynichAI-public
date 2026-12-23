_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E013: what explicit abbreviation expansion changes

Completed 2026-09-19. [Frozen protocol](../experiments/E013_abbreviation_protocol_v1.md); verified results; [independent replay](../results/E013/v1/validation.json).

## Plain-language explanation

We compared the same historical words in two forms: their abbreviated scholarly reading and the reading with explicitly marked abbreviations expanded. We accepted a word only when every letter outside those marked changes matched exactly. This avoids mixing abbreviation effects with unrelated editorial spelling changes.

The selected material contains **21,275 changed words** plus **37,883 unchanged words**. Expanding the abbreviations makes words longer, as expected on average. It also makes the next written character **more predictable** in our local measurement, while **weakening** the association between the end of one word and the beginning of the next. Thus abbreviation changes these two patterns in different ways. It is not a general recipe for making text resemble Voynich.

The same abbreviation sign can have several expansions: 16 of the 31 distinct sign strings in this subset do. A symbol-by-symbol substitution table would therefore lose information that a reader may recover from context. This is a fact about the selected historical edition, not a claim that Voynich uses the same system.

All source alignments, boundaries and statistics independently check out, and all **108 tests pass**. The next test will ask whether the increased neighboring-edge association can arise from which words occur together and their usual abbreviated spellings, or whether the placement of different abbreviations for the same word also matters.

## Fixed intervention and coverage


Alignment requires single unflagged paired alternatives, ordered nonempty `am`/`ex` spans, and identical outside-text chunks. Transparent `hi`/`seg` wrappers preserve text; unexpected or ambiguous markup is excluded. Each of the 63,226 records has an explicit decision. Accepted **59,158** (93.566%); excluded **4,068**. Exclusions: 3,679 pre-existing E012 flags, 242 unequal marker counts, 63 unexpected variant structures, 50 unequal outside-text chunks, and 34 empty markers. No marked-but-unchanged whole words occur. Accepted words cover 123 of 124 page-event occurrences with source word records; these are not 123 independent manuscripts or verified folios.

The 21,275 changed words contain **21,615 aligned spans**. Exact Unicode case, combining/private-use signs and punctuation inside accepted words remain. These are codepoint measurements, not historically established glyph units. The selection excludes unresolved/editorially complicated material and is not a representative estimate for all medieval writing.

Conservative runs break at every excluded word, non-whitespace outside-word text, punctuation, layout event, literary container boundary and other outside-word element except transparent names/body. Page/line event occurrences must agree inside each run. This leaves **11,347 runs** and **47,811 adjacent pairs**; 9,620 runs have at least two words, passing the frozen 100-run/1,000-pair gate. Of these, 7,985 runs have at least two edges and support nontrivial index shuffles (46,176 pairs). Equal endpoint values can still make individual shuffles ineffective. These runs may be shorter than manuscript lines, and their word boundaries remain those of the scholarly transcription.

## Results on the same 59,158 words

| Measure | Abbreviated | Expanded | Expanded minus abbreviated |
|---|---:|---:|---:|
| Mean codepoints per word | 3.909699 | 4.239207 | +0.329507 |
| Distinct word fraction | 0.245326 | 0.235928 | -0.009399 |
| Unigram entropy, bits/codepoint | 4.853663 | 4.523825 | -0.329838 |
| Within-word conditional entropy, bits/pair | 3.595076 | 3.348191 | -0.246885 |
| Raw neighboring-edge MI, bits/boundary | 0.084609 | 0.056458 | -0.028151 |
| Within-run-reference corrected edge MI | 0.014304 | 0.007903 | -0.006401 |


Expansion adds 19,493 codepoints and the same number of within-word adjacent pairs. Distinct forms decrease from 14,513 to 13,957. Conditional entropy uses the actual predecessor marginal of the within-word pair counts; it is not the difference between an unrelated unigram and bigram entropy estimate. On changed words alone, mean length increases by 0.916240 and conditional entropy decreases by 0.323675 bits/pair; distinct fraction decreases by 0.004559. All registered measures and sufficient counts are retained, including the unchanged context words.

The edge reference shuffles right endpoints only within each conservative run, with the same 100 index permutations at both levels. Reference means are 0.070305 abbreviated and 0.048555 expanded. Their Monte Carlo standard errors are 0.000168 and 0.000134 bits, respectively; these measure numerical precision of the reference means, **not confidence intervals for a historical effect**. No p-values or population inference. The reference preserves run-specific marginals but disrupts some position/length associations; it is not a complete causal adjustment.

## Expansion ambiguity

There are **31 distinct marked sign strings**, **210 sign/expansion pairs**, and **16 signs with more than one expansion**. The largest two observed expansion inventories have 65 and 63 forms. Occurrence-weighted H(expansion given sign) is **1.800790 bits/span**. Marker strings can span multiple codepoints; a distinct string is not necessarily one paleographic sign. Context, word identity and editorial interpretation can resolve ambiguity, so this quantity is neither reading difficulty nor a context-aware decoding error rate. Full source-linked mappings remain local; versioned tables preserve hashes/counts.

## Interpretation and limits

This is a controlled textual intervention in a scholarly edition: only explicitly linked spans differ. It is stronger than a wholesale facsimile-versus-diplomatic comparison, but remains conditional on selected records and current entity definitions. It does not validate the edition against images, establish original historical word spacing or recover every abbreviation.

Under these exact codepoint measurements, abbreviated text has **higher**, not lower, local conditional uncertainty than its expanded counterpart. It also has higher neighboring-edge association. This separates two proposed shorthand-related signatures rather than supporting a single explanation for Voynich. No direct numerical ranking against Voynich is made: sample budgets, units, source selection and run construction are not matched across manuscripts.

Finite-sample entropy and MI depend on alphabet and pair counts; expansion changes both. These values describe the selected intervention and are not unbiased population quantities. Word repetition, phrase structure, word position and scribal/editorial choices can all contribute to the edge result. The experiment identifies no language, cipher family or Voynich translation, and makes no novelty claim.

## Verification and next step

Independent ElementTree extraction, a separate lexical byte-span scan and boundary-epoch grouping reconstruct all **63,226 decisions**, **21,615 aligned spans**, **11,347 runs**, sufficient counts and **202 raw/reference joint tables**. Alternative entropy identities and explicit indexed Fisher–Yates replay agree. All 108 scientific tests and earlier frozen hashes pass. Before running the corpus, one synthetic test fixture was corrected so an empty marker retained nonempty surrounding text and reached the intended branch; no corpus result or frozen rule changed.

Numerical run: **29.24 seconds**, local CPU, no GPU/Azure. Complete raw/derived text remains local and ignored; metadata, counts, code and report are versioned. The figure was visually inspected. Next: [E014 design brief](../experiments/E014_design_brief.md), a conditional randomization of abbreviated variants within the same expanded word, with an additional page-conditioned reference. Keep the E011 Voynich baselines fixed.
