from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E529_preregistration.json');f=load('data/metadata/E529_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E529/v1/independent_source_identity_audit.json');assert a['status']=='pass';check_guard('E529_PINNED_COORDINATE_SOURCE');check_guard('E529_COORDINATE_SOURCE_IDENTITY_AUDIT');report='reports/E529_PINNED_ARCHETYPE_COORDINATE_SOURCE_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E529 — Version2.7 source supplies a conditional bottom-origin formula

The dataset's documented2.7 tag exists and is pinned to commit0bdbbb7fbc3162cf5afd64728113895f4cd85c58, treec80ea924adeabda3c2a0e939e3f42c5ad3d381f7. Four prespecified source files pass Git-blob/size/SHA256 checks after eight public GETs; the independent selection/identity audit agrees. Nothing is imported or executed. The77-byte archived project configuration only imports Docker defaults and contains no local coordinate override. Exact dataset runtime identity is still UNESTABLISHED because the documentation also names mutable Docker latest. [Creator repository](https://github.com/kcl-ddh/digipal), [dataset documentation](https://zenodo.org/records/18827108/files/README.md).

## Attributed version-specific behavior

The2.7 Annotation code explicitly describes bottom-relative Y. Its top-relative option computes H−y before enclosing the transformed points. If the first Y is negative, it first adds H to all Y values. Rotation is about the bounding-box center. The cutout helper requests top-relative coordinates and treats positive rotations specially, extending a retrieval square. Thumbnail output also depends on server version/settings. Cached dimensions can refresh if the image reference changes. The legacy getter acknowledges single-quoted stored objects. [Pinned models.py](https://github.com/kcl-ddh/digipal/blob/0bdbbb7fbc3162cf5afd64728113895f4cd85c58/digipal/models.py).

For an unrotated positive-coordinate ring, that version implies a top-relative floating rectangle `(xmin, H−ymax, xmax, H−ymin)`. This supplies a source-grounded candidate conversion; it is not yet an exact-raster result or a copied thumbnail implementation. Float-to-pixel containment, orientation tags, TIFF frames, image dimensions/bytes and the actual archived runtime must be qualified separately. A positive numeric range alone could not distinguish top from bottom. A CRS label does not independently establish geographic meters here.

The other fixed files concern annotation editing/caching/client behavior; the relevant2.7 source functions and original bytes are preserved. The bounded selection was determined from paths before bodies, not chosen to make a crop look right. No broader source hunt, annotation-label access or manuscript image rendering occurred. Both storage guards are clean (about5/3guarded seconds). No network service, Docker, database, GPU/Azure, contact or publication.

The original JSON-only E528 refusals remain. The software's legacy-format note is separate corroborating source context, not a reason to overwrite them or substitute apostrophes blindly; the project retains its qualified bounded literal view. Code conventions likewise do not make the third-party selections correct primitives, identify scribes or assign sounds.

Next qualify the restricted zero-rotation coordinate transform on complete small controls and its domain against already permitted TRAIN geometry, without pixel selection. Establish whether exact original rasters can be acquired safely. Before a potentially long1.9GB transfer, probe range/resume support and measure transfer timing; notify expected duration, storage and checkpoints. Protected/refused source IDs remain excluded from pixel decoding even if a mixed compressed source archive is later preserved.

## Plain-language explanation

**Question.** Which way do the stored image coordinates run?

**Approach.** We pinned the software version named by the dataset and read its calculations as text, without running it.

**Findings.** That version counts vertical coordinates from the bottom; its crop calculation flips them for a top-based image.

**Limitations.** We still need to verify the exact pictures and applicability to this saved database. Correct coordinate arithmetic does not identify a character or reading.

**Next step.** Test the conversion and source-image transfer before displaying any training-page crop.
''',encoding='utf8')
dump(Path('results/E529/retention_validation.json'),dict(status='pass_pinned_source_conditional_frame_formula',tag='2.7',commit=a['commit'],source_files=4,exact_runtime_unestablished=True,native_pixels_or_labels=0,no_code_execution=True))
extra=[s.as_posix() for s in Path('data/raw/E529_Archetype_source').rglob('*') if s.is_file()]
print(dict(sealed=seal('E529',report,'E529 pins creator2.7tag/commit0bdbbb7f; code documents bottom-Y and top crop H−y, legacy literal format. Fourfiles/8GETs audited, archived config onlyimportsdefaults. Exactruntime/raster unverified, no code execution or pixels; qualify zero-rotation transform and transfer readiness.',extra,'Version-specific technical source interpretation; no raster or annotation truth',bindings)))
