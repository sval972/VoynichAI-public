# LR109 — Local SAT backend readiness

16 October 2026. Documentary candidate qualified; binary/runtime/proof checker
not yet admitted. Scope closed: two queries, four opens, two targeted finds.

## Plain-language explanation

**Question.** Is there an existing local solver that could handle the Boolean
problem more effectively than our small correctness prototype?

**Approach.** We checked the official PySAT project, its API documentation and a
specific published Windows package. We did not download or run software here.

**Finding.** There is a versioned package with a published checksum and the right
Windows/Python tag. The documented interface can return an answer and stop an
unfinished search. Some engines can also record proofs. These are useful leads,
not evidence that the package works on this machine or will recover a text key.

**Limitations.** The live documentation is newer than the selected package;
behavioral equivalence is unverified. The packaged license files and engine
availability have not been inspected. A proof log still needs a separate checker.

**Next step.** Preserve and hash-check that exact package, inspect its metadata
and license, install only inside VoynichAI and qualify one fixed engine on the
already solved tiny cases. A future positive answer must pass independent checks
against the original word/rule system. An unchecked negative answer cannot reject
a language, cipher family or passage.

## Documentary evidence and limits

The selected candidate is `python-sat` 1.9.dev5, uploaded 10 June 2026, marked
as a prerelease. Its PyPI record lists
`python_sat-1.9.dev5-cp313-cp313-win_amd64.whl`, tagged for CPython 3.13 and
Windows x86-64, approximately 1.9 MB. Published SHA256:
`47fd9ad27445d6a5e88e3fc5f9d9fca785ea4afb7c402d8fa5087dfbc5148c94`.
MIT is declared in its metadata. This pins a candidate; it is not a byte or
runtime check. [Versioned PyPI record](https://pypi.org/project/python-sat/1.9.dev5/),
returned lines 32–34, 53, 68–70, 146–148 and 606–623.

The live API page identifies itself as 1.9.dev16. It documents `get_model()` for
SAT, `get_proof()` with proof logging enabled, a `g4` proof example, and limited
calls that may return unknown. Timer interruption is documented with
`solve_limited(expect_interrupt=True)`; interrupting an ordinary non-limited
solve is explicitly undefined. These are documentary requirements for the future
adapter, not tested behavior of the older wheel. No signal/timer combination is
assumed safe without a local check.
[Official solver API](https://pysathq.github.io/docs/html/api/solvers.html),
returned 195–213, 522–562, 585–608 and query excerpts on limited calls.

The project repository identifies MIT and lists several included engines, but
the actual Windows binary's engine availability and bundled licenses were not
read. The declared project license does not certify every upstream component.
[Official repository](https://github.com/pysathq/pysat), returned 203, 222–241,
405–407. No full-page, exact source-commit or latest-release claim is made.

## Research decision and preservation

Select only the documented `g4` candidate for subsequent qualification; no engine
grid or natural-case run is authorized by this review. A later preregistration
must pin the package bytes and API behavior. Accept scientific SAT evidence only
after checking the complete model and an original key/word/rule witness. A bare
UNSAT result is unverified until its proof is independently checked; a timeout
is unknown. No preference for a manuscript language follows from solver choice.

All four complete managed tool returns and their arguments are retained under
literature/raw/LR109. These are managed text returns, not raw HTTP response bytes.
Mechanical audit verified the call budget and nine source anchors. No payload,
source example, corpus, image, protected text, install, GPU, Azure or reset was
used. No external researcher was contacted.
