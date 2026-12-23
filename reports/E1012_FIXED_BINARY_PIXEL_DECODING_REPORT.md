# E1012 — Fixed external pilot binary pixel decoding

## Plain-language explanation

**Question.** Can the eight previously fixed picture files be decoded
consistently before testing their relationship to the digital stroke files?

**Approach.** Pillow and a separate row-filter/bit decoder retain complete
source-order binary sample planes. Owned images with known answers test all
five filters, byte wrapping, bit packing, padding and failure cases. Complete
planes, ledgers, source identities and recomputed counts are compared.

**Findings.** The full-pilot decoding forecast is True; the both-sample-values forecast is True. The exact aggregate follows. Counts describe sample values, without a foreground choice.

**Limitations.** This is exposed modern development control data. Matching
pixel planes establish codec consistency, not image/stroke correspondence,
ink/penstroke/letter/writer truth, physical coordinates or native/H012readiness.
Unused low row bits are preserved separately and excluded from valid samples.
Both implementations share provider/cache/OS/Python and zlib algorithm family;
they do not give independent physical evidence. No human image or raw document
was viewed. Root license/all-file coverage uncertainty remains. No language,
cipher family, key or decipherment is established.

**Next step.** If justified, register a bounded digital correspondence test
with explicit mapping and rasterization assumptions, mismatched-pair controls
and no image viewing or native transfer. Decoding alone grants no such access.

## Preservation and scope

The first owned release runtime inventory failed because zlib is built in and
has no __file__. Prospective v2fingerprints the loaded Python DLL hosting that
built-in module. Original failure/code remain; scientific decoders unchanged,
source pixel decodes were0until qualified release.

Original source copies, checksums, separate decoder sample/packed/filter files,
full ledgers, private errors, qualifications, terminals and exact original
aggregate return remain. Complete negative, unsupported and incomplete results
are distinct. No alternate sample/cohort/codec/source/cap repair. All owned
children ended. No provider evaluation, unselected body, physical/native/holdout
admission. Preserve27original partials,47/28/26native splits/exposures, closed
scopes/tails, LFS and saved local commit map. All artifacts local, no install,
push/publication/contact/cloud/provision/reset.

## Exact aggregate

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "EXACT_BINARY_SAMPLE_PLANES_READY_ONLY",
  "prediction_pass": true,
  "secondary_prediction_pass": true,
  "projection": {
    "primary": true,
    "secondary": true,
    "documents": [
      {
        "ordinal": 0,
        "source_bytes": 175,
        "source_SHA256": "edfb7027cac8f37e25322dc5728fc314942b03dc6b6c6e389f4a298f6e4ca2b1",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 559,
        "ones": 10466,
        "plane_SHA256": "75172f1a884248db355a32a686af9fd595537ef97555a3f3c08cba5462d9afa5",
        "plane_bytes": 11025
      },
      {
        "ordinal": 1,
        "source_bytes": 279,
        "source_SHA256": "51f1af4a919b0d9d580ebe017807912ae638afcef03aee12ba6469b807175f59",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 857,
        "ones": 10168,
        "plane_SHA256": "9aea7cebf969e6c6568dbfcc2868919634a80618cb347650be92bf6420470a05",
        "plane_bytes": 11025
      },
      {
        "ordinal": 2,
        "source_bytes": 183,
        "source_SHA256": "fbe0724336293343674858ad6fa843a7a7aa9bf4ffc39339b605e28f8e83141b",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 722,
        "ones": 10303,
        "plane_SHA256": "891d5fa6926216dc5099da69adcc6ee511029d576ab1f59d2f2a728019bec6d6",
        "plane_bytes": 11025
      },
      {
        "ordinal": 3,
        "source_bytes": 237,
        "source_SHA256": "ed8df0f3dd2d41d00ae09de699d27e05fa2d39642dc9507b064baf8fbb67bf2d",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 774,
        "ones": 10251,
        "plane_SHA256": "460d38ebbc39c4bc225d658337a0225cae142ba8b46d83e21e01861d66fe88b8",
        "plane_bytes": 11025
      },
      {
        "ordinal": 4,
        "source_bytes": 193,
        "source_SHA256": "bb6716a37578fc4d40fba8c14cf50534f991b52c526bbbb3e3d56a4e19aae619",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 584,
        "ones": 10441,
        "plane_SHA256": "2981eb2434f53fca9f4980a00d43f8c1ad30ddf14d6520b1c205bb77b1bd64ed",
        "plane_bytes": 11025
      },
      {
        "ordinal": 5,
        "source_bytes": 233,
        "source_SHA256": "b34a7eeb422a045f9eebe763bd66209923deb635e49eb95d03911836fbeb5f68",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 545,
        "ones": 10480,
        "plane_SHA256": "4fe73298aa9e709195a7c9453f02f2c309c26f397c6504aca4e20ae885194a16",
        "plane_bytes": 11025
      },
      {
        "ordinal": 6,
        "source_bytes": 164,
        "source_SHA256": "8d21e7287fa69e52d85b2945e09609530e63ddb0931da18d7eec953661ff79d8",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 642,
        "ones": 10383,
        "plane_SHA256": "b462bff0ec5a206e7d4a24106b52cffc7f9b7a30994038fc660928e8286df41b",
        "plane_bytes": 11025
      },
      {
        "ordinal": 7,
        "source_bytes": 226,
        "source_SHA256": "65654c99afc1a260cf90bc7c64089eeaf0a10f786288005e4246e537f70295a4",
        "condition": true,
        "width": 105,
        "height": 105,
        "zeros": 754,
        "ones": 10271,
        "plane_SHA256": "86f8b116cd3dbe0540a9cfd5b397b2bbb06450e01d88d479cb38bbb5fa27a25b",
        "plane_bytes": 11025
      }
    ]
  },
  "complete_ledgers_identical": true,
  "complete_valid_sample_planes_identical": true
}
```
