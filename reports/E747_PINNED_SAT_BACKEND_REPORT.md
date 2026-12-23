_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E747 — Pinned SAT package: payload checks pass, runtime gate fails

16 October 2026. **NOT_READY_RUNTIME_EXIT_FAILURE**. Fixed qualification scope
closed. No natural or native passage was run with this backend.

## Plain-language explanation

**Question.** Does a published local solver work correctly and reliably enough
to try the new Boolean approach on a larger constructed text?

**Approach.** We preserved one exact Windows package, checked its published
checksum and all internal file hashes, inspected its license and relevant API,
then tested the fixed solver on the nine tiny systems with known complete answers.

**Finding.** All 12 scientific fixtures passed. The saved outputs matched all
12 valid keys and 35 full-key checks. However, after writing its final results,
the process crashed while shutting down. A completed output file is not enough
to pass our runtime gate. The backend is not ready for larger research work.

**Significance.** We caught a software reliability issue before applying the
method to a natural passage. The result preserves the useful small checks while
preventing an unreliable dependency from being treated as a qualified tool.

**Limitations.** The exact crash cause is unknown. No storage errors were reported
by the guard; this was a failed software process exit. We have not proved that
proof logging, interruption or any particular library component caused it.

**Next step.** A separately registered tiny subprocess diagnostic can distinguish
proof-logging behavior from basic solver behavior. Do not rerun the natural key
controls, change solver engines or install another version to conceal this failure.

## Acquisition and static admission

Exactly two public GETs, without redirect or retry: versioned PyPI JSON and its
single selected wheel, `python_sat-1.9.dev5-cp313-cp313-win_amd64.whl`. Published
SHA256 `47fd9ad27445d6a5e88e3fc5f9d9fca785ea4afb7c402d8fa5087dfbc5148c94`
matched all 1911147 downloaded wheel bytes. Source/error receipts
are retained. [Versioned package record](https://pypi.org/project/python-sat/1.9.dev5/).

All 50 wheel payloads (4816426 uncompressed bytes) were retained;
49 RECORD hashes/sizes verified, with the RECORD file itself conventionally
unhashed inside RECORD and independently bound by the whole-wheel checksum.
The exact WHEEL/METADATA and 1,109-byte MIT license were read in full. The wheel
declares CP313 Windows64 and requires six; the existing six file's origin/hash
was recorded. No optional extra or additional download was requested. Package
source-commit identity and all embedded upstream license provenance remain
unverified beyond the supplied package notice.

The first extractor rejected standard `.data/scripts` entries before extraction
or import. Its code, empty destinations, logical failure and clean storage guard
are preserved. A pre-import additive v2 allowed only that exact inert nested
script directory. All 14 script files were kept under the project-local payload;
none was placed on PATH or executed. Metadata header line endings were parsed
without changing raw bytes. This is a project-local payload extraction, not a
claim that a standard wheel installer was executed.

Sixteen selected Solver/Glucose4 methods and top-level imports were retained
with exact source line anchors, not a full-package source review. The pinned
implementation creates proof logs with Python TemporaryFile; its directory was
explicitly set to project-local tmp/E747_solver before import. Imported package,
solver-wrapper and native-extension origins/hashes were checked against the
project-local payload. System Python/six were read, not modified.

## Saved qualification results and failed gate

Only unchanged E746 tiny CNFs were supplied. Fixed engine g4, defaults, no
candidate phases or language priors; full visible-key blocking enumerated the
same 12 keys across nine systems. All 35 fully assigned maps agreed with the
earlier independently checked exhaustive references. SAT Boolean models and
their grammar paths were independently verified. Saved UNSAT statuses are
labelled **UNSAT_UNVERIFIED**: their tiny-case answers agree with exact frozen
references, but saved DRUP logs were not checked in this scope.

The registered pigeonhole 8/7 interrupt/clear probe returned P2=PASS.
The adapter cancels/joins its timer, clears an interrupt before another call,
and distinguishes UNKNOWN from UNSAT. These tests do not establish general
asynchronous cancellation safety or prove the origin of the later crash.

**3221226505 (0xc0000409)**, not success. The original summary's
all_complete flag reports only that it wrote its calculation results; the
separate qualification gate explicitly overrides it. P0 runtime qualification
FAIL, P1 saved tiny-answer agreement only, backend_ready=false. This is not a
language/model rejection and supplies no natural-scale performance evidence.

## Independent audit and preservation

The auditor imported no backend, adapter, encoder, pruner or solver helper. It
checked package/RECORD/extraction bytes, both metadata derivatives and all 16
selected source sections; replayed the v1-to-v2 exact code amendment; checked
runtime origins, all saved SAT models, keys, grammar paths and blocking clauses;
and joined every full-map status to frozen E746 exact truth. It accepted the
failed process status as a blocking runtime gate rather than suppressing it.
a package security audit.

All acquisition, inspection and audit guards reported no Disk 154/NTFS 140
No GPU, Azure, new corpus/held-out/native text, system installation or allowance
reset was used. The original wheel and failed implementation remain unchanged.

Gate ·
[Payload audit](../results/E747/v1/independent_audit.json) ·
[Protocol](../experiments/E747_PINNED_SAT_BACKEND_PROTOCOL.md)
