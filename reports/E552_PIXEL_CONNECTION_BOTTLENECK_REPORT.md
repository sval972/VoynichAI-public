# E552 — Fixed pixel-connection margin fails its all-example prediction

**P1FAIL:** the registered upper-to-lower minus lower-crossbar bottleneck margin is not greaterthan8graylevels for allthreeexamples underbothadjacencies. Fiveofsixconditionspass, but1603/four-neighbor fails at4.265625. **P2coarseseed-roleobserverPASS:** the fixed seeds lie on the visibleuppermark and left/rightlowerink under the one-view nonexpert assessment. Seedroleplausibility is not pigmenttruth.

| Annotation | Four-neighbor delta,graylevels | Eight-neighbor delta,graylevels |
|---|---:|---:|
| 1601 | 30.60546875 | 29.05859375 |
| 1602 | 40.26562500 | 40.21093750 |
| 1603 | 4.26562500 | 9.04687500 |

The lowercrossbar bottleneck itself is157.53515625/four and151.8203125/eight for1603, comparedwith143.7421875/both for1601 and127.359375/four,125.49609375/eight for1602. These are literalweightedgrayscalegraph costs, not scores on a standardizedpigmentcontrast scale. The faint1603lowerink observation is recorded afterview, not used to revise/exclude the failure. No seedmovement, tunedmargin, intensitynormalization or masking. Everypixelremains; allpaths/costs/seeds anduint16lumaplanes retained.

A minimumbottleneck route minimizes the brightestpixel required for a connection on the discretegrid. It is NOT a tracedpenstroke, shortestpath or proof of physicalink. Some upper-to-lower routes take largebackground-like detours; even a lowbarrier canreflect texture/staining. A highbarrier canreflect a faint/erasedconnector. Four/eightadjacency sensitivity is explicit; the eight-neighbor delta canincrease even thoughindividualbottlenecks neverincrease, because its two terms change differently.

Twelve fixtures and all21870cases(729ternary2x3planes×15distinctendpointpairs×2adjacencies) agree with a separatecomplete-simple-path oracle. The erased-versus-absentcounterexample has identicalobservedpixels andidenticalanswers; no method can recover physicaldifferences absent from the observation. Afterfrozenoutputs/onefixedroleview, independentthreshold-reachability auditing verifies all12nativepaths' minimalbottlenecks, scalarRGBcosts, seeds, adjacency and 271,626 source/rawdisplaypixels without productionDijkstra. SharedPillowPNGcodec disclosed. Overlayroutes are diagnosticderiveddrawing, not new analyticalinput or independentlyvalidated humanstrokeinterpretations.

This is reusedselectedTRAINf1rmaterial, aftercategoryunblinding, not fresh/blindconfirmation. Exactlyonefixedsheetview, no toolresizenotice; viewbudgetexhausted. Sourceimages andearlierE550apparentmarkgaps remainunchanged/uncertain. E548alignmentUNKNOWN/E549weakcontrast/E550clippedneighborcases preserved. No nativeword/sound/primitivecount, origin/script/cipher/languageproof, newsource/protectedtext, GPU/Azure or network. Allguards clean.

## Plain-language explanation

**Question.** Does the picture give a clear numerical separation between the small uppermark and the connected lowerstrokes?

**Approach.** We fixed three seedpoints per example and measured the brightnessbarrier along the easiestpixelroute, checking both edge-only and diagonal connections.

**Findings.** Twoexamples show a largebarrier difference. The thirdfails our fixedmargin under onegridrule, so the originalall-examplepredictionfails. Somecomputedroutes wander throughbackgroundtexture.

**Limitations.** Pixelconnections are not necessarily inkconnections. Fading, papertexture andfaintlowerstrokes canchange the result. This does not establish whether a mark is a separatecharacter or what it means.

**Next step.** Keep this failure and the unchangedmetric. Test its transfer on separatelyfixedadditionalTRAINoccurrences with verifiedsourceframes andseedroles; investigate photometricconfounding with independentcontrols rather than changing the margin to make thisexamplepass.
