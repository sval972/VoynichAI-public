from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E546_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E546_qualification_output_binding.json')['bindings']};verify_bindings(bindings);assert load('results/E546/qualification/independent_metadata_policy_audit.json')['status']=='pass'
for tag in ['E546_SOURCEFREE_FIXED_FRAME_ZERO_QUALIFICATION','E546_INDEPENDENT_FIXED_FRAME_METADATA_AUDIT']:check_guard(tag)
report='reports/E546_FIXED_FRAME_ZERO_POLICY_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E546 — A separate fixed-baseframe policy qualifies before native headers are seen

Twelve fixtures and3072complete metadata cases qualify the limited frame-zero policy:96accepted/2976refused, independently replayed. A literal manuallyconstructed multi-IFDTIFF verifies metadata-only inspection with pixel load forbidden, then verifies that cropping returns frame0pixels even when lowerlevels deliberately differ. No actual nativefile/header/image or manualview occurred.

This policy is independently motivated by [IIPImage's format documentation](https://iipimage.sourceforge.io/documentation/images), which describes tiled resolution layers, and its [classicIFD/SubIFD explanation](https://iipimage.sourceforge.io/2023/03/ome-tiff-whole-slide-microscopy). Such layouts can store multiple resolutions of an image. That is a possible packaging issue for the dataset, not a claim about its unseen actualfiles or runtime. Two queries/two officialopens preceded registration; no sampleimages were viewed.

Frame0is fixed before data and must have the external expected dimensions. Up to32mainIFDs are inspected by boundedmetadata seeks; nontrivialorientation, unqualifiedmode/depth, repeatedfullsizepages, nonhalvingresolution chains and page/maskflags refuse. Laterlevels must strictlydecrease by floor/ceilhalving, with absent/reduced-onlyflags. Missingflags/orientation remainexplicit, SubIFDs are recorded but neverfollowed/decoded, and no laterframe is selected because it fits or looks preferable. Otherformats are outside this narrowpolicy. Onlyqualifiedframe0may subsequently be decoded under its pixelbound; source/body/frame/semantic roles remain unverified.

Original E539/E544/E545singleframe rules and any eventualoutcomes stay unchanged. This source-free alternative was frozen before seeing the actualTIFFheaders; it does not retroactively change a failedrule or permit arbitrarymultipage access. Independent matrixaudit imports no productionclassifier. Header/decoder primitivePillow remains shared and explicitlypinned; this is not generalfilevalidation, proof of pyramidcontentidentity, or nativepaleography. Guards clean, noGPU/Azure/LM/networkfileacquisition.

## Plain-language explanation

**Question.** What if a scanfile contains several zoomlevels of the same image?

**Approach.** We checked the image-server documentation and tested a separate rule that always uses the first full-sizeframe, inspecting only the metadata of any smallerlevels.

**Findings.** The artificialtests confirm that the rule preserves the chosen baseframe and refuses unrelated or incompatible layouts.

**Limitations.** We have not yet seen the realfile's structure. This rule does not prove the file's folio, annotationframe or letterboundaries.

**Next step.** After verifiedsource/exactTRAINfile acquisition, apply the unchangedrule to its headers, then separately inspect the qualifiedbaseframe.
''',encoding='utf8')
dump(Path('results/E546/retention_validation.json'),dict(status='pass_sourcefree_fixed_frame_zero_policy',fixtures=12,complete_cases=3072,accepted=96,refused=2976,actual_native_headers_or_pixels=0,original_singleframe_policy_unchanged=True))
print(dict(sealed=seal('E546',report,'E546 docs-motivated fixedframe0policy12fixtures/3072metadatacases independentlypass,96accept/2976refuse. FrozenbeforeactualTIFFheaders; otherframepixels/SubIFDsnotdecoded, originalsingleframerules unchanged.', ['src/imaging/fixed_base_tiff.py','tests/test_fixed_base_tiff.py'], 'Source-free fixed-baseframe TIFF policy qualification, not native pyramid/frame confirmation',bindings)))
