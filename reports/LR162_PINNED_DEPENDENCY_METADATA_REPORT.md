_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR162 — Six release identities, five fixed wheel descriptors

19 October 2026. CLOSED. Registrationf7947662a; qualifiedrelease4e1bf1004.
P0 PASS_SCOPED_PROVENANCE735; P1 SIX_RELEASE_IDENTITIES_METADATA_ONLY;
P2 NOT_READY; P3 NO_PACKAGE_BYTES_INSTALL_RUNTIME_MODEL_OR_NATIVE_ADMISSION.

## Plain-language explanation

**Question.** Are six explicitly chosen dependency releases identifiable, with
the exact package files proposed for a later reproducible local OpenCLIP test?

**Approach.** We registered six exact PyPI metadata URLs and six fixed filenames,
tested the workflow without real requests, froze/committed it, then made one
request to each URL. Two separately written predicates checked identities and
file descriptors. No package files or documentation links were followed.

**Findings.** All six package/version identities were confirmed. Five exact
wheel descriptors qualified. The proposed safetensors0.4.2 selection did not;
the registered all-six-descriptors prediction is FALSE. Its cause is UNKNOWN
from the frozen displayed projection: selected_wheel is null. Do not assume
the filename is absent, a particular field is wrong, or that another filename
would work. The original P2NOT_READY result is preserved without retries or
alternate version/tag/file selection.

The ftfy metadata declares wcwidth >=0.2.12,<0.3.0. Huggingface-hub and
safetensors list numerous optional-extra/marker strings. They are retained
literally, not all treated as unconditional installation requirements. License
fields/classifiers are source claims only; all six license_expression fields
are explicitly null, safetensors license is empty. Sentencepiece/wcwidth root
Requires-Python is an empty string while their selected-file value is null;
these distinct source assertions remain separate.

**Limits.** Release metadata is not verified package bytes, executable runtime
compatibility, software safety, complete dependency/terms resolution or model
ability. These are prospective candidates, not the model authors' established
pins or latest/optimal versions. Parser/hash/HTTP primitives are shared, so the
two predicates are not separate JSON grammars/security or publisher-authorship
audits. No plant identity, manuscript language, key, meaning or translation is
established. E861's current-installed-byte discrepancies remain unresolved.

**Next step.** Register a bounded offline audit of the retained safetensors
metadata to identify which frozen selection condition failed. No additional
request or alternative file is authorized by LR162; a later prospective
eligibility method would need a new explicit registration and retain this
negative unchanged. Model weights and E856 execution remain gated.

## Exact source requests and identities

Six GETs/HTTP200, total236,216 entity bytes; no redirect/retry/range/resume,
cookie/credential/proxy or substitution. Original headers/body/stream/error/
UTC records retained, complete bounded EOF. Source JSON bodies:

| Package/version | Exact URL | Bytes | Raw SHA256 |
|---|---|---:|---|
| timm 0.9.16 | https://pypi.org/pypi/timm/0.9.16/json | 40918 | 09c97e5ea5fe04880b4cd304bc401b2bd51c42bb1875e841a2e4891469d07228 |
| ftfy 6.1.3 | https://pypi.org/pypi/ftfy/6.1.3/json | 8503 | ae6f751cbe4d05cbedd178773ad224104b802445699be493fb4eac2ac82429ea |
| huggingface_hub 0.20.3 | https://pypi.org/pypi/huggingface_hub/0.20.3/json | 13953 | 69d94a0f6afde557b3d24fc92602906b2653359ca1e446dd87239e8723c28d79 |
| sentencepiece 0.2.0 | https://pypi.org/pypi/sentencepiece/0.2.0/json | 55154 | cea250053584e271c8783081468ace68f0f0550e083fadf28a0aa2853ab1cd5f |
| safetensors 0.4.2 | https://pypi.org/pypi/safetensors/0.4.2/json | 100252 | b12cb0f874ca687a2ed6a5fce33f4bfab35ec850c74dd64b4b9a8c1510cd4537 |
| wcwidth 0.2.13 | https://pypi.org/pypi/wcwidth/0.2.13/json | 17436 | aad7c377b7d98e5ccfa49318b4e4f9516d1dcd9ada7346192b1e2e3e490fe279 |

## Fixed selected descriptors only, not downloaded

