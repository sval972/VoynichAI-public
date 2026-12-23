_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Irish IDT source and Welsh documentation | 20 December 2026, Chicago

[TRAIN calibration only](../../experiments/IRISH_TRAIN_PREFIX.md). UD Irish IDT, r2.19, Universal Dependencies, Teresa Lynn, Jennifer Foster, Sarah McGuinness, Abigail Walsh, Jason Phelan and Kevin Scannell. The original Irish Dependency Treebank was Lynn's Dublin City University project. Lynn and Foster designed the initial conversion. The Irish material includes New Corpus of Ireland-Irish texts from the POS-tagged corpus of Elaine Uí Dhonnchadha and public administration translations. See the [official README](https://github.com/UniversalDependencies/UD_Irish-IDT/blob/a0f9f5aca253e793be73af2daf566fe3ff4e4aa8/README.txt) for original acknowledgments, funding and references.

[Release licence](https://github.com/UniversalDependencies/UD_Irish-IDT/blob/a0f9f5aca253e793be73af2daf566fe3ff4e4aa8/LICENSE.txt) and metadata both specify [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). No endorsement. Unmodified input and private reference snapshots stored only under ignored `data/raw/irish_idt_20261220/`. Derived work uses token filtering, Unicode normalization, lowercase and prefix stripping in memory, with aggregate reports only. Preserve attribution, changes and the applicable share-alike terms for any future shared adaptation. No redistribution here. Treebank licence declarations do not grant reuse of unrelated site content. GitHub responses are provenance metadata. Public UD v2 documentation retained for local checking only, no separate licence established for its prose. No code downloaded for execution.

## Exact objects

GitHub [r2.19](https://github.com/UniversalDependencies/UD_Irish-IDT/tree/r2.19) resolves directly to commit `a0f9f5aca253e793be73af2daf566fe3ff4e4aa8`. Official TRAIN metadata and independently calculated Git blob ID agree on `ccb101466ebfebe38278339a1a0ed20a1c032be9`. Direct HTTPS, successful files stored once on the above date. An initial README.md request returned 404, no bytes retained. The release uses README.txt.

| Local file and URL | Bytes | SHA-256 |
|---|---:|---|
| [tag.json](https://api.github.com/repos/UniversalDependencies/UD_Irish-IDT/git/ref/tags/r2.19) |371|213c8d1d19f51daada54ff9cf31cdcfd96ef793e41313f12922e23d4aba55f34|
| [README.txt](https://raw.githubusercontent.com/UniversalDependencies/UD_Irish-IDT/a0f9f5aca253e793be73af2daf566fe3ff4e4aa8/README.txt) |14324|f1b2b6f5f51e95d8023cf177aee041ba4e38f878d95a710d77fe8c94e687554e|
| [LICENSE.txt](https://raw.githubusercontent.com/UniversalDependencies/UD_Irish-IDT/a0f9f5aca253e793be73af2daf566fe3ff4e4aa8/LICENSE.txt) |13|a19ba97bb01a49d8b420f20da4e22caf73c499b4c07cf5db4a65e8a6323ebbc5|
| [train_info.json](https://api.github.com/repos/UniversalDependencies/UD_Irish-IDT/contents/ga_idt-ud-train.conllu?ref=a0f9f5aca253e793be73af2daf566fe3ff4e4aa8) |1152|3856a9349429890ca4f032c8372d07061fd3a379ce406f411bdea6833ab6a5cf|
| [ga_idt-ud-train.conllu](https://raw.githubusercontent.com/UniversalDependencies/UD_Irish-IDT/a0f9f5aca253e793be73af2daf566fe3ff4e4aa8/ga_idt-ud-train.conllu) |6637181|4d3bc888ae5ca154ca13ce2605eb13e0460890f0dd194968042676291e0bcea8|
| [idtdoc.html](https://universaldependencies.org/treebanks/ga_idt/index.html) |41836|e308dc39d14387093e790d0fd1bb2ec91cf074acae3dbdef04a3bf78cb1f6d15|
| [form.html](https://universaldependencies.org/ga/feat/Form.html) |13518|cf6bee4f7b8b0a79b3d40920c503569279c212489a16e5be76f3ea00114894aa|
| [cyccg.html](https://universaldependencies.org/treebanks/cy_ccg/index.html) |29032|f2d774f49428678cbfa4dc28886d3c636dc0671210ae906c22872603665c0b86|
| [mutation.html](https://universaldependencies.org/cy/feat/Mutation.html) |12059|8f772a1c718e82a714ede48321d7c48cf38a5ea7d811b28f08ff9c0c0b69b2a0|

## Exposure and reliability


[Provider annotation table](https://universaldependencies.org/treebanks/ga_idt/index.html) and pinned README metadata call lemmas manual and features automatic with corrections. The change history records original conversion, later predictions by parsing models trained on v2.6, manual lemma review, v2.8 feature work and removal of mutations from some predicted lemmas. Neither establishes which individual HPref decisions were manually checked. [Irish Form](https://universaldependencies.org/ga/feat/Form.html#hpref-h-prefix) defines the spelling change in the context of two vowels and illustrates a hyphenated variant. The same visible spelling and environment can inform the annotator. The exact feature model inputs, any spelling rule, ordering of lemma corrections and independence from the cue are unverified. HPref is a comparison channel. A compatible lemma plus plain attestation is separate evidence of an alternation, still drawn from the same editorial work.

## Welsh decision

[Welsh CCG](https://universaldependencies.org/treebanks/cy_ccg/index.html), Johannes Heinecke and Francis Tyers, declares CC BY-SA 4.0 for its treebank. It describes manually annotated non-UD lemmas and features converted automatically to UD. The [mutation table](https://universaldependencies.org/cy/feat/Mutation.html) includes h before a vowel in the aspirate column, but AM also covers consonant changes such as p→ph. These add a character in a different position. Other classes include substitutions and deletion. Even a written prefix-like operation such as g→ng can be a consonant mutation. AM alone cannot identify the target operation. The documented triggers include grammatical conditioning, so a preceding vowel is not the same diagnostic.

A future check would need independent proof of how consistently vowel prothesis survives conversion as AM, a Welsh vowel and digraph policy, same-lemma plain attestations with the exact remainder, lexical h controls, appropriate trigger classes and sufficient independently grouped opportunities. No such qualification from documentation alone. Possible comparison of procedures only, no automatic replication or independent historical evidence.
