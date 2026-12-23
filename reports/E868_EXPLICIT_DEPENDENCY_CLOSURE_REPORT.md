_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E868 — The fixed target has a complete declared dependency plan

19 October2026. CLOSED. Registration5f572ce1f; qualifiedrelease25ddfb6d5.
P0PASS_SCOPED_PROVENANCE914/P1DECLARED_TARGET_DEPENDENCY_CLOSURE;
P2METADATA_PLAN_ONLY_NOT_INSTALLED_OR_FULL_RUNTIME_COMPATIBILITY;
P3NO_REQUEST_INSTALL_TARGET_IMPORT_WEIGHTS_MODEL_NATIVE.

## Plain-language explanation

**Question.** Can the seven retained package archives and a fixed set of existing
local distribution records satisfy the dependencies declared for our actual
Python3.12/64-bit Windows target, with no requested extras?

**Approach.** We froze the target environment and candidate order before source
requirements were evaluated. The seven planned archive records took priority,
followed by the existing Torch, bundled and Kraken-overlay sites. An incompatible
first candidate could not be replaced by a later version. Two parser versions
and independently written graph walks evaluated platform/Python/extra conditions
and checked every applicable version constraint, retaining inactive branches
and all incoming constraints rather than silently installing optional packages.

**Finding.** Both implementations agree on31reachable/chosen distributions,
440declared requirement rows,39applicable rows and401inactive rows. There are no
missing, ambiguous, incompatible or unsupported active dependencies in this
fixed registry. The complete-declared-closure prediction is TRUE. Seven chosen
records are available archives awaiting construction of the planned overlay;
24are existing distribution metadata claims. mpmath, sentencepiece and wcwidth
have no declared Requires-Python header; that absence is explicit, not proof
they import or support every Python version.

**Limits.** This checks what metadata declares. It does not prove undeclared
imports, native extensions, ABI/CPU operations, weight loading or the full model
work. Existing payloads are not newly attested by metadata; E861's exact known
current-byte discrepancies and limited numeric/repeat results remain. The two
parser versions share upstream ancestry and possible bugs, so their agreement
is weaker than independent grammar implementations. Manual synthetic cases and
separate graph traversals strengthen the check but do not remove that limit.
No botanical recognition or manuscript language, key, meaning or translation
is established.

**Next step.** Register construction of one new project-local overlay from the
seven exact retained wheel archives, without a resolver or package execution.
Check paths, collisions, source/member hashes and resulting files independently;
preserve existing environments. Then separately qualify target imports and
their exact origins/offline CPU behavior before weights or E856image inference.

## Source witnesses and target

Planned seeds: open-clip-torch2.24.0, timm0.9.16, ftfy6.1.3,
huggingface-hub0.20.3, sentencepiece0.2.0, safetensors0.4.2, wcwidth0.2.13.
Embedded header snapshots from E858 and E867frozen computational records;
existing candidates from the fixed28-name/three-site operational inventory,
30raw METADATA copies/437777bytes. Raw copies, exact current original hashes,
Name/Version identities, separate sites and source/presence distinctions kept.
No latest-version lookup, dynamic resolver, source substitution or request.

Explicit measured target: CPython3.12.14, win32/Windows/AMD64, os_name nt,
platform_release10/platform_version10.0.19045, implementation_version3.12.14,
python_version3.12, python_full_version3.12.14, extra empty string. All marker
membership explicitly allowed prereleases; actual selected release/local strings
kept, including Torch2.6.0+cu124 and torchvision0.21.0+cu124. No suffix deletion.
Active dependency extras/direct URLs would have made the plan NOT_READY;
none occurred. Missing would mean selected-registry absence, not global absence.

E867's original48000-character metadata summary remains CLOSED after its cap
failure: empty reading directory/no intent/projection/return/input, no retry or
shorter alternative. Here only derived closure verdicts and chosen metadata
identities were displayed; no original optional-requirement/header/license/tag
dump. Full computational requirement literals/parsed specifiers/input hashes/
applicability/graph records retained. The original E867literal release-versus-
embedded requirement comparison has not been human-reviewed or substituted.
E865negative/absences and separate E866wcwidth edition remain distinct.

## Correctness and preserved source-free failures

59 manually expected parser cases on packaging26.3/bundled3.12 and packaging24.2/
base3.13: ranges/local versions/compatible and exact operators/prereleases,
all explicit environment keys/and-or/parentheses/platform/Python/extra conditions,
invalid syntax/direct URL/extras parsing.28 independent synthetic graph cases
cover cycles, every incoming constraint, missing/ambiguous/first-tier selection,
no fallback, Python constraints/empty/absent/multiple headers, active extras/URL
refusal, invalid URL spacing and registry/node/requirement bounds. Seven staged
summary cap tested. Explicit unchanged E865reader5/processcontrols3/releasegate10
reuse, not fresh replay; new changed paths freshly qualified before source.

Two original source-free failures are retained with exact code/inputs/guards:

- Library v1 incorrectly expected False for an EMPTY implementation_version.
  packaging26.3 returnedFalse;24.2 rejected that invalid version comparison.
  The real frozen target is valid3.12.14. Additive v2 tests valid nonmatching0.0
  for version-valued keys and records the original difference rather than claiming
  full equivalence. Original qualification_libraries.json remains ABSENT.
- Graph v1's inactive URL fixture lacked the whitespace separating URL and marker.
  Both parsers correctly refused INVALID_REQUIREMENT. Additive v2 retains the
  invalid form as a negative and tests a properly separated inactive form.
  Original qualification_graphs.json remains ABSENT. Engines/actual protocol
  were not changed to rescue the fixture; no actual source requirements had
  been evaluated at either failure. No original P0partial added.

## Release, results and remaining boundary

Tooling current files/raw METADATA/RECORD preserved separately, exact versions/
module origins checked. Existing candidate originals freshly hashchecked, no
environment changes. Freeze894project bindings/36selected runtime fingerprints/
four registrationgitshow checks. Completed clean freeze/local exact committed
identities are not publisher signatures/full OS/transitive/security attestation.

independent finalonce914bindings; one12187ASCII-scalar derived projection
COMPLETE/strict-byte paired return. No shortened retry. Small recorder direct
basePython/no separate guard claim. Monitored guards clean except two preserved
source-free qualification failures, not global disk-health proof. No target
package import, installation, new request, weights/model/source images/native
bodies/features/statistics/training/holdouts. Twelve original P0partials/
E855absences/E853negative/E854exploratory/E856design/E858license conflict/
E859limits/E860assets/E861current-byte/repeat limits/E847reserved flags/exclusions/
raw/checksums/separate witnesses/uncertainty/frozen protocols/results/splits/LFS/
mapping/closed scopes preserved. No push/publication/contact/Azure/reset.
Research ACTIVE toward29%remaining.
