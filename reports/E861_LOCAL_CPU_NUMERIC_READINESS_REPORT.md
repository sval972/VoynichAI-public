_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E861 — Selected existing local CPU operations pass

19 October 2026. CLOSED. Registration3bb7130a2; inventory amendments9bc4d61c5/
0d19ad9ad committed before their implementations; qualified release2542343d1.
P0 PASS_SCOPED_PROVENANCE300; P1 SELECTED_CPU_NUMERICS_PASS;
P2 SELECTED_SYNTHETIC_OPERATIONS_ONLY_NOT_FULL_DEPENDENCY_COMPATIBILITY;
P3 NO_OPENCLIP_WEIGHT_MODEL_OR_NATIVE_ADMISSION.

## Plain-language explanation

**Question.** Can the already retained local Torch and torchvision copies carry
out the small CPU operations needed before testing a botanical model?

**Approach.** We froze their current installed-byte identities and exact import
path order, then ran explicit tiny matrices/vectors and a generated7x5 RGB image.
A separate Python runtime checked the numbers using independent loops and
standard-library mathematical formulas, without importing Torch or NumPy.
There was no manuscript, botanical source image, trained model or training.

**Findings.** The expected Torch2.6.0+cu124, torchvision0.21.0+cu124,
NumPy2.3.5 and Pillow12.3.0 loaded from the fixed locations. Matrix multiplication,
layer normalization, softmax, exact-form GELU and cosine passed. Maximum error
was2.220446049250313e-16 for float64 (limit1e-12) and1.642373922416951e-7
for float32 (limit2e-6). RGB byte/255 conversion matched exactly; normalization
maximum error2.5034395534362375e-7 was below2e-6. No frozen criterion failed.
The five numeric operations and RGB conversion repeated exactly within the
repeated; do not infer repeat determinism for that operation from this result.

**Limits.** These are selected small-operation results, not bounds on a full
model's accumulated numerical error, complete dependency compatibility, or
recognition ability. We also found real installed-file/RECORD inconsistencies.
They are preserved, not explained away:30 NumPy/Pillow entries differ from
their declarations, and199 nonself torchvision literal rows lack a checksum.
The cause remains UNKNOWN. Actual current hashes identify the tested local
copies; they do not prove equivalence to original wheels, publisher authenticity,
software safety or complete transitive/OS/DLL attestation. No language, key,
plant identity, meaning or translation is established.

**Next step.** Pin exact missing OpenCLIP dependency package versions and bytes,
then qualify a separate offline package runtime. Model weight acquisition,
font/layout and final executable E856 control protocol remain separate gates.
This CPU result permits no protected manuscript or native-model application.

## Actual observed errors

| Operation | float64 maximum absolute error | float32 maximum absolute error |
|---|---:|---:|
| matmul | 0 | 0 |
| layer_norm | 0 | 6.6339071791432502e-08 |
| softmax | 2.7755575615628914e-17 | 2.2313210168434239e-08 |
| gelu | 2.2204460492503131e-16 | 1.6423739224169509e-07 |
| cosine | 5.5511151231257827e-17 | 2.3578624497311296e-08 |

All arrays finite/expected shapes/CPU/registered dtypes. LayerNorm used population
variance/eps1e-5, softmax stable row-max subtraction, GELU the erf formulation,
cosine L2 denominator without learned scales. Reference math.fsum/math.erf on
basePython3.13 versus actual Torch CPU on bundledPython3.12.14. RGB reference
used the registered integer formula and struct float32 rounding; normalization
compared against independent float64 formulas. No crop/resize/BICUBIC behavior
was tested here. No stochastic training/augmentation or GPU tensor/kernel.

## Installed-byte identity, discrepancies and preserved failures

Current inventory12,187 unique physical payloads/4,723,251,773bytes, plus2,718
explicit generated-bytecode exclusions. Literal source rows and path aliases
remain separate; unique physical counts do not collapse source observations.
Torch v2 checkpoint:10,938 nonbytecode files/4,649,015,511bytes. Torchvision
403 literal nonbytecode rows represent203 additional physical files; raw Windows
slash/backslash aliases retained. NumPy923/Pillow123 rows newly fingerprinted.

