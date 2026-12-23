_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E850 prospective qualification/staging clarification v3

19 October 2026, before any actualsourceGET. Original v1 policy failure and
original v2 code/emptyfixture/log/guard/nativecommand receipts are preserved.
Native certutil returned0x800703ee/ERROR_FILE_INVALID on the zero-byte fixture;
the guards recorded no Disk154/NTFS140event. This observation is not a diagnosis
of global disk health or proof all empty files are unsupported on every system.

## Plain-language change and unchanged positive gate

Our two registered source files have exact positive sizes. An empty response
cannot pass their byte-identity gate. Reclassify the retained zero-byte fixture
as an explicit negative control: native refusal must end/wait and raise a
failure, never fabricate a digest or admit it. Preserve its actual raw error.
All three nonempty binary fixtures must still match Python on all three native
MD5/SHA1/SHA256 digests, before any real source. If nonempty hashing fails or
any storage event occurs, stop; do not assume the zero-byte explanation.

The v3 independent asset checker rejects a wrong byte count or wrong nominal
signature before invoking the native hash utility. This is an early negative
decision, never a successful hash check. It records hash fields UNKNOWN/null
when not run. A complete HTTP200empty response, for example, becomes a source
size refusal with retained bytes/receipts instead of an unsupported native
empty-file command. It cannot pass with a fabricated empty hash. Add a staged
empty200negative case before real source; no source outcome is yet known.

Positive admission remains exactregisteredsize+nominalsignature+both declared
MD5/SHA1 and producer/reference agreement on MD5/SHA1/SHA256. Metadataexpected
sizes/checksums, sourceURLs/redirectpolicy, budgets, no-retry rules, P0/reading/
no-parse/no-pixels/no-model/no-native gates and scientific prediction unchanged.
qualifier apply the early refusal and explicit negativefixture expectation.

Requalify full v3 with raw-digest parser, nonempty independent hash fixtures,
all stagednegative/positive/corruption cases and actualprocess/readers. Freeze
amendments/newqualifiedcode/runtime and localcommit before actualGET. Original
final still once, no backfill. Finalreport must distinguish both source-free
failures from actual scientific outcomes; elevenactualhistoricalP0partials
unchanged. No policychange/blockedscriptloading/certificate-store/network
utilitycommands, booksourceGET, parse/pixels/model/native data introduced.
All projectlocal and E847flags/closedscopes preserved. GoalACTIVEtarget29%.
