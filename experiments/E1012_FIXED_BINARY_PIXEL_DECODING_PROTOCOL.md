# E1012 — Fixed external pilot binary pixel decoding

22October2026, registered before pixel decode. No network or human image view.

## Question and forecasts

E1010verified eight fixed PNG structures but no pixel codec. E1011parsed the
paired stroke documents exactly, preserving nonuniform numeric gaps. Before
testing digital correspondence, can two decoders retain identical complete
binary sample planes for these exact eight images? PRIMARY forecast True:
all eight fully decode to105x105one-bit grayscale planes, and both readers agree
on every valid sample in source row/column order. SECONDARY forecast True:
each plane contains both sample values0and1. This tests codec/accounting only,
not image/stroke correspondence, ink truth, letters or manuscript interpretation.

## Identity, roles and new permission

Nine bounded known-SHA histories cover original image archive and eight selected
members. Record their results and manual E1007–E1011review; misses never prove
first use, independence or pristine data. Pin E1010separate A/Bactor descriptors,
audit/exposures and complete selected source bytes. Exactly ordinal0..7/slot0
from both retained witnesses only. All binary-exposed, structure-exposed,
EXTERNAL_CONTROL_DEVELOPMENT_PILOT/quarantined; native membership NOT_VERIFIED.
This is a limited new machine pixel-decoding exception; old exposure/default
records stay unchanged. No other member/archive, source retrieval, evaluation,
native text/image, human image display or new raw-document view is authorized.

## Decoder contract

Each complete source <=65536bytes; source identities before/after. A reuses
frozen E1010PNG structure readerA, bounded zlib framing and installed Pillow
mode1pixel decoder. B reuses separate frozen structure readerB and implements
byte unfiltering for PNGfilters0..4, MSB-first bit unpacking and row accounting.
They share Python/OS and zlib algorithm/runtime family; they are separate
pixel/filter implementations, not independent source or physical evidence.
No install/provider code, orientation transform, gamma/color conversion,
resizing, thresholding, crop, interpolation, normalization or foreground choice.

Support only bitdepth1/color0/compression0/filtermethod0/interlace0. Owned fixtures
may be1..128pixels per dimension; actual inputs must be105x105. One complete
zlib stream of exactly height*(1+ceil(width/8))decoded bytes is required, no
unused/trailing/member stream or unconsumed bytes. Bounded inflate cap expected+1;
overflow is None/censored, never silently truncated. Invalid complete structure,
stream/filter/codec failures are False; unsupported layout/chunk, size/process/
identity/output cap, unavailable decoder or reader disagreement is None.
Allowed chunk types: IHDR,IDAT,IEND and opaque uncompressed bKGD,gAMA,sRGB,pHYs,
tEXt,tIME. Other ancillary chunks, transparency and animation are unsupported,
not stripped/converted. Existing E1010CRC/order/EOF requirements still apply.
Pillow has no palette/alpha/color conversion in this supported class.

Unpack only valid width bits in each row; unused low padding bits are preserved
in B's private raw-unfiltered-row artifact, never counted as image samples.
Padding values need not be zero. Each pixel plane is exactly width*height bytes
containing0or1, source order. Preserve original packed source and B's unfiltered
rows/filter codes; A retains original decoder-packed row bytes separately.
Do not conflate padding copies with valid sample-plane equality.

Retain separate complete source binding/sample files, per-file results and
full canonical ledger. Parent compares every plane byte, validates complete
eight-file order/count, hashes/lengths and recomputed zero/one counts. Primary
False for complete agreed invalid decode; None for unsupported/incomplete or
disagreement, without subset/alternate decoder/sample/cap rescue. Secondary None
unless all eight complete valid planes, otherwise conjunction of both-value
conditions. No physical shape/penstroke/glyph/character/writer admission.

## Checks and execution

Owned images exercise all five row filters, byte wrapping, first row, dimensions
1/7/8/9/17/105/128, nonzero unused padding, all-zero/all-one/checker/irregular
planes, split/emptyIDAT, stored/dynamic deflate, CRC/stream/order/filter faults,
stream overflow/truncation/trailing data, unsupported layout/chunks and bounds.
Owned expected planes are a third oracle, not agreement alone. Both-position
actor failure/missing/deadline, ledger/file mutation/truncation/absence and input
identity changes must refuse, with terminals/partials retained. Test aggregate
cap/original-return gates. Freeze code/config/qualifications and read-only runtime
fingerprints with standard runtime_files field; local release commit verified
using qualified bounded Git batches before actual. No original failed guard
is overwritten or relabeled. Preserve failed versions and absent originals.

Actors20s; expected under1minute CPU. Artifacts <=16MiB including4MiB reserve;
full per-reader ledger <=1MiB and all sample files <=128KiB. Qualified v6 owned-
tree storage guard; stop/wait/checkpoint on caps. No GPU/install/Azure.
Only one authored original aggregate <=4096ASCII bytes, no raw pixels/coordinates/
member names or image view, with exact original return/intent/receipt. Truncation
consumes the view without rerender/resizing/prefix. New report includes question,
approach, findings, limitations and next step. Seal/update state/session/local
commit. All27partials,47/28/26native splits/exposures/closed scopes/raw/checksums,
LFS/local commit map remain. No push/publish/contact/cloud/reset. No language,
cipher family, key, meaning or decipherment established.

## Plain-language purpose

The question is whether the picture bytes can be decoded consistently. Two
different pixel paths will be checked against images we construct ourselves
before touching the fixed examples. Agreement would make a later explicitly
registered digital correspondence test possible. It would not prove that the
picture and trajectory describe the same act of writing, or tell us how to
read Voynich. Negative/unknown outcomes and all remaining uncertainty survive.
