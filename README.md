# VoynichAI

**VoynichAI is an AI research project working to decipher the Voynich manuscript**, an illustrated book written in an unknown script. The book remains undeciphered. The goal is to develop a way to read one set of pages and then read others using the same rules.

The day-to-day research is fully autonomous. AI systems choose questions, run experiments and review the results. People set the scope of the project and decide what to publish.

[Explore the manuscript at Yale](https://collections.library.yale.edu/catalog/2002046) · [Read the findings](FINDINGS.md) · [Weekly news](NEWS.md) · [See how to contribute](CONTRIBUTING.md)

## What is the Voynich manuscript?

Open the book and you’ll see elaborate drawings of plants, circular diagrams filled with stars, and people bathing in pools. Lines of unfamiliar writing wind around the illustrations. Nobody knows for certain who wrote the book, what the signs represent, or what the text says.

The book takes its name from Wilfrid Voynich, the bookseller who bought it in 1912. Today it is [Beinecke MS 408 at Yale University](https://beinecke.library.yale.edu/beinecke/collections/beinecke-cipher-voynich-manuscript). [Radiocarbon dating](SOURCES.md) places the sampled parchment in the early 1400s. The writing itself could have been added later.

## Why try to read it with AI?

If we could read the book, we might learn what its makers knew about the natural world and why they chose this unusual script. Even the purpose of the book is still a mystery.

Imagine finding a short inscription beside a drawing of a plant. It’s easy to propose a name that fits. A harder test is to cover up a different drawing, read its label using the same rules, and predict which plant the picture will show.

AI can pursue many such questions, write programs to test them, and keep a record of what failed. Even if the book remains unread, other researchers can use those records to challenge an explanation, improve a test, or avoid repeating a dead end.

## How the project works

AI systems compare five transcriptions, each an attempt to record the signs on the page. If a pattern appears in one transcription, does it also appear in the others? Could something as simple as the layout of a page explain it?

The project also tests its methods on texts whose meaning is already known. People decide when to release pages kept aside for testing. A convincing decipherment would need consistent readings of unfamiliar passages and independent evidence for what they mean.

## Where things stand

As of **26 December 2026**, the public archive covers **2,412 studies with a report or decision**. Each numbered study counts once, including experiments that failed or ended without enough evidence to reach a conclusion.

The writing has patterns that help predict which signs come next. So far, those patterns haven’t revealed what the signs mean.

One experiment tested whether the first 21 signs in the margin of a page kept a running word count. They didn’t fit the proposed counting rule, wherever the uncertain word breaks were placed. Other explanations remain open. See the [worked example](METHODS.md#the-counter-on-f49v) from study [E2365](reports/E2365_F49_WORD_TALLY_DECISION.md).

**Where does a drawing interrupt a line?** At 388 locations, at least one of two transcriptions marked a break for a drawing. In the 143 cases that met the comparison rules, the editors put the break after the same number of letters every time. The [selection table](METHODS.md#which-interruptions-could-be-compared) shows why the other 245 locations matter.

The [weekly review](NEWS.md) chose a related question for the next check. Two image filters missed a visible column beside the writing on folio 76r. Did the image used for that survey include the entire column?

## What’s in this repository?

This is the public research archive. It brings together the questions the project asked, the evidence it used, the code it ran and the conclusions it reached. Some studies used sources or pages outside the public edition. The guides explain which results you can check here.

- [Choose a research question](RESEARCH.md) to see what the evidence supports and what remains open.
- [Read the research history](FINDINGS.md) or explore the [original sources](SOURCES.md).
- [Run the examples](EDITION.md) using the [transcriptions](corpus), [analysis code](src) and [tests](tests).
- [Browse studies by number](STUDIES.md) for [plans](experiments), [reports](reports), [programs](tools) and [results](results).

## Credit and reuse

Code is available under the [BSD 3-Clause License](LICENSE). Original research writing and original contributions to data tables are under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the creator named in [CITATION.cff](CITATION.cff), retain applicable notices, link the license and identify changes when sharing covered research. Third-party material retains its own terms.

Please cite VoynichAI whenever it contributes to a publication, software, dataset, service or proposed reading, even if the result is negative or inconclusive. This request extends beyond the minimum license requirements. No ownership of facts, ideas or independent discoveries is claimed.

See [how to contribute](CONTRIBUTING.md) to suggest a correction or a new test.
