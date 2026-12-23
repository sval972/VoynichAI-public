# Contributing a test or correction

For a correction, identify the study, table, row, expected value and source. Include a small example that reproduces the issue. Preserve earlier values and explain how any correction changes the conclusion.

For a new test, describe the competing explanations and the prediction that would distinguish them. Define which pages, sign conventions, uncertain readings and exceptions qualify. State what result would count against the proposal. Keep related pages together when separating training and evaluation. Document any previous exposure.

Use a known example and a case where none of the proposed answers is correct. For a translation, describe how someone could check the meaning independently. Report failed checks and inconclusive results alongside positive ones.

Supply only material you have permission to share. Give the source, version, rights and transformations for each input. Prefer small aggregate tables and runnable examples. Run `python -m unittest test_reproduce -v` from the repository root for the table checks and include a focused test of your change. Disclose substantive use of AI and how the result was checked.

See [tested commands and historical dependencies](EDITION.md) before running other tests.
