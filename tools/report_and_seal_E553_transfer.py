from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E553_preregistration.json');bindings=dict(p['bindings'])
for path in ['data/metadata/E553_metadata_output_binding.json','data/metadata/E553_asset_stage_binding.json','data/metadata/E553_asset_output_binding.json','data/metadata/E553_pair_stage_binding.json','data/metadata/E553_pair_output_binding.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings)
for tag in ['E553_FIXED_NEXT_THREE_TRAIN_METADATA','E553_INDEPENDENT_FIXED_METADATA_AUDIT','E553_EXACT_ADDITIONAL_TRAIN_ASSETS','E553_INDEPENDENT_ADDITIONAL_SOURCE_ASSET_AUDIT','E553_FIXED_ADDITIONAL_TRAIN_FRAME_PAIRS','E553_INDEPENDENT_ADDITIONAL_FRAME_PAIR_AUDIT']:check_guard(tag)
metadata=load('results/E553/metadata/summary.json');assets=load('results/E553/assets/summary.json');pairs=load('results/E553/pairs/summary.json');audit=load('results/E553/pairs/independent_pair_audit.json');assert metadata['P1'] is True and metadata['P2'] is True and assets['P3_all_requested_assets_ready'] is True and pairs['P4_all_requested_limited_photographic_matches'] is True and audit['status']=='pass';coverage=load('results/E553/metadata/fixed_target_coverage.json');table='\n'.join('| '+r['page']+' | '+r['image_id']+' | '+format(r['metrics']['rows'][0]['correlation'],'.8f')+' | '+format(r['metrics']['zero_margin'],'.8f')+' | '+', '.join(next(c['selected_target_annotation_ids'] for c in coverage if c['image_id']==r['image_id']))+' |' for r in pairs['cases']);report='reports/E553_NEXT_THREE_TRAIN_SOURCE_TRANSFER_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E553 — Three fixed additional TRAIN source frames qualify

Allfourregisteredreadinesspredictionspass: P1complete32selectedmetadatachains; P2atleast3matchingcategoryannotations(11found); P3all3requestedexactsource/primarymetadataassets; P4all3unchangedlimitedphotographiccomparisons. These are source/coveragegates, not characterpredictions or decipherment. Exactnativeversusprimarypixelidentity fails for eachcase and is preserved separately.

| FixedTRAINpage | ImageID | ZEROcorrelation | Margin over7fixedalternatives | FixedselectedtargetIDs |
|---|---|---:|---:|---|
{table}

The nextthreepages were chosen in numericfolio/side/imageorder before theircategorycoverage or newpixels: f1v,f2r,f2v, originalTRAINgroupsf1/f2. Metadatafinds2/6/3categoryID42examples respectively; the first3perimagecap fixes2/3/3=8targets, with the other3f2rIDs preserved asunviewedmetadata. No replacementpages or favorablevisualselection. Category42is only the thirdpartyuppermarksourcecategory knownfromE551, not a primitivecharacter/sound/translation.

Six newscoped-lineagefixtures plus the unchangedpreviouslyqualifiedselector-firstCOPYreader precede newselectedforeign-IDfields. Names/writerlabels/notes/wordsremainunread. Independentbyteframing/foreignjoinaudit confirms all32chains and the11/8coverage/selection. SourceTIFFs were copied onlyfromuniquefrozendeclaredpaths in the alreadyverifiedE532archive; primaryJPEGs come from exactpinnedYalemanifestURLs, oneGETeach with rawheaders/checksums. All3copiedTIFFbyte streams/rawclassicTIFFdimensions/orientation and primaryreceipts independentlyverified before nativepixeldecode. Newrawsources remainlocal/hashreferenced, not forcedintoGit.

E546unchangedqualifiedframe0only, noothermainIFD/SubIFDpixels. E547unchangedRGBcost/sampling/7alternatives/r>=.98/margin>=.02, no fit/resampling/normalization. Independent scalar audit replays {audit['fixed_grid_candidate_points_checked']:,} candidate-gridpointcomparisons and sourcepixelhashes. It reuses the exacttrustedE547auditfunction via source-segmenttransfer, preserving origin/hash; sourceE547top-levelcode notexecuted. ProductionNumPycomparison remains separate; sharedimagecodecs/disclosedqualifiedauditorreuse are not an independentphotographicregistration guarantee.

Eachlaterstage'scode/inputs werefrozenbeforeitsoutputs/nativepixels, allproduceroutputs beforeaudit; initialselection/predictions unchanged. Allguards clean. Acquisition/metadata/bodyaudit stages finish in underaminuteeach; no hour-boundjob/GPU/Azure. No manualwholepage/cropviews, OCR/nativewordreadings, protectedpages or othercorpusrolechanges. These are additional already-designatedTRAIN/discoveryframes, not unusedheldoutconfirmation. EarlierE548uncertainty/E549pairedfailure/E550readinessfailure/E552all-examplefailure remainunchanged.

## Plain-language explanation

**Question.** Can we move the unchanged connection test to additional permittedpages using verifiedimages?

**Approach.** We fixed the nextthree trainingpages first, found their relevantannotationcategories, checked the exactfiles, and compared eachfull-sizeframe with its primaryYalescan.

**Findings.** Allthreeframes meet the frozenreadinesschecks. Eightadditionalexamples are nowselected before inspecting their shapes or connectionresults.

**Limitations.** Matching images and categorylinks does not prove what a character is. These remain selectedtrainingexamples; none is a translation or freshheldoutvalidation.

**Next step.** Run E554's alreadyregistered unchangedseeds, twoadjacencies andbrightnessmargin on all8fixedexamples, preserving missing/ambiguousseedroles and failures ratherthan adjustingthem.
''',encoding='utf8')
dump(Path('results/E553/retention_validation.json'),dict(status='pass_fixed_additional_TRAIN_source_readiness',P1=metadata['P1'],P2=metadata['P2'],P3=assets['P3_all_requested_assets_ready'],P4=pairs['P4_all_requested_limited_photographic_matches'],metadata_annotations=32,category_matches=11,selected_targets=8,source_images=3,manual_views=0,no_primitive_units_or_language_truth=True))
print(dict(sealed=seal('E553',report,'E553 fixednext3TRAINframes/32metadatachains passsourcegates;11categorymatches/8fixedtargets, all3limitedYalephotographicmatches, exactpixelsdiffer. No manualviews/units/reading; E554unchangedtransfer preregistered.', ['src/corpus/selected_lineage_scope.py','tests/test_selected_lineage_scope.py'],'Fixed additional TRAIN metadata/source/frame readiness, no connection/character/semantic validation',bindings)))
