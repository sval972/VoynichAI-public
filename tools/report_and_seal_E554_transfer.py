from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E554_preregistration.json');bindings=dict(p['bindings'])
for path in ['data/metadata/E554_code_stage_binding.json','data/metadata/E554_qualification_output_binding.json','data/metadata/E554_native_input_binding.json','data/metadata/E554_native_output_binding.json','data/metadata/E554_observation_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings)
for tag in ['E554_SOURCEFREE_WRAPPER_AND_OLD_CASE_PARITY','E554_UNCHANGED_ADDITIONAL_TRAIN_PIXEL_PATHS','E554_INDEPENDENT_TRANSFER_CROP_PATH_AUDIT']:check_guard(tag)
s=load('results/E554/v1/native_paths.json');g=load('results/E554/v1/prediction_grades.json');a=load('results/E554/v1/independent_crop_seed_path_audit.json');assert a['status']=='pass';assert g['P1'] is False and g['P2_coarse_seed_role_readiness'] is False and g['passed_numeric_conditions']==14 and g['total_numeric_conditions']==16 and g['uncertain_seed_triples']==['1607'];table='\n'.join('| '+r['page']+' | '+r['annotation_id']+' | '+format(r['deltas_gray']['4'],'.8f')+' | '+format(r['deltas_gray']['8'],'.8f')+' |' for r in s['rows']);report='reports/E554_UNCHANGED_CONNECTION_TRANSFER_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E554 — Unchanged connection metric transfers unevenly; seed ownership fails readiness

**P1all8targets/bothadjacency margins>8: FAIL.** Sevenexamplespassbothrules, but1607failsboth, so14of16numericconditionspass. **P2all8seedtriples ready: FAIL.** The1607rightseed'sownership by the intendedlowerbody versus clippedneighboringink isUNKNOWN in the fixedsingle-observerview. Noexamplewasdropped, seedmoved, marginchanged or source/framefit. OriginalE552all-examplefailure remainsfailed. Numericconditioncounts are not classifieraccuracy or physicalgaptruth.

| AdditionalTRAINpage | Annotation | Four-neighbor delta,gray | Eight-neighbor delta,gray |
|---|---|---:|---:|
{table}

F1v1605passes narrowly(9/8.48828125), retained withoutsafetyrounding. F2v1607's6.3203125/4.3984375failure cannotbe interpreted as evidence that itsphysicaluppermarktouches the intendedlowerbody: itsRseedmaybelongtoanotherfragment. Othercases haveplausibleseeds underoneprimednonexpertassessment, but texturedpaper/faintink/backgrounddetours remain. Pixelminimum-bottleneckpaths are computationalroutes, not tracedpenstrokes, penorder or proof of absent/connectedpigment. Four/eightadjacency are explicitdigitizationassumptions.

Selection/predictions were frozen before E553newframepixels: first3eligibleTRAINimages, first3sourcecategory42targetsperimage,8total. Allsourcebytes/baseframes andprimaryYalelimitedcorrespondences independentlypass. ExactE530continuous-to-containingboxes copied, no clipping/rescaling/refit. NootherTIFFframe/SubIFDpixels, wordtranscriptions, newcategorynames, writerlabels or protectedpageviews. All8cores/lumaplanes/paths/sourceSHA256s preserved.

Six source-freewrapperfixtures and exactparity with all3previouslyexposed E552cases demonstrate unchangedseeds, completepaths, costs, deltas andluma before newtargetpaths. Twofixedsheets/fourcases each viewedonceoriginaldetail, no toolresizenotices; viewbudget exhausted. Observations frozenbeforegrading. Independent audit checks {a['source_crop_luma_and_raw_display_pixels_checked']:,} source/crop/luma/rawdisplaypixels, rederivesall8boxes fromrawgeometry, replaysallseeds and32pathminima via thresholdreachability ratherthan productionDijkstra. SharedPillowcodec disclosed; humanrolejudgments andoverlaydrawing are not independentpaleographicvalidation. Allguards clean, CPUonly/noAzure/networkinE554.

The result rejects this literalautomaticseed/all-examplemargin protocol as a universallyreadyphysicalgapjudge on theseadditionalexamples. It doesnot refute H012composition, a script/languagefamily, or anytruephysicalconnector. Sourcecategorynames remainauthorlabels, not primitiveunitgold. A singlegraphicform cancontain disconnectedmarks or severalconnectedprojections; the observedpatterns do not supplysounds. Do not quietlytighten the rightseedrectangle, maskcoreedges or remove1607to improve thetest.

## Plain-language explanation

**Question.** Does the exactsameconnection test work on additionalpreselectedpages?

**Approach.** We froze8examples before openingtheirnewpixels, kept allsettingsunchanged, andchecked both numericalpaths and the positions oftheirautomaticseedpoints.

**Findings.** Sevenexamplesmeet the numericalmargin underbothrules. Onefailsboth, and itsrightseedmaybelongto neighboringink. Theall-exampleprediction andseed-readinesspredictionthereforefail.

**Limitations.** Passinganumberdoesnotprove a physicalgap. A seedon the wrongfragment canmake even a perfectlycalculatedpath irrelevant to the intendedshape. These areselectedTRAINexamples andoneobserver, not deciphermentaccuracy.

**Next step.** Check whether originalannotationpolygons provide finerboundaries thanourcontainingrectangles, or whether the uncertainseedis alreadyinsidetheoriginaldeclaredregion. Preserve thisfailure before proposinganynewneighbor-handlingrule; no seedmovementuntilseparatelyqualified.
''',encoding='utf8')
dump(Path('results/E554/retention_validation.json'),dict(status='pass_preserved_TRANSFER_failures_and_independent_audit',P1=False,P2=False,ready_seed_triples=7,uncertain_seed_triples=['1607'],numeric_conditions_passed=14,numeric_conditions_total=16,manual_views=2,no_reseeding_or_exclusion=True,no_physical_gap_or_primitive_units_or_language_truth=True))
print(dict(sealed=seal('E554',report,'E554 unchanged8TRAINconnectiontransfer:P1FAIL(14of16conditions,1607failsboth),P2FAIL(R1607neighborownershipUNKNOWN). Old3caseparity/32pathauditpass; no reseeding/exclusion or physicalgap/units inference.', ['src/imaging/fixed_mark_connection.py','tests/test_fixed_mark_connection.py'],'Fixed additional TRAIN pixel-graph transfer with failed universal margin and seed ownership, not physical gap or decipherment validation',bindings)))
