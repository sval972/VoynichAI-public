# E881 — Three fixed Windows-version source functions reviewed

19 October2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; COMPLETE_THREE_FUNCTION_SOURCE_SPANS_AGREE.
Original final P2BOUNDED_STATIC_DOCUMENTARY_REVIEW_ONLY unchanged; additive
documentary review complete with explicit gaps. No function was executed.

## Plain-language explanation

**Question.** What do the three functions named in E880's blocked-request frames
say about Windows-version queries, before choosing any future intervention?

**Approach.** An AST parser and a separately written tokenizer extracted exactly
the three preregistered function line spans from one hash-bound installed-source
snapshot. Their complete bytes/hashes and static occurrence checks agreed.
One bounded source view then supplied the documentary observations below.

**Findings (observations).**

- The selected _syscmd_ver source loops over ver, command /c ver and cmd /c ver, calls subprocess.check_output with shell=True and catches OSError or CalledProcessError. If every attempt fails, it returns its supplied system/release/version defaults.
- The selected _win32_ver source first attempts _wmi_query and catches OSError without retaining the cause. Its fallback obtains sys.getwindowsversion, then tries to parse _syscmd_ver()[2]. On ValueError it uses winver.platform_version or winver[:3] and formats those three integers as a version string.
- The public win32_ver calls _win32_ver and maps the resulting version through client/server release tables. Those tables and the other helpers were outside this review. The comment calling WMI canonical is a source statement, not independently validated here.

**Inferences, kept separate.**

- E880's three denied requests are consistent with the reviewed shell-command fallback, but static source alone does not prove all in-memory bindings or the unrecorded reason the earlier WMI route did not return.
- The reviewed code supplies a concrete process-free candidate data source: the built-in getwindowsversion result, especially platform_version. Measuring that data in the two pinned interpreters can precede any separately designed compatibility adapter. It does not require allowing the blocked commands.

**Limitations and unresolved context.**

- The _wmi_query implementation, exception cause in the earlier run, _norm_version helper, release tables, broader module/conditional context and E880 frames beyond nearest8 remain UNREVIEWED or UNKNOWN. No extra helper or frame view was used.
- No built-in version result, WMI query, shell command, source function or adapter was executed by E881. Correctness or equivalence of a future adapter has not been established, and old E877 requests remain UNKNOWN.

Current installed source is not signed publisher/release verification. Static
occurrences do not prove all dynamic bindings, complete control flow, execution
effects, equivalence to every in-memory function or old E877 request provenance.
The two parsers share Python/UTF8/hash ancestry, and documentary interpretation
is one reader, not external semantic peer review. Other module/conditional
context/helpers and E880frames beyond nearest8 remain unreviewed; no extra view
or retry. E880requests remain DENIED/fullruntimeNOT_READY; oldE877detailsUNKNOWN.
No manuscript meaning, key, language or translation is established.

**Next step.** Register E882 read-only sys.getwindowsversion observations in the two pinned interpreters, comparing declared named/sequential fields and platform_version with explicit uncertainty and no WMI/shell/source-helper execution. This would qualify only current API data; any narrowly scoped no-shell compatibility adapter requires a later separate frozen protocol. Keep old process denials/runtime failures and all model/native gates closed.

## Exact evidence and checks

Source43388B/SHA256f5ff83f15c841792be42709a6710dc8d7a9f72791c1ae4cad719b1fb0abe0a05; rawdata/raw/local_software/E881/platform.py.bin is
locally retained/hash-bound/ignored, not fresh-clone availability. History lookup
UNKNOWNcoverage and manual known E880metadata exposure, never firstuse/pristine.
Selected units: [{"name": "_syscmd_ver", "start_line": 262, "end_line": 314, "excerpt_bytes": 1855, "excerpt_SHA256": "ec809153ed4dec7dae60d954d12121712857db14a5b46f3222a8bd52a2540d8a"}, {"name": "_win32_ver", "start_line": 385, "end_line": 445, "excerpt_bytes": 2015, "excerpt_SHA256": "0801306336ce1c5811deced134de4b109f44200e993c9c45695de7c8d9f27f7b"}, {"name": "win32_ver", "start_line": 447, "end_line": 457, "excerpt_bytes": 424, "excerpt_SHA256": "6148c30725af990c77fb4d2d33cdfab150523b25e6ec3fd183a4053d2ddfbca1"}].
Static predicates{"check_output_shell_literal_true": true, "exact_three_command_literal": true, "private_version_direct_syscmd_call": true, "public_version_direct_private_call": true}; predictionall
occurrencesTrue. Unsupported grammars fail
closed, including lambda argument contexts; not a complete Python semantic proof.

Fresh34source-free cases/5staged failure paths;
E865reader5-process3-gate10 reused, NOT fresh replay. Freeze130
bindings/32selectedruntimefingerprints; final151bindings;
driver0.845866s. One6597ASCIIescaped source view
COMPLETE/exclusiveintent/strictpairedreturn; allownedchildrenended.181closed/
14originalP0partials unchanged. Protocol experiments/E881_FIXED_PLATFORM_VERSION_SOURCE_REVIEW_PROTOCOL.md;
original final results/E881/v1/independent_audit.json; documentary claims and
literal/span checks data/metadata/E881_documentary_evidence.json.
All old source/results/negativegates/missingoriginals/holdouts/E847flags/separate
witnesses/uncertainty/splitlogs/LFS/Gitmap preserved. No target imports/source
execution/device API/process permission/weights/model/images/native use, push,
publication/contact/cloud/reset.
