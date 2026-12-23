_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1093 — Owned actual-console byte delivery

## Plain-language explanation

**Question.** Can a fixed output helper carry every byte of a prepared ASCII
window unchanged through the real Windows console and tool-return path, in both
interpreter contexts? Can text-mode output change those same invented bytes?

**Approach.** Register and freeze one invented marker containing LF, an empty
line, an existing CRLF and a terminal LF. Test helper limits and whole-output
checkers before actual trials; commit the qualified frozen release locally.
Run four fresh processes in fixed order: controller TEXT, controller BINARY,
bundled TEXT, bundled BINARY. Check full runtime/binding/fixture inputs before
one write. Retain each complete original tool object before its first marker
display and ending clock. Compare whole outputs by direct byte equality and a
separate scalar/newline scan. Preserve process intents, terminal metadata and
exact argument/time/hash links. No source document or source payload is read.

**Findings.** Both binary outputs preserve every original fixture byte exactly, in the controller and bundled contexts. Both text-mode outputs match the preregistered Windows LF-to-CRLF expansion, including an existing CRLF becoming CRCRLF. Both independent whole-output validators agree for all four first complete tool returns.

**Why it matters.** A visible, complete window can still fail an exact-byte
contract if a console changes line endings. The helper makes that boundary
testable before future evidence readings. These tests supply prospective delivery
qualification, not manuscript evidence or a replacement for a failed source run.

**Limitations.** This is one host and two interpreter contexts with four invented
outputs. Checkers share the runtime, fixture provenance and hash library; they
are not independent historical or semantic witnesses. Process IDs and context
receipts are self-reported, linked to exact issued tool arguments and completed
returns, not forensic process attestation. Ending clocks have one-second
resolution, explicitly bounded by the next second. Full selected runtime/file
hashes do not attest every OS/UI/internal dependency or future environment.
The reproduced owned mechanism is only a plausible explanation for E1092; its
actual quarantined return was never reopened or normalized to prove a cause.

**Next step.** Preserve this exact helper and qualifications. A future DISTINCT
source question may bind the unchanged helper to its fixed prepared path/hash/
whole cap in a new frozen wrapper, with complete original return saved before
once display and exact receipt before judgment. Do not use this to replay E1092,
repair its receipt, assess its source text or rescue it through another page,
diagram, query, copy, client or cap. No source followup is automatic.

## Complete per-flow decisions

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "primary": true,
  "rows": [
    {
      "flow": "controller_TEXT",
      "status": "EXPECTED_COMPLETE_PROFILE",
      "profile_match": true,
      "A": {
        "flow": "controller_TEXT",
        "context": "controller",
        "mode": "TEXT",
        "profile": "WINDOWS_TEXT_LF_EXPANSION",
        "complete_return": true,
        "output_bytes": 77,
        "output_SHA256": "198bde985381d8f8e7e500fdb427474346b069abb53151d3f62a34f49dbf707e",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      },
      "B": {
        "flow": "controller_TEXT",
        "context": "controller",
        "mode": "TEXT",
        "profile": "WINDOWS_TEXT_LF_EXPANSION",
        "complete_return": true,
        "output_bytes": 77,
        "output_SHA256": "198bde985381d8f8e7e500fdb427474346b069abb53151d3f62a34f49dbf707e",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      }
    },
    {
      "flow": "controller_BINARY",
      "status": "EXPECTED_COMPLETE_PROFILE",
      "profile_match": true,
      "A": {
        "flow": "controller_BINARY",
        "context": "controller",
        "mode": "BINARY",
        "profile": "BYTE_IDENTICAL_BINARY",
        "complete_return": true,
        "output_bytes": 70,
        "output_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      },
      "B": {
        "flow": "controller_BINARY",
        "context": "controller",
        "mode": "BINARY",
        "profile": "BYTE_IDENTICAL_BINARY",
        "complete_return": true,
        "output_bytes": 70,
        "output_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      }
    },
    {
      "flow": "bundled_TEXT",
      "status": "EXPECTED_COMPLETE_PROFILE",
      "profile_match": true,
      "A": {
        "flow": "bundled_TEXT",
        "context": "bundled",
        "mode": "TEXT",
        "profile": "WINDOWS_TEXT_LF_EXPANSION",
        "complete_return": true,
        "output_bytes": 77,
        "output_SHA256": "198bde985381d8f8e7e500fdb427474346b069abb53151d3f62a34f49dbf707e",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      },
      "B": {
        "flow": "bundled_TEXT",
        "context": "bundled",
        "mode": "TEXT",
        "profile": "WINDOWS_TEXT_LF_EXPANSION",
        "complete_return": true,
        "output_bytes": 77,
        "output_SHA256": "198bde985381d8f8e7e500fdb427474346b069abb53151d3f62a34f49dbf707e",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      }
    },
    {
      "flow": "bundled_BINARY",
      "status": "EXPECTED_COMPLETE_PROFILE",
      "profile_match": true,
      "A": {
        "flow": "bundled_BINARY",
        "context": "bundled",
        "mode": "BINARY",
        "profile": "BYTE_IDENTICAL_BINARY",
        "complete_return": true,
        "output_bytes": 70,
        "output_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      },
      "B": {
        "flow": "bundled_BINARY",
        "context": "bundled",
        "mode": "BINARY",
        "profile": "BYTE_IDENTICAL_BINARY",
        "complete_return": true,
        "output_bytes": 70,
        "output_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "fixture_SHA256": "cada49e7d1da7efe94dbb3e70f9ecc161aa69a93a161d096dec1055eed76cef6",
        "source_APIs": 0
      }
    }
  ]
}
```

## Correctness and preservation

Owned helper/validator qualification passed 151 controls, including exact complete
oracles, ASCII limits, empty/NUL-byte/newline boundaries, pre-write refusals with
zero callbacks, malformed path/hash/type/cap/missing/device/non-ASCII inputs,
short-write refusal, full hand ledgers and one-byte/field/line mutations. Another
108 controls distinguish complete incompatible output from malformed/incomplete
returns and reject process/PID/context/clock/fixture/freeze mismatches. The first
owned harness used the reserved Windows device filename nul.bin; its guard and
files remain unchanged. The production is_file check refused before its writer.
A new harness edition changed only the ordinary test filename, kept the helper
unchanged, and explicitly tested device refusal. No actual tool trial was retried.

All four original actual tool envelopes, commands, intents/terminal metadata,
ending clocks, raw invented bytes/checksum, independent ledgers, failure editions,
code/runtime/parent bindings and report remain local. No source/PDF/parser/image/
font/OCR/network/model/native/protected/holdout APIs or source findings. E1092
original receipt partial/None and its permanently missing normal stages unchanged.
Preserve31partials/four complete technicalnonpasses, older raw versions/checksums/
witnesses/uncertainty/frozen failures/splits/exposures/E847/LFS/LOCAL commit map.
inside project; installed runtimes readonly. No contact/reviewer collection/push/
publish/cloud/provision/reset. Continue humanapproximately1%allowance target with
finishing/checkpoint/localcommit reserve. Structural fit is not translation;
no Voynich language/cipher/key/sound/meaning or decipherment established.
