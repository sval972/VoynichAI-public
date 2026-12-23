# E1130 phase1 — Physical wholeword panel readiness

31 October 2026. Cycle6block4. COMPLETE/READY_FOR_SOURCE_HISTORY_ONLY;
independent audit PASS. This is preparation, not a physical result.

## Plain-language account

**Question.** Do repeated transcription words correspond to comparable complete
ink forms, while nearly identical transcriptions preserve a visible internal
difference? This would check a limited physical premise behind word recurrence.

**Approach.** Select a small balanced panel without inspecting images. Keep the
two existing transcription witnesses separate and require agreement on the
complete line before matching positions. Choose two identical-form pairs and
two interior-different pairs, with eight distinct occurrences across at least
four lines. Exclude known previously inspected pages before ranking.

**Finding.** The fixed selector found 13 ready pages among 60 mapped pages.
Its first three source-history candidates are f78r, f80v and f80r, in that order.
An independent reconstruction verified every eligible line, exclusion, pair,
rank and selected panel. No manuscript image has been inspected in this study.

**Limitations.** Readiness is not graphic correspondence. Witness agreement is
not independent paleographic confirmation; the witnesses are related. The
greedy selector does not exhaust all possible panels. Prior-source checks are
still necessary, and one assistant's later source-guided comparison cannot
establish an alphabet, linguistic words, language, sound or meaning.

**Next step.** Check the first candidate's exact source identity and closed
scopes, proceeding through at most the three frozen candidates if necessary.
Register a separate finite physical-reading protocol before any pixels. If no
candidate is clearly permitted, park this panel without substitution.

## Reproducibility and evidence

Prospective protocol: experiments/E1130_WORD_FORM_SELECTION_PROTOCOL.md;
registration: data/metadata/E1130_selection_preregistration.json. Nine scientific
checks passed before the code freeze and first native selection. The independent
oracle uses full dynamic-programming edit distance rather than the production
one-edit implementation, and separately reconstructs all source word arrays.

There are 365 exact-agreement ordinary-mapped loci, 899 unpaired loci, 256
complete-word-disagreement loci and 58 without a unique ordinary image mapping.
The 1,213 exclusions and 2,591 candidate pairs are retained, alongside all
page-level failures/partial greedy panels and separate witness source paths,
indices, cuts and checksums. No raw corpus, protected text, image or network
was accessed. Earlier E1113/E1119 closures are unchanged.

Production: 5.963 seconds, 382,132 compressed selection bytes. Independent audit:
4.614 seconds, exact complete-output equality. Original limits 60s/32MiB met.
Artifacts: results/E1130/selection/selection.json.gz, selection/complete.json,
selection_audit.json, selection_output_freeze.json. A separate selection seal
binds these and the code/protocol/logs; future physical work must remain separate.
No effect score, physical outcome or certified intermediate breakthrough.
