from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E552_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E552_qualification_output_binding.json')['bindings'],**load('data/metadata/E552_native_output_binding.json')['bindings'],**load('data/metadata/E552_observation_freeze.json')['bindings']};verify_bindings(bindings)
for tag in ['E552_SOURCEFREE_PIXEL_PATH_QUALIFICATION','E552_FIXED_NATIVE_PIXEL_PATHS','E552_INDEPENDENT_PIXEL_PATH_AUDIT']:check_guard(tag)
s=load('results/E552/v1/native_paths.json');g=load('results/E552/v1/prediction_grades.json');a=load('results/E552/v1/independent_luma_seed_path_audit.json');assert a['status']=='pass';assert g['P1']==all(r['deltas_gray'][str(c)]>8 for r in s['rows'] for c in [4,8]);assert g['P1'] is False and g['P2_observer_coarse_seed_roles'] is True
table='\n'.join('| '+r['annotation_id']+' | '+format(r['deltas_gray']['4'],'.8f')+' | '+format(r['deltas_gray']['8'],'.8f')+' |' for r in s['rows']);report='reports/E552_PIXEL_CONNECTION_BOTTLENECK_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E552 — Fixed pixel-connection margin fails its all-example prediction

**P1FAIL:** the registered upper-to-lower minus lower-crossbar bottleneck margin is not greaterthan8graylevels for allthreeexamples underbothadjacencies. Fiveofsixconditionspass, but1603/four-neighbor fails at4.265625. **P2coarseseed-roleobserverPASS:** the fixed seeds lie on the visibleuppermark and left/rightlowerink under the one-view nonexpert assessment. Seedroleplausibility is not pigmenttruth.

| Annotation | Four-neighbor delta,graylevels | Eight-neighbor delta,graylevels |
|---|---:|---:|
{table}

The lowercrossbar bottleneck itself is157.53515625/four and151.8203125/eight for1603, comparedwith143.7421875/both for1601 and127.359375/four,125.49609375/eight for1602. These are literalweightedgrayscalegraph costs, not scores on a standardizedpigmentcontrast scale. The faint1603lowerink observation is recorded afterview, not used to revise/exclude the failure. No seedmovement, tunedmargin, intensitynormalization or masking. Everypixelremains; allpaths/costs/seeds anduint16lumaplanes retained.

A minimumbottleneck route minimizes the brightestpixel required for a connection on the discretegrid. It is NOT a tracedpenstroke, shortestpath or proof of physicalink. Some upper-to-lower routes take largebackground-like detours; even a lowbarrier canreflect texture/staining. A highbarrier canreflect a faint/erasedconnector. Four/eightadjacency sensitivity is explicit; the eight-neighbor delta canincrease even thoughindividualbottlenecks neverincrease, because its two terms change differently.

Twelve fixtures and all21870cases(729ternary2x3planes×15distinctendpointpairs×2adjacencies) agree with a separatecomplete-simple-path oracle. The erased-versus-absentcounterexample has identicalobservedpixels andidenticalanswers; no method can recover physicaldifferences absent from the observation. Afterfrozenoutputs/onefixedroleview, independentthreshold-reachability auditing verifies all12nativepaths' minimalbottlenecks, scalarRGBcosts, seeds, adjacency and {a['source_and_raw_display_pixels_checked']:,} source/rawdisplaypixels without productionDijkstra. SharedPillowPNGcodec disclosed. Overlayroutes are diagnosticderiveddrawing, not new analyticalinput or independentlyvalidated humanstrokeinterpretations.

This is reusedselectedTRAINf1rmaterial, aftercategoryunblinding, not fresh/blindconfirmation. Exactlyonefixedsheetview, no toolresizenotice; viewbudgetexhausted. Sourceimages andearlierE550apparentmarkgaps remainunchanged/uncertain. E548alignmentUNKNOWN/E549weakcontrast/E550clippedneighborcases preserved. No nativeword/sound/primitivecount, origin/script/cipher/languageproof, newsource/protectedtext, GPU/Azure or network. Allguards clean.

## Plain-language explanation

**Question.** Does the picture give a clear numerical separation between the small uppermark and the connected lowerstrokes?

**Approach.** We fixed three seedpoints per example and measured the brightnessbarrier along the easiestpixelroute, checking both edge-only and diagonal connections.

**Findings.** Twoexamples show a largebarrier difference. The thirdfails our fixedmargin under onegridrule, so the originalall-examplepredictionfails. Somecomputedroutes wander throughbackgroundtexture.

**Limitations.** Pixelconnections are not necessarily inkconnections. Fading, papertexture andfaintlowerstrokes canchange the result. This does not establish whether a mark is a separatecharacter or what it means.

**Next step.** Keep this failure and the unchangedmetric. Test its transfer on separatelyfixedadditionalTRAINoccurrences with verifiedsourceframes andseedroles; investigate photometricconfounding with independentcontrols rather than changing the margin to make thisexamplepass.
''',encoding='utf8')
dump(Path('results/E552/retention_validation.json'),dict(status='pass_arithmetic_and_preserved_native_prediction_failure',P1=g['P1'],P2_observer_coarse_seed_roles=g['P2_observer_coarse_seed_roles'],conditions_passed=5,total_conditions=6,manual_views=1,physical_connector_absence_or_character_units=False))
print(dict(sealed=seal('E552',report,'E552 pixelbottleneck diagnosticP1FAIL(5of6marginconditions;1603four-neighbor4.265625),seedrolesobserverPASS.21870oraclecases/12nativepaths audited; backgrounddetours/photometriclimits retained, no physicalgap/units proof.', ['src/imaging/minimax_pixel_path.py','tests/test_minimax_pixel_path.py'],'Three selected TRAIN pixel-graph diagnostics, with failed universal margin and unresolved pigment/character topology',bindings)))
