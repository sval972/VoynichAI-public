# E038 — No audited historical source yet meets the terminal-form control gate

2026-09-22. Completed bounded documentary audit. No historical/Voynich prediction comparison or terminal-form frequency experiment was run.

## Plain-language explanation

We need a comparison manuscript where we know which shapes are forms of the same letter. Hebrew could provide that kind of control, but a modern transcription can hide exactly the handwriting details we want to test. A dataset can be excellent for training reading software and still be unsuitable for studying historical letter variants.

We checked four resources. None yet satisfies all our requirements. One supplies script-style labels rather than text; others leave uncertainty about how letter forms were transcribed, how pages map to physical leaves, or the provenance of reusable images. This is a data-readiness result, not evidence against Hebrew or any decipherment theory.

The most concrete technical resource in this set is the Vienna workshop's fifteenth-century manuscript transcription: we pinned two original-line XML samples and checked one page image. It remains a lead, not a validated historical control. We also found a useful warning: the Pinkas paper calls its dataset medieval in places but describes early-modern community records in its detailed description.

Next we will investigate an alternative mechanism already available locally: whether the published copying generator explicitly changes words near line ends. That can tell us whether a positional pattern is built into a recipe without requiring a translation. Historical-control gaps remain recorded for later work.

## Registered scope and outcome

[Protocol](../experiments/E038_readiness_protocol_v1.md), [registration](../data/metadata/E038_preregistration.json). Four search queries admitted the first four plausible dataset families in discovery order: Princeton Geniza Project, VML-HP-ext, Pinkas, and HTR Winter School 2025 Hebrew. BiblIA appeared afterward and is explicitly a deferred fifth lead; it was neither acquired nor substituted for a failure. Institutional rights pages and source-code links support these candidates rather than adding comparison corpora.

Six fixed gates concern historical identity (G1), original-line machine transcription (G2), terminal-form/spelling fidelity with uncertainty policy (G3), verifiable image linkage (G4), local-research component rights (G5), and an inventory supporting at least ten physical units (G6). Unknown does not pass. The ten-unit floor is practical preparation, not statistical power. Acquisition readiness needs G1/G2/G4/G5/G6; terminal-form interpretation additionally needs G3.

| Candidate | G1 | G2 | G3 | G4 | G5 | G6 | Ready |
|---|---|---|---|---|---|---|---|
| Princeton Geniza Project | Pass | Pass | Unknown | Unknown | Unknown | Unknown | No |
| VML-HP-ext v2 | Unknown | Fail | Unknown | Fail | Pass | Pass* | No |
| Pinkas | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | No |
| Vienna workshop / BL Or.10037 | Pass | Pass | Unknown | Pass | Unknown | Unknown | No |

*VML's inventory support is based on the authors' reported manuscript count, not a newly downloaded physical-unit crosswalk. No candidate passes either overall readiness decision. G4 for Vienna covers the inspected sample linkage; it does not certify every glyph or page.

## Source findings

### Princeton Geniza Project

