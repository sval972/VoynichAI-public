_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E865 — Five verified wheels; final response refused by the HTTP gate

19 October2026. CLOSED. Registrationcdbb1b2ee; qualifiedreleasee5694c0e8.
P0PASS_SCOPED_PROVENANCE815/P1NOT_READY;
P2ZIP_CONTENTS_CODE_LICENSE_RUNTIME_UNREVIEWED;
P3NO_PACKAGE_PARSE_INSTALL_MODEL_OR_NATIVE_ADMISSION.

## Plain-language explanation

**Question.** Do six exact dependency files match the sizes and checksums
declared in the retained release metadata, before inspecting or running them?

**Approach.** Six fixed public URLs were requested once, in order, with no
redirects, retries, substitutions or automatic installation. The frozen rule
required a complete accepted HTTP response, expected size and nominal ZIP
signature before starting a separate native checksum program. Python and that
native program then had to match the original declared SHA256. Every original
response was retained separately from any verified named file copy.

**Finding.** All six GETs completed, retaining3930099bytes. The first five files
passed: timm0.9.16, ftfy6.1.3, huggingface-hub0.20.3, sentencepiece0.2.0 and
safetensors0.4.2. Each has expected size and matching declared/Python/nativeSHA.
The last file, wcwidth0.2.13, retained34166bytes and the expected PythonSHA,
but was refused as STATUS_OR_MEDIA_NOT_READY. Its native checker was therefore
not launched and no verified named edition was created. The all-six prediction
is FALSE/P1NOT_READY. This is a complete source refusal under the registered
stop rule, not a missing technical stage or a new original P0partial.

**Limits.** The exact status/media cause has not yet been separately diagnosed
or displayed. The matching Python checksum does not retroactively pass the
frozen HTTP gate or substitute for its missing native check. No archive contents,
package metadata/license/code or import were inspected; these files are not
installed and the botanical model has not run. Checksums are byte-identity
evidence, not publisher signatures, security or recognition evidence. No language,
key, Voynich word-picture link or translation is established.

**Next step.** Register one offline audit of the retained wcwidth response's
status/media predicate and independent native SHA256 of its retained body.
Freeze its expected identity first. No new request or revised original media
rule; preserve E865NOT_READY. If verified separately, use that new byte edition
with the other five for a registered archive/metadata/dependency-closure audit.

## Exact retained identities

Raw original entities: data/raw/external_methods/E865/00..05/00_entity.bin.
Five separate verified named wheel copies in00..04;05named wheel is ABSENT.
Literal URLs, names, declared sizes/checksums and prior history:
data/metadata/E865_preregistration.json and E865_source_history_preparation.json.
These derive from LR162five descriptors plus E864new safetensors descriptor,
not six successful LR162selections. Original LR162/E863negatives/E862absence
remain unchanged. Six history lookups UNKNOWN/manual known reports/protocols
reviewed; bounded rawfilename scan none, not first-use/globalcache absence proof.

| Index | File | Bytes | Python SHA256 | Native agrees |
|---|---|---:|---|---|
|00|timm-0.9.16-py3-none-any.whl|2249737|bf5704014476ab011589d3c14172ee4c901fd18f9110a928019cac5be2945914|yes|
|01|ftfy-6.1.3-py3-none-any.whl|53395|e49c306c06a97f4986faa7a8740cfe3c13f3106e85bcec73eb629817e671557c|yes|
|02|huggingface_hub-0.20.3-py3-none-any.whl|330096|d988ae4f00d3e307b0c80c6a05ca6dbb7edba8bba3079f74cda7d9c2e562a7b6|yes|
|03|sentencepiece-0.2.0-cp312-cp312-win_amd64.whl|991994|7a673a72aab81fef5ebe755c6e0cc60087d1f3a4700835d40537183c1703a45f|yes|
|04|safetensors-0.4.2-cp312-none-win_amd64.whl|270711|dcff0243e1737a21f83d664c63fed89d1f532c23fc6830d0427279fabd789ccb|yes|
|05|wcwidth-0.2.13-py2.py3-none-any.whl|34166|3da69048e4540d84af32131829ff948f1e022c1c6bdb8d6102117aac784f6859|not started|

All PythonSHA values equal their original declarations. Exact response headers/
media/status/error graphs/EOF records remain in item receipts, not inferred
from successful byte counts. No strict wire-framing validation claim. Raw data
are local/ignored/hashbound, not a promise a fresh clone contains the files.

## Correctness, release and exposure

33 source-free peritem cases/three real opaque binaryfixtures with Python-native
hash agreement/ten peritem staged branches/five strict-byte readers/three real
owned-process controls. Five additional batch/profile/cap cases/seven actual
batch staged branches (six successes, early source refusal, required failure/
timeout/missing, deadline, corrupt summary).13fresh HTTPResponse tests and
ten batch release-gate cases. Synthetic network receipts explicitly marked;
source bytes or GETs in qualification. No source-free failure here.

E857machinery reused with recorded adapter hashes/changes and originals unchanged.
Freeze700projectbindings/13selected runtime-native fingerprints/four registration
git-show byte checks; fresh fingerprints are selected identities, not complete
OS/crypto/truststore attestation. Completed clean freeze guard/exact local
require_escalated launcher records trusted tool call, not independent human
approval proof. Actualguard11.05seconds/six top-level owned network children+
five native hash children, all ended. No redirects/retries/followups. Original
independent final once815bindings, one4734ASCII-scalar summary COMPLETE and
strict-byte paired return. Small recorder direct basePython/no separate guard
claim. Monitored guards clean, not global disk-health/security proof.

No archiveparse/extraction/install/target imports/weights/model/source images/
native bodies/features/statistics/training/holdouts. Twelve original P0partials/
E855absences/E853negative/E854exploratory/E856design/E858license conflict/
E859limits/E860assets/E861current-byte and repeat limits/E847reserved flags/
exclusions/raw checksums/separate witnesses/uncertainty/frozen protocols/results/
splits/LFS/mapping/closed scopes preserved. No push/publication/researcher contact/
Azure/reset. Research ACTIVE toward29%remaining.