| Package | Registered filename | Selected bytes | Declared SHA256 |
|---|---|---:|---|
| timm | timm-0.9.16-py3-none-any.whl | 2249737 | bf5704014476ab011589d3c14172ee4c901fd18f9110a928019cac5be2945914 |
| ftfy | ftfy-6.1.3-py3-none-any.whl | 53395 | e49c306c06a97f4986faa7a8740cfe3c13f3106e85bcec73eb629817e671557c |
| huggingface_hub | huggingface_hub-0.20.3-py3-none-any.whl | 330096 | d988ae4f00d3e307b0c80c6a05ca6dbb7edba8bba3079f74cda7d9c2e562a7b6 |
| sentencepiece | sentencepiece-0.2.0-cp312-cp312-win_amd64.whl | 991994 | 7a673a72aab81fef5ebe755c6e0cc60087d1f3a4700835d40537183c1703a45f |
| safetensors | safetensors-0.4.2-cp38-abi3-win_amd64.whl | NOT_READY | UNKNOWN |
| wcwidth | wcwidth-0.2.13-py2.py3-none-any.whl | 34166 | 3da69048e4540d84af32131829ff948f1e022c1c6bdb8d6102117aac784f6859 |

Exact URL/metadata rows for the five selections remain in the original final
and projection; none were followed. Safetensors metadata reported110 release
file rows, but no alternate filename/tag list was displayed or examined here.
Original full arrays are retained/hashbound for a possible new registered audit.
No absent-file or predicate-specific explanation is invented. Source Python/ABI/
platform tags and positive descriptor checks do not establish import success.

Core observed metadata: timm Python>=3.8 and torch/torchvision/pyyaml/HFhub/
safetensors strings; ftfy Python>=3.8,<4 and wcwidth constraint; HFhub Python
and many extra-marked strings; sentencepiece requires_dist null; safetensors
Python>=3.7 and extra-marked requirements; wcwidth a Python<3.2 marked backport.
No PEP508 marker/specifier/extras solver ran. In particular, strings such as
HFhub's urllib3<2.0 under dev/all/testing remain conditional, not automatically
a conflict with the existing selected environment or an instruction to install.

License claims: timm/ftfy Apache-2.0, HFhub/sentencepiece Apache,
safetensors empty+Apache classifier, wcwidth MIT; expressions null. No full
software/weight/dataset legal conclusion. Frozen long-license omission rule
would preserve raw values/hash and omit long display; actual displayed values
were short. Description/readme bodies unreviewed; project URLs unfollowed.
E858 OpenCLIP license/header/classifier discrepancy is a separate witness issue
and is not resolved by these dependency metadata labels.

## Correctness, release and operations

92 source-free cases;13 unchanged HTTPResponse framing tests freshly run;
ten staged driver/checker cases; five strict-byte readers/three real process
controls. Six exact-name/file positives, null/missing/dependency/Unicode/long-
license preservation, unsafe URL/hash/size/name/schema and strict JSON cases,
bool length-match refusal, all-six fixed authorization guards, summary caps and
committed-release gate negatives. Fake network receipts explicitly SYNTHETIC,
not actual GETs; entity checks ran as owned real children. Completed HTTP404,
wrong identity or missing wheel still ran the fixed remaining metadata window;
incomplete transfer/required-stage failure stopped later requests and could not
pass P0. Missing/failed/timeout/deadline/corrupted result paths were rejected.
Qualification passed first attempt, real network requests0 during qualification.

Freeze639 project bindings/9 selected TLS runtime fingerprints and four git-show
registration byte checks completed before local release commit. Separate gate
verified committed exact freeze/completed clean guard, issuing exclusive permit
before GETs. Actual execution used require_escalated; its scope record is not
proof of a human approval click or cryptographic authorization. Original final
ran once before one20,688-scalar ASCII projection COMPLETE/exclusive intent/
strict-byte paired return. No shorter or repeated view. Small recorder direct
base Python/no separate guard claimed. All12 actual network/entity children
ended, all monitored guards clean; not complete OS/truststore/global storage
health or strict wire-framing proof. No package bytes/install/import/runtime/
weights/model/images/native bodies/features/stats/training/holdouts. E855
original missing artifacts/12 original P0partials, E853 negative/E854 exploratory/
E856 design/E858 discrepancy/E859 limits/E860 assets/E861 installed-byte
uncertainty/E847 reserved exposure flags/exclusions remain. Raw checksums/
separate witnesses/frozen results/splits/LFS/commit map and closed scopes kept.
No push/publication/researcher contact/Azure/reset.