Pinned text-export commit b754cbd1098057b12c032b18a3128d0a52e0b976. The [official FAQ](https://geniza.princeton.edu/en/about/faq/) describes mixed languages, multiple editorial conventions and a many-to-many document/physical-fragment relationship. Counts of repository document IDs therefore cannot stand in for independent folios. The [selected catalogue record, T-S 12.386](https://geniza.princeton.edu/en/documents/5862/), identifies Judaeo-Arabic; its 1068 date is attributed to Gil's inference. Hebrew script is not synonymous with Hebrew language.

The [project conventions](https://docs.google.com/document/d/1pyFajrGRYTzRsb2yFjfX0XmNqpz1kUO9mhlISGwfpxk/edit), pinned through the public text export, document restored and expanded text, interlinear additions, ligature expansion and omitted diacritical marks. These are explicit editorial policies, not errors. They do not establish fidelity of unusual terminal glyphs. One W3C annotation payload retains ordered-list text and a Cambridge canvas target, but its manuscript image was not inspected. The [citation policy](https://geniza.princeton.edu/en/how-to/how-to-cite/) permits transcription use with attribution; custodial image terms remain separate and unverified here.

### VML-HP-ext v2

The [authors' Zenodo record](https://zenodo.org/records/6856934) describes 715 pages from 171 medieval manuscripts, with script-style classification labels and manuscript-separated testing. It embeds CC BY 4.0. Those labels do not provide an original-line textual corpus for our question. The 2.2GB archive was not downloaded. This is a task mismatch, not a criticism of the dataset's intended paleographic classification purpose.

### Pinkas

The [authors' paper](https://beratkurar.github.io/papers/icdar2019_pinkas.pdf), pinned at SHA256 2a453549970adaa6da25eba7250054f7ff6f1fc5a387b3b72d2b69ca509d2032, reports 30 pages, PAGE annotations and expert review. Its detailed description places Frankfurt community records in c.1500–1800, despite medieval wording elsewhere. Original shelfmark/leaf identity is not established in our bounded audit. Word boundaries involve contextual and semantic judgment, which matters for a positional study. PDF pages 2–3 were visually inspected; no terminal-glyph claim follows from their illustrations.

The [associated code repository](https://github.com/beratkurar/hebrew_word_spotting_using_siamese_network/tree/164c5ff94086107c0c2cd5394507af94bf3c7452) is MIT-licensed, but that alone does not establish terms for the separately linked dataset. An archive HEAD request reports 47,691,108 bytes, beyond the frozen 20MB per-asset cap; no archive body or PAGE ground truth was acquired. Corpus contents and normalization therefore remain unverified.

### Vienna HTR workshop

Pinned [repository commit 05848594fd0659a02c9d69d07944edc8863679be](https://github.com/HTR-School-Vienna/2025-hebrew/tree/05848594fd0659a02c9d69d07944edc8863679be). Its README identifies a fifteenth-century Sephardi copy of Mishneh Torah, BL Or.10037, and acknowledges other digital editions used in correction. That does not by itself prove normalization, but it prevents assuming fully diplomatic ground truth. README and LICENSE differ between CC BY 4.0 and CC BY-SA 4.0; both permit attributed reuse, while images are explicitly referred to custodial terms. The item catalogue request returned 403, leaving those image terms unresolved.

The two first ordered PAGE samples contain 69 and 79 nonempty line transcriptions. The first image dimensions match XML exactly (3213×4592); its first three title lines can be localized in the image. This is provisional source-guided checking, not independent Hebrew paleography. [Guidelines](https://github.com/HTR-School-Vienna/2025-hebrew/blob/05848594fd0659a02c9d69d07944edc8863679be/guidelines.md) encode a ligature, line filler and several marks, but do not specify unusual terminal-form handling or an uncertainty policy. The tree lists 62 PAGE files; physical-folio grouping is not established by filenames alone. No final-form prevalence was measured.

## Implications and next step

We did not obtain a ready historical positive/control comparison, and we did not lower the gates. Ordinary Hebrew final-form spelling is a word-boundary phenomenon; it cannot automatically explain the extra line-position association measured among already word-final Voynich r/m endings. H009 common-letter identity remains unestablished; H010 botanical and H011 Hebrew-encoding claims gain no evidence from this audit.

[E039 design](../experiments/E039_design_brief.md) tests a distinct explanation by auditing the already pinned generator's terminal-layout rules. It does not replace E029's deferred prefix-lineage question. Before returning to historical comparison, resolve the specific source-policy, physical-unit and provenance gaps or register a new source audit explicitly. No automatic bulk OCR, publication, source contact or Azure resource is warranted.

## Verification, access issues and preservation

The [independent verifier](../tools/verify_terminal_control_readiness.py) checks 26 cached payload/derived-file hashes, reconstructs both recursive Git trees against their commits, verifies seven fetched Git blobs, 21 documentary anchors and 148 sample XML lines, plus acquisition limits and gate arithmetic. All 705 prior unique hashes remain intact. Documentary judgments and visual readings are not independently validated. No scientific test suite is claimed for this documentary-only audit.

Preserved issues include Python certificate failures (Princeton recovered through normal Windows TLS), NLI 403, an author-homepage 404, PDF tool/console encoding limitations, failed native image display, and an empty setup-script write recovered without changing source content. An initial verifier confused the API's echoed commit reference with the tree object; its failed version is preserved, and the corrected verifier reconstructs Git tree bytes instead. No certificate checks or access controls were bypassed; no external code or model was executed.

Readiness ledger, acquisition manifest, discovery limits, [validation](../results/E038/v1/validation.json), artifact seal. All caches remain inside VoynichAI, raw third-party material untracked and hash-pinned. No native holdout computation, GPU/Azure or active job.
