_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E876 — Separate version claims and a specifically verified null sink

## Plain-language explanation

E875stopped because it expected ftfy's code attribute to equal the distribution
version and because its audit refused Windows NUL writes. E876examined those
two observations without importing ftfy or repeating E875.

Two static parsers agree that the exact29,222-byte ftfy initializer has one
supported top-level binding at line30: `__version__ = "6.1.2"`. Its distribution
metadata says6.1.3. These are two different claims in the same retained edition;
we have not renamed the package or changed its source. E875did not save its
failed runtime attribute value/type, and static analysis does not retroactively
fill that gap or prove all future execution values.

Both Windows queries mapped the specific NUL name solely to `\Device\Null`.
After checking that identity, the reference opened the literal endpoint, checked
that its handle was a character device, wrote the fixed19synthetic bytes and
closed the handle successfully. This supports a narrowly defined future null-
sink exception, not permission for ordinary outside-project files or devices.
E875's denied attempts and NOT_READY result remain unchanged.

The next proposed E877would test separate frozen metadata6.1.3/code6.1.2
expectations and an exact, freshly verified null-sink policy before the original
limited runtime probes. It has not been registered or run: the user's29%allowance
stop target was reached, so this milestone is the stopping checkpoint. There is
no result about manuscript language, key, meaning or translation.

## Evidence

P0PASS_SCOPED_PROVENANCE/P1STATIC_VERSION_LITERAL_AGREES/
P2SPECIFIC_NUL_MAPPING_CHARACTER_SINK_VERIFIED/P3NO_TARGET_IMPORTS_MODEL_WEIGHTS_
IMAGES_NATIVE. Both preregistered predictions TRUE. Source SHA256
`5eec193c5cf2be9e037e404ae6201442f5b31c1813d3d9825a3d71101abfe0bc`;
source snapshot `data/raw/external_methods/E876/ftfy_init.py.bin`, unchanged from
the E869/E874/E875identified initializer. Raw snapshot remains local/hash-bound,
not a fresh-clone availability promise. AST/base3.13 and tokenize/manual/bundled
3.12 agree on exactly one supported literal6.1.2at line30column0. No surrounding
code, license, metadata header or replacement E867dump was displayed.

Each device query returned14WCHARs/last-error0 in a retained2048-byte buffer;
both buffer SHA256
`33992ca75a6eb10101136bbdd9a97c5d3803fd50962420d6eff218afad703d67`.
Both decoded targets are exactly the singleton `\Device\Null`. Reference
CreateFile/GetFileType/WriteFile/CloseHandle: validhandle/type2/write19bytes/
closedtrue, all recorded errors0. No other endpoint or ordinary file was tried.

Original driver1.480207seconds/storage guard5.011688seconds, no storage stop or
32selected runtime fingerprints/354original final bindings. One2,845-scalar
derivedASCII summary was viewed completely and paired with exclusive intent/
return.14original P0partials unchanged. All old missing-original paths, especially
E875's actual safetensors probe, remain absent.

## Correctness, limits and preservation

failure/corruption paths and four release cases passed. Two release cases load
Win32 ABI declarations in the actual interpreters without calling device
functions. Other device qualification uses fake adapters and proves the
controller does not open/write before mapping/type admission. E865reader5/
process3/gate10 are reused, not fresh replay.

A pre-read size assertion was added during implementation after the first
qualification, before the original freeze. Supplemental tests then exercised
negative controls passed. Original qualification/freeze were not rewritten;
supplement and completed guard were committed before the launch permit. This
is additional pre-launch correctness evidence, not a source/data-triggered fix.

Static scope is direct module-top-level assignments only, not complete control-
flow/import/effect analysis. The two analyses share Python/UTF8 primitives and
the same raw source. Device checks share ctypes/Windows kernel/hardware/storage;
the different decoders and handle/type/write check are not an independent OS
implementation. Mapping/handle replacement races, full DLL behavior and all OS
security are not atomically attested. A future policy must recheck current
identity and remain limited to the exact null sink; no general outside writes.

No target library import, model weights/instances, source image or native
manuscript data/feature/statistic/training was used. Existing software/source
editions and tokenization/witnesses/uncertainty/holdouts/LFS/Gitmap remain.
E874current baseline/E875negative/E870-E872partials/E873unregistered draft/
E855absences/E856design/E861differences/E867capstop/E847reserved-public flags
are preserved. No GET, push, publication, contact, cloud or reset redemption.
