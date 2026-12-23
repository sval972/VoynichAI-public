_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Initial Voynich research map

Prepared 2026-09-19. This is a bounded foundation for reproducible experiments, not an exhaustive review or a decipherment. The companion `literature/bibliography/literature_sources.json` contains 15 source records with consultation depth and limitations. No complete copyrighted publication is reproduced here. Literature findings below are not results of this project's experiments.

## Evidence and its limits

| Area | What the evidence supports | What remains unproved | Sources |
|---|---|---|---|
| Object and provenance | A surviving manuscript with digital surrogates, missing leaves, and documented later ownership. | Author, language, intended function, and original ordering. Catalog interpretations can be historical rather than settled facts. | [L001](https://beinecke.library.yale.edu/beinecke/collections/beinecke-cipher-voynich-manuscript), [L003](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM) |
| Material date | Arizona's institutional report dates sampled parchment to the early fifteenth century; reported interval 1404–1438. | Parchment dating does not directly date ink application. | [L002](https://phys.org/news/2011-02-experts-age.html) |
| Scribal variation | Paleographic attribution is a serious source of stratification metadata. | An attributed hand is not a known individual, language, or independent ground-truth label. | [L004](https://ceur-ws.org/Vol-3313/keynote2.pdf) |
| Character structure | Published comparisons find unusually constrained within-word sequences across transcription treatments. | Underlying language or mechanism. A transcription character need not equal a glyph or phoneme. | [L006](https://arxiv.org/html/2010.14697), [L007](https://aclanthology.org/W11-1511.pdf) |
| Larger-scale organization | Word distributions and clusters relate to sections and attributed hands. | Semantic content: topical, scribal, chronological, and generative effects can be confounded. | [L008](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066344), [L012](https://arxiv.org/abs/2107.02858) |
| Meaningless generation | Self-citation software and human gibberish reproduce some relevant properties. | Historical use of either mechanism. | [L009](https://github.com/TorstenTimm/SelfCitationTextgenerator), [L010](https://ceur-ws.org/Vol-3313/paper4.pdf) |
| Meaning-preserving encoding | Transformations can reduce conditional entropy; Naibbe supplies a reversible cipher comparator. | That Naibbe, Latin, Italian, or any tested encoding underlies Voynichese. | [L011](https://ceur-ws.org/Vol-3313/paper6.pdf), [L013](https://www.tandfonline.com/doi/abs/10.1080/01611194.2025.2566408) |
| Claimed solutions | Publication can coexist with serious scholarly objections. | Peer review and plausible examples do not establish a generalizable decoder. | [L014](https://research-information.bris.ac.uk/en/publications/the-language-and-writing-system-of-ms408-voynich-explained/), [L015](https://www.bristol.ac.uk/news/2019/may/voynich-manuscript.html) |

The central opportunity is **discrimination between mechanisms that match the same surface statistics**. Low conditional entropy and a Zipf-like distribution do not settle whether text carries recoverable meaning. Read the paired 2022 gibberish and encoding studies together. [L010](https://ceur-ws.org/Vol-3313/paper4.pdf), [L011](https://ceur-ws.org/Vol-3313/paper6.pdf).

## Important replication details

- **Match sampling units.** The gibberish study uses randomized 200-word excerpts over 100 iterations; its authors say the samples cannot test page/quire-scale organization. Repeated excerpts and alternative transcriptions are not independent manuscripts. [L010](https://ceur-ws.org/Vol-3313/paper4.pdf).
- **Separate reversibility from resemblance.** The transformation study includes information-preserving and information-destroying operations. A lossy transformation may explain a metric without furnishing a decoder. [L011](https://ceur-ws.org/Vol-3313/paper6.pdf).
- **Test beyond design targets.** Naibbe is a meaningful-text counterexample worth reproducing. Our proposed evaluation must also use metrics and corpora withheld from its design; compatibility is not historical identification. [L013](https://www.tandfonline.com/doi/abs/10.1080/01611194.2025.2566408).
- **Preserve metadata conflicts.** Yale's overview retains a late-fifteenth/sixteenth-century heading alongside fifteenth-century material language; the old catalog carries historical proposed identifications. Do not silently harmonize these with parchment dating. [L001](https://beinecke.library.yale.edu/beinecke/collections/beinecke-cipher-voynich-manuscript), [L002](https://phys.org/news/2011-02-experts-age.html), [L003](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM).

## Prioritized experimental roadmap

These proposals should be mapped into the central hypothesis and experiment registries; no outcomes are asserted.

| Priority | Question and design | Competing predictions | Completion criterion |
|---|---|---|---|
| 1 | Which fingerprints survive transcription and filtering? Run identical character, token, repetition, and position metrics on aligned folios; preserve labels, running text, uncertainty, and exclusions. | Manuscript-level patterns should persist across reasonable readings; transcription artifacts should vary with conventions. | Effect sizes and sensitivity tables, input hashes, exact tokenization. |
| 2 | Is local dependence more than page vocabulary? Compare adjacency to within-line, within-page, and global token permutations; measure length autocorrelation and edit distance. | Global-shuffle differences can reflect vocabulary drift; survival against local shuffles supports a narrower dependency. | Predeclared metrics, seeds, folio/block uncertainty, multiple-comparison handling. |
| 3 | Can mechanisms be distinguished on unseen metrics? Match natural text, simple substitution, reversible expansion/homophony, Naibbe, Markov, self-citation, and human gibberish. | Mechanisms may agree on entropy yet differ in repetition lags, positional effects, and dependencies beyond token shape. | Frozen parameters and evaluation suite; held-out source texts and mechanism-level generalization checks. |
| 4 | Does section information survive scribal/layout controls? Use folio-level prediction splits; compare within hand attribution, Currier variety, and text type where overlap permits. | Section effects may add information beyond covariates; confounded cells may be unidentifiable. | Report overlap first; restricted permutations; do not count individual words as independent samples. |
| 5 | Do omitted glyph distinctions change conclusions? Audit a small stratified image sample with crop coordinates and alternative readings. | Stable distinctions may explain alphabet effects; ambiguous boundaries should produce uncertainty. | Reviewable annotation rules and disagreement records before training a vision model. |

Priorities 1–3 can start with short local CPU experiments. The review alone does not justify GPU or cloud resources. A robust negative result or benchmark separating mechanisms could support a future paper after independent replication and a broader literature audit.

## Proposed-solution evaluation seed

Cheshire's 2019 paper claims an extinct language and recovered writing system associated with proto-Romance. Only its institutional abstract and publication record were consulted here; no complete decoder audit was performed. Bristol withdrew publicity pending validation after objections. This **does not establish that the journal article was retracted**. Record the claim as disputed/unvalidated, not solved or experimentally disproved by this project. [L014](https://research-information.bris.ac.uk/en/publications/the-language-and-writing-system-of-ms408-voynich-explained/), [L015](https://www.bristol.ac.uk/news/2019/may/voynich-manuscript.html).

Future candidates require a fixed mapping, segmentation rules, ambiguity policy, claimed passages, language resources, external objections, and executable decoder where available. Freeze rules before unseen-folio evaluation. Preserve failed candidate versions; distinguish their failure from rejection of every related language or cipher.

## Reading gaps and limits

1. Inspect Yale's linked [materials report](https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf). Its link was verified, but contents were not successfully extracted or visually reviewed here; no pigment-specific finding is asserted.
2. Read Davis's complete [2020 paper](https://doi.org/10.1353/mns.2020.0011) and 2022 keynote, including original hand assignments and diagnostic illustrations. Only the keynote's indexed abstract and proceedings metadata were accessible. Validate labels independently before treating them as truth.
3. Read the complete [Annual Review](https://www.annualreviews.org/content/journals/10.1146/annurev-linguistics-011619-030613) and [topic-modeling preprint](https://arxiv.org/abs/2107.02858); the registry marks abstract-level access. Record versions/licenses before acquiring comparison corpora and generator implementations.
4. Audit primary Kircher correspondence, the Marci letter, ownership marks, missing folios, and possible rebinding. A catalog synopsis is not a substitute for historical documents.
5. Expand to Currier, D'Imperio, Rugg's grille experiments, historical ciphers/shorthand, medieval medical/botanical comparanda, and non-English scholarship. This first pass did not systematically review them.
6. Recent leads discovered but not evaluated: Layfield and Davis, *The Application of Latent Semantic Analysis to the Voynich Manuscript* (2026; reported [DOI](https://doi.org/10.63744/2ezxpskcezq4)); and Timm's September 2026 [dynamic-text article](https://www.tandfonline.com/doi/full/10.1080/01611194.2026.2693462). These are backlog leads, not relied-upon evidence or a complete current-state survey.

This foundation establishes no translation, recovered language, historical author, or new discovery.
