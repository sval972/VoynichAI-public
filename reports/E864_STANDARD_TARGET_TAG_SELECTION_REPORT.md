_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E864 — One descriptor matches the standard target-tag order

19 October2026. CLOSED exploratory after LR162/E863negatives.
Registration928b34787; qualifiedreleasec8256d04a. P0PASS_SCOPED_PROVENANCE202;
P1STANDARD_TARGET_TAG_CANDIDATES/P2UNIQUE_BEST_DESCRIPTOR_EXPLORATORY;
P3NO_REQUEST_PACKAGE_BYTES_INSTALL_RUNTIME_MODEL_OR_NATIVE.

## Plain-language explanation

**Question.** Does a standard package-tag check find a safetensors0.4.2 file
for our explicit Python3.12/64-bit Windows target, where the earlier conservative
subset found none?

**Approach.** We froze an ordered list of42 target tags before applying it to
the retained metadata. One program used the existing packaging26.3 standard
CPython/compatible generators and filename parser. Another independently
enumerated those target tags and parsed filename components without importing
packaging, on a different Python runtime. Selection required one unique best
descriptor; no ties or alternate version/rule changes could be rescued.

**Finding.** Both programs select the same single file:
safetensors-0.4.2-cp312-none-win_amd64.whl. Its tag is rank2 in the frozen order;
the corresponding prediction is TRUE.108 other wheel rows fall outside that
target union and one row is not a wheel. The result explains the practical
limitation of E863: its explicitly incomplete subset omitted this tag family.
The original LR162failed six-file selection, E862literal filename absence and
E863zero-qualified result remain unchanged.

**Limits.** These are provider-supplied filename/size/checksum assertions. The
file has not been downloaded, its archive has not been checked and it has not
been imported. Tag compatibility does not prove the package or full model works.
The two implementations share Python/JSON/URL/hash primitives and the same
provider snapshot; they are not independent publisher/security evidence. No
botanical recognition, Voynich word-picture link, language, key or translation
is established.

**Next step.** Register exact acquisition of the five retained LR162 wheel
descriptors plus this new E864descriptor. Check literal URL/SHA history and known
exposures first. Preserve each raw archive, declared and independently computed
checksums and request records; no automatic dependency resolver or installation.
Then register archive/metadata verification and explicit dependency closure
before constructing a project-local runtime for the frozen E856control.

## Exact retained source and selected descriptor

Source data/raw/external_methods/LR162/04_entity.bin,100252bytes/SHA256
b12cb0f874ca687a2ed6a5fce33f4bfab35ec850c74dd64b4b9a8c1510cd4537;
one original GET https://pypi.org/pypi/safetensors/0.4.2/json.110file rows.
Known computational LR162/E862/E863 exposures, not first use/pristine data.

Source index35, bdist_wheel, yankedFalse,270711bytes, python_version cp312,
requires_python >=3.7. Exact unfollowed URL:
https://files.pythonhosted.org/packages/7c/22/27ba66710dda4cdca147ad5d8666d9cf0e2035c0aecb5f4de4e6b0e1bc49/safetensors-0.4.2-cp312-none-win_amd64.whl
Declared SHA256
dcff0243e1737a21f83d664c63fed89d1f532c23fc6830d0427279fabd789ccb.
One expanded tag, cp312-none-win_amd64; canonical expanded-tag JSON SHA256
f3501bde0561a5497243a303a7fe472887a27fcc70c2478b7db33a9700de41ba.
No Requires-Python/dependency marker resolution, source bodies or URLs followed.

## Correctness, release and exposure

81 source-free cases: exact42tag order agreement, native/stable/none ABI,
Python-specific compatible platform/any tags, compressed/case/duplicate atoms,
rank ordering/ties/no matches/caps, excluded OS/architecture/build/namespace/
version/tag grammar, URL/hash/size/yanked/schema and strict JSON. Six real staged
driver/checker cases, five strict-byte readers, three owned-process controls and
ten release-gate cases passed before actual source. No source-free failure here.

Before registration, analysis-tooling review read preserved tags.py lines231–694
to understand API semantics and adjacent helpers/docs. No target metadata or
generator evaluation there. Original OPinventory unreviewed-at-inventory flags
remain historical. Tooling raw copies/current-file hashes retained; no changes
or installation. Producer bundledPython3.12.14/reference basePython3.13,
-I -S -B; reference no packaging import. Synthetic parent tests also used the
pure-Python producer on basePython; actual producer exclusively bundled3.12.

Frozen ordered42tag canonical JSON SHA256
59647905eb644a43cbbe742fa215a361d65f3041db7145e32e4a91ae61d79a7b.
Freeze182project bindings/36selected runtime fingerprints/four registration
git-show checks; exact local committed release/completed clean freeze guard/
complete stdlib/transitive/OS/security/publisher attestation. Original independent
final once checked202bindings. One5901ASCII-scalar projection COMPLETE with
strict-byte paired return, one descriptor shown (also repeated in selected
field by design), no noncandidate filenames shown. No shortening/retry.
Small recorder direct basePython/no separate guard claim. All owned children
ended/monitored guards clean, not global disk-health proof.

No new requests/package bytes/install/target-package imports/weights/model/
source images/native bodies/features/statistics/training/holdouts. Twelve
original P0partials/E855absences/E853negative/E854exploratory/E856design/
E858license conflict/E859limits/E860assets/E861current-byte and repeat limits/
E847reserved flags/exclusions preserved. Raw/checksums/separate witnesses/
uncertainty/frozen protocols/results/splits/LFS/mapping/closed scopes unchanged.
No push/publication/researcher contact/Azure/reset. GoalACTIVEtarget29remaining.
