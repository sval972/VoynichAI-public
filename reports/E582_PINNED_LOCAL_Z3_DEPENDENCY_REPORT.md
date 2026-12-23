_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E582 — Independent solver dependency is pinned and local

Package z3-solver 5.1.0.0 is installed only in `environments/E582_z3_5_1_0/site-packages`; its runtime reports 5.1.0. The single 17,040,097-byte Windows wheel matches the published SHA256 `1561efd36e06f4cb7cbf11b63a2fba8fc8fdeb9c5754df90c84f9bd7a4864552`. Exact metadata, URL, bytes, receipts and ZIP-member hashes are preserved. The release and MIT license are documented by [PyPI](https://pypi.org/project/z3-solver/5.1.0.0/). PyPI reports publishing provenance; we did not independently verify attestation signatures.

The no-z3-import audit verifies 39 original installed payload files against the wheel and freshly hashes all 43 installed files. The installer's expected RECORD rewrite is disclosed; source RECORD remains inside the original wheel. Windows resolves the retained native version-function address to `z3/lib/libz3.dll` inside the project target. No global package or dependency was installed. Every cache/temp/environment artifact stays in the project.

Controlled checks give SAT, UNSAT for contradictory values, SAT after pop, UNSAT for an excluded alphabet value and UNSAT for an injectivity conflict. A resource-limited check returns UNKNOWN with a resource-limit reason. No corpus, finite decipherment model or manuscript interpretation is run here.


The bounded source review used two searches/four opens, then one exact metadata GET and one wheel GET. Incidental secondary search results are not evidence. Official [string guidance](https://microsoft.github.io/z3guide/docs/theories/Strings/) and [regular-expression guidance](https://microsoft.github.io/z3guide/docs/theories/Regular%20Expressions/) warn that combined string search is not a general complete procedure. The [solver API](https://z3prover.github.io/api/html/classz3py_1_1_solver.html) supplies incremental checks and unknown reasons. We will preserve UNKNOWN even though our intended codeword model is explicitly finite.

No Azure, paid service, GPU, publication, contact or reset. Dependency success is an operational prerequisite, not scientific evidence of a language, encoding or reading. Next register the independent finite-model SMT encoding and qualify it against exhaustive source-free answers before larger known-source use.

## Plain-language explanation

**Question.** Can we add a separately developed solver to cross-check larger exact tests?

**Approach.** We pinned one official package, verified its download and installed files, and ran simple checks inside the project folder.

**Findings.** The local setup and independent file audit pass. We also verified that a limited search can explicitly return unknown.

**Limitations.** This installs a tool; it does not decode anything. The tool can still time out or fail to decide a question.

**Next step.** Test our exact model formulation against small cases where every rule can be checked independently, then use it as a separate check on larger known text.