V1 inventory required declared hashes too broadly and stopped at torchvision's
empty LICENSE hash after Torch finished. Original code/guard/log/raw copies
preserved; that attempt's per-file Torch list was not persisted, so only its
count log survives. V2 prospective amendment explicitly marked missing hashes
UNKNOWN and preserved literal Windows aliases, with per-distribution checkpoints.
V2 then stopped on a NumPy RECORD size discrepancy. Its completed Torch/
torchvision lists and failed original final-inventory absence are preserved.

The bounded diagnostic found900 NumPy and114 Pillow declared-checksum matches,
one unhashed self-RECORD each, and22 NumPy/eight Pillow mismatches. Twenty-eight
DLL/PYD files differ in length by15,664bytes; two console launchers by15,666.
This is an observed length pattern, not a signing/corruption explanation. No
binary bodies/PE headers were semantically reviewed or source bytes rewritten.
The exact literal paths, declared hash/size, actual size/SHA256 are frozen in
data/metadata/E861_preimport_inventory_amendment_v3.json. Only those exact30
tuples were admitted as KNOWN_RECORD_MISMATCH_CURRENT_BYTES_ONLY before any
target import or numerical output; a changed/new mismatch still refuses.

V3 links the already completed immutable Torch/torchvision checkpoints, freshly
checking metadata/RECORD and file sizes but not claiming a fresh global payload
hash replay. NumPy/Pillow got new full current-byte fingerprints. Neither source
RECORD nor installed environment was edited; discrepancies never relabelled
matches. This tests exact local current bytes, not original-wheel integrity.
Both pre-import failures remain visible, no original inventory was backfilled.
No target-import pipeline had started during either failure, so no actual P0
partial was added; twelve original P0 partial scopes remain.

## Runtime observations and qualification

Producer used -I -S -B and explicit fixed direct-site order: projectTorchsite,
bundledsite, projectkrakenoverlay. No .pth/user-site/sitecustomize activation.
Actual sys.path retained, including repeated project-root insertions by helpers;
the observed package origins match the prescribed sites. Other transitive module
files recorded without claiming a complete prospectively frozen dependency
closure.2,007 loaded-module file records/1,275 selected-inventory module matches,
not unique physical-file counts. Those module files matched current snapshot
hashes and were freshly checked by the independent final. Native DLLs not
represented as Python modules are not fully attested by that observation.

No explicit network requests; the pre-import socket.connect/getaddrinfo audit
hook observed zero attempts. This is not OS-firewall/wire proof. All writable
application cache/TEMP paths were explicit project paths. Existing packages and
bundled runtime read-only; no environment/package installation or source change.
Torch thread setting was local to its owned process; all allocations CPU.

19 source-free numeric/receipt cases, including hand-computed matrix gold,
analytic zero/symmetry/cosine cases, IEEE float32 rounding and malformed values/
shape/device/dtype/nonfinite/version/origin/repeat/network/RGB coverage. Eight
actual staged driver/checker cases used labelled SYNTHETIC receipts, not Torch
results; import-refusal/network cases were injected contract fixtures, not real
imports or connections. Five strict-byte readers/three real process controls.
Inventory qualifications v1/v2/v3 separately preserved, ten release-gate cases,
two selected archive-runtime identities and two numeric math-runtime identities.
No target package imported during qualification or payload inventories.

Freeze280 project bindings/24 selected runtime files, four initial registration
git-show byte checks and two amendment-commit checks, local release commit and
completed exclusive launch permit preceded actual target imports. Fingerprints
are selected, not complete OS/stdlib/security proof. Actual pipeline25.46s,
scalar ASCII summary COMPLETE/paired strict bytes, no second view/shortening.
Small recorder direct base Python/no separate guard claimed. Monitored guards
clean except the two explicitly preserved pre-import return1 results; no monitored
storage stop, not global disk-health proof. No OpenCLIP/weights/model/source
images/native bodies/features/statistics/training/holdouts. E855 original missing
artifacts, E853 negative/E854 exploratory/E856 design/E858 licensing discrepancy/
E859 review limits/E860 static assets/E847 reserved flags/exclusions remain.
Raw checksums/separate witnesses/frozen results/splits/LFS/commit map/closed
scopes unchanged. No push/publication/contact/Azure/reset.
