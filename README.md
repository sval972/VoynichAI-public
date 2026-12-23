# VoynichAI

Can a proposed reading of the Voynich manuscript predict something on another page?

The manuscript has regular spelling patterns. Many explanations can produce regularity. This project tests which predictions survive changes of page, transcription and comparison model. **No translation, language or cipher family has been established.**

## Explore the research

[Study index](STUDIES.md) Ãƒâ€šÃ‚Â· [Experiment registry](EXPERIMENTS.md) Ãƒâ€šÃ‚Â· [Hypotheses](HYPOTHESES.md) Ãƒâ€šÃ‚Â· [Methods and corpus](EDITION.md)

The repository includes [analysis libraries](src), [experiment programs](tools), [tests](tests), [protocols](experiments), [reports](reports), [numerical outputs](results) and [five transcription datasets](corpus). To start with a real study, read the [E030 report](reports/E030_POSITIONAL_INVENTORY_REPORT.md) and run `python replicate.py`. It recalculates line and word endings from the distributed training records.

## Three results worth starting with

| Question | What happened | Why it matters |
| --- | --- | --- |
| Does a word ending help predict the next initial? | A rule involving the signs transcribed as `y` and `q` improved all four test scores. | A reading should explain predictable contacts across spaces. |
| Could eight illustrated panels reuse a list of 30 entries? | Even after allowing arbitrary sign order and a separate alphabet per panel, 92 captions require at least **41** slots under the tested rules. | A proposal can fail before anyone assigns a meaning to a sign. |
| Does a recurring label name the same pictured object elsewhere? | Among 432 inscription locations, no repeated form had a supported object assignment on both leaves. | A nearby drawing alone gives weak evidence for a translation. |

Read the [research history](FINDINGS.md) for the experiments, failed controls and remaining questions. The [methods guide](METHODS.md) explains the evidence behind each calculation and how to test a different proposal.

## Reproduce the numbers

From this directory, run the following with Python 3.10 or later. The examples use only the standard library and run offline.

```sh
python reproduce.py
python -m unittest test_reproduce -v
```

On Windows, `py` can replace `python`. Expect four positive gains, a 41-slot floor, at least 11 exceptions for a list of 30, and no compatible cycle for the two selected tally transitions. Try `python reproduce.py --slots 36` to see how many exceptions a longer list still needs.

## About this edition

Research through 23 December 2026. This edition includes historical scientific code and development data. Some inputs, execution records and third-party assets are omitted. Read the [edition notes](EDITION.md) before running historical programs. The four summary calculations above use aggregate tables.

## Credit and reuse

Code is available under the [BSD 3-Clause License](LICENSE). Original research writing and original contributions to data tables are under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the creator named in [CITATION.cff](CITATION.cff), retain applicable notices, link the license and identify changes when sharing covered research. Third-party material retains its own terms.

Please cite VoynichAI whenever it contributes to a publication, software, dataset, service or proposed reading, even if the result is negative or inconclusive. This request extends beyond the minimum license requirements. No ownership of facts, ideas or independent discoveries is claimed.

See [how to contribute](CONTRIBUTING.md) to suggest a correction or a new test.
