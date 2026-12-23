_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1081 — Fixed Segar first-poem image pair, technical acquisition

## Plain-language explanation

**Question.** Can both exact image addresses supplied for the first English and
charactery poem copies be downloaded completely and opened by two existing image
decoders at their own declared dimensions?

**Approach.** Freeze the pair chosen before pictures: English folio1v and
charactery folio2r. Request each address once with fixed time/byte/header rules,
retain original bytes and errors separately, and independently check complete
transfer and the actual reviewed execution context. For each admitted file,
separate Pillow and GDI+ processes fully materialize the unchanged image. Compare
their complete common format/dimension/single-frame decisions, preserving their
different decoded representations separately. A second implementation checks the
joint rule: both must pass, and the two original files must have different hashes.

**Findings.** Status FIXED_PAIR_TWO_DECODER_CONTRACTS_PASS; primary True. The complete
technical result for BOTH fixed images appears below. This scope made no human
image display, so it says nothing about readability or the actual depicted text.
An unsupported or incomplete image is unassessed, without selecting a replacement.

**Limitations.** Successful software decoding does not authenticate foliation,
physical leaves, English/charactery assignment, photography, original scale,
word boundaries, alignment or generation rules. Different original file hashes
are not independent historical witnesses. Different pixel hashes across Pillow
RGB and GDI+ BGR/color handling are not an agreement test. JPEG envelope markers
and decoder acceptance do not certify every JPEG syntax rule. HTTP EOF/flush
does not certify strict wire framing or power-loss durability. Runtime hashes
cover the declared files, not all OS/native dependencies or an isolated machine.
E1078 incipits/cover wording primed this source; future observations are guided
DEVELOPMENT, never blind independent readings. Catalogue rights wording stays a
source assertion without legal/publication interpretation. No Voynich ancestry,
language, mechanism or translation follows from acquiring this historical control.

**Next step.** Review both technical outcomes. If the complete pair is ready,
register a fixed limited first physical inspection of both unchanged whole
overviews, with separate observations, a strict display budget and honest unknowns.
Use the already qualified exact-byte/opaque-wrapper presentation policy. Do not
repeat a generic wrapper study or E1070's narrower MIME planning error. Do not
automatically change resolution, crop, folio, poem or row if detail is inadequate.
If the pair is not technically ready, close this budget without a winning subset.

## Complete technical outcome

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "status": "FIXED_PAIR_TWO_DECODER_CONTRACTS_PASS",
  "primary": true,
  "targets": [
    {
      "role": "ENGLISH",
      "body_status": "COMPLETE",
      "decoder_status": "TWO_DECODER_CONTRACT_PASS",
      "primary": true,
      "complete_common_contracts_identical": true,
      "common": {
        "format": "JPEG",
        "dimensions": [
          875,
          1024
        ],
        "frame_count": 1,
        "admitted": true
      },
      "source_bytes": 133169,
      "source_SHA256": "18154b817f54894c4d86f02210d0af4dae1e7ce173572928df9bae75fe524750"
    },
    {
      "role": "CHARACTERY",
      "body_status": "COMPLETE",
      "decoder_status": "TWO_DECODER_CONTRACT_PASS",
      "primary": true,
      "complete_common_contracts_identical": true,
      "common": {
        "format": "JPEG",
        "dimensions": [
          904,
          1024
        ],
        "frame_count": 1,
        "admitted": true
      },
      "source_bytes": 109111,
      "source_SHA256": "7fcadef49624111c57bfda8957ba9019625f9ee9db1c51005b01368ffbb7daa6"
    }
  ],
  "distinct_retained_source_bytes": true,
  "pixel_hash_cross_engine_equality_claimed": false,
  "human_pixel_views": 0
}
```

## Scientific correctness and execution evidence

Owned decoder/transport/whole-return qualification passed 125 checks,
11 real decoder cases (including both declared
geometries and a pixel-cap refusal), and16 faults across both decoder positions.
Separate joint-rule/retention qualification passed 156 checks,
18 outcome combinations and a hand-specified whole common-decision oracle.
Both target positions have transfer/decode refusal and identical-byte cases;
metadata/hash/length/EOF/error/timeout mutations are refused. Independent source
headers/retention checking and a separately implemented joint-rule verifier run
on the actual outcomes before the final technical summary.

Owned stage-marker/runtime preflights passed in the prospective reviewed network
and ordinary decoder contexts, with genuine external invocation chains saved.
The network stage hashes the relevant unchanged E1067 runtime; the decoder stage
retains the complete relevant E1069 installed Pillow/GDI+/PowerShell footprint.
No PDF launcher is used or checked in this image experiment. Code, installed
runtime files, parent seals and inputs were frozen and locally committed before
the source stage. Every actual request command/terminal chain is retained.

The inherited artificial response fixture emitted a finalizer warning; its
original log is preserved. Four additional owned acquire.finally checks confirm
response closure on success, header refusal, read failure and preservation
failure, with no unraisable exception. No source or decoder rule was changed.
All decoder commands/PIDs/terminals/private ledgers/checksums are retained.
The whole bounded technical window was received once; its complete original
Raw images are locally retained/checksum-bound and Git-ignored; no remote-clone
availability is promised.

Zero human pixels, image derivatives, OCR, alternate resolution/format/host/
client/folio/poem/service/copy, source retries or followups. Zero native/protected
features/statistics/models/split-role changes or actual human-review collection.
Preserve raw/checksums/separate witnesses/uncertainty/frozen protocols/failed
results/splits/exposures/29 original partials/four technical nonpasses/holdouts/
E847 quarantine/LFS/migration mapping/all closed budgets. No E1074/E1053 replay,
recovery or missing normal-stage backfill. No push, publication, contact, cloud
provisioning or reset. Structural fit is not translation; no Voynich language,
key, sound, meaning or decipherment is established.
