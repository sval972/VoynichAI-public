# E266 — Exact component probabilities without being given plaintext length

2026-10-04. All three registered mathematical predictions **PASS**. A new transparent zero-loss IID component abstraction assigns proper probabilities to complete observed strings and preserves uncertainty about canonical length, key and reading. This is a methods result, not a decipherment or a historical cipher identification.

## Model and change from earlier controls

E246–260 often supplied true plaintext length during inverse/search work. E263 instead generated length but assumed deterministic expansion; E265 found no historical family eligible for its restrictive two-alias gate. E266 establishes a different small controlled model: a two-letter, first-order canonical source has a positive end-of-string probability in every row. A component contains one or two source letters and emits one uniformly chosen labelled nonempty codeword. If a proposed second letter is EOS, the singleton codeword is emitted and the message ends. Repeated identical options retain their multiplicity.

Each source row and component kernel sums to one. Positive EOS guarantees almost-sure termination; nonempty emissions make the inverse set finite and bound canonical length by twice the observed codepoint length. The unconstrained decoder never receives true canonical length. The last singleton's unused component-size draw is marginalized: its factor is P(a|context) × P(EOS|a) / option-count, independent of rho. Internal singletons carry rho and pairs carry 1−rho. Empty observation has the source BOS-EOS probability.

This is **not** an exact finite-deck likelihood for Naibbe or a model of deletion/noise. IID option draws, zero loss, a complete two-letter book and disclosed EOS priors are explicit assumptions. Established probabilistic decipherment methods remain prior art (LR015). No native text, historical fitting, physical glyph correction or language ranking is attempted here.

## Frozen evaluation and independent result

The 31 x/y strings through length four, three declared profiles, both bijective keys and three component-size probabilities produce 558 known-model/key cases and 93 uniform unknown-model/key requests. A and RENAMED_A are exact letter renamings, not independent source-family evidence; including both labels changes prior bookkeeping, not the amount of evidence.

Independent recursion uses the original stop/singleton/pair/fallback generator, rather than the production forward recurrence. Terminal arity alternatives are collapsed into one labelled component/option path before comparison. All evidence, 15,498 positive labelled paths, length masses and posteriors, Viterbi masses/texts/paths, 7,200 supported complete-text joint probabilities and all 93 model/key posteriors agree exactly as Fractions. All 54 kernel rows and 108 stopped-plus-surviving frontier records agree and normalize exactly. All 31 fixtures pass. Prior source/artifact hashes pass.

Unknown-key marginalized evidence for A and RENAMED_A is identical in every one of the 93 query/rho cases. Relabeling a source model cannot establish the names or sounds of its hidden letters.

## Path ambiguity is materially different from text ambiguity

In **66 of 558 fixed cases**, the highest-probability labelled path prints a different complete canonical text from the text with greatest total probability. These are controlled combinatorial cases, not independent manuscripts or an empirical Voynich error rate.

The preregistered duplicate-option diagnostic is exact: observation xx has three positive labelled paths and evidence 4/25. The best single path gives b (mass 3/50), but two a paths together have mass 1/10. Thus a is the whole-text mode with posterior 5/8. Selecting one convenient segmentation would hide this distinction. Terminal arity alternatives have already been marginalized, so the disagreement is not an accidental double count of that unused draw.

All full-text masses, modes and disagreements are retained in independent_text_diagnostics.jsonl.gz. No confidence threshold or semantic acceptance rule is inferred from these cases; unknown real mechanisms and out-of-model text remain an open problem.

## Operational record and next step

Primary 2.63 seconds; independent audit 41.79 seconds. Both storage guards pass without physical events. All artifacts remain local; no GPU, Azure, account reset, publication or contact. Primary summary's audit-pending field is preserved; the separate frozen validation and report validation record the completed mathematical gate.

Next test a broader, explicitly conditional historical abbreviation channel using the existing aligned Old Norse source. It must retain multiple expansions, overlapping/composite signs and exact Unicode, charge alternative spellings, preserve out-of-support records and split by source page events. Conditioning on the supplied editorial expansion is a known-mechanism control, not unknown-text decoding. A later inverse architecture and independent historical/semantic evidence are still required.

## Plain-language explanation

**Question.** Can we score several possible readings fairly without telling the model how long the answer should be?

**Approach.** We built a tiny writing system with known rules and checked every short example two different ways. The model chooses when its source text ends and adds up all the ways each observed string can arise.

**Findings.** The calculations agree exactly. We also found that the best individual decoding route can give a different answer from the most likely whole text, because several routes can support the same text.

**Limitations.** These are deliberately small examples with known artificial rules. They do not read Voynich or tell us its language.

**Next step.** Test a model with multiple historical expansions on the already preserved medieval control, while keeping ambiguity and prediction failures visible.
