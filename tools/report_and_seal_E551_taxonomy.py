from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E551_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E551_output_binding.json')['bindings']};verify_bindings(bindings);check_guard('E551_SELECTED_TRAIN_CATEGORY_LINEAGE');check_guard('E551_INDEPENDENT_SELECTED_CATEGORY_AUDIT');s=load('results/E551/v1/summary.json');a=load('results/E551/v1/independent_source_lineage_audit.json');assert s['status']=='COMPLETE_SELECTED_LINEAGE' and a['status']=='pass';rows=load('results/E551/v1/selected_category_lineage.json');groups={}
for r in rows:groups.setdefault(r['character_name'],[]).append(r['annotation_id'])
table='\n'.join('| '+json.dumps(name,ensure_ascii=False)+' | '+str(len(ids))+' | '+', '.join(ids)+' |' for name,ids in groups.items());report='reports/E551_SELECTED_CATEGORY_LINEAGE_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E551 — Selected TRAIN category metadata follows the frozen visual inventory

All15alreadyobserved image210 annotations have complete unique graph→idiograph→allograph→character metadata chains: **P1PASS**. The uppermarkrows1601–03share category IDs, the tallcrossbarrows1429/1431share different category IDs: **P2PASS**, a coarse source-taxonomy consistency check only. The metadata source names are:

| Source category string | Selected rows | Annotation IDs |
|---|---:|---|
{table}

Allograph and character names agree literally in this selected set. These arbitrary/transcription-style strings are preserved without normalization or phonetic interpretation. Stringlength is not a physicalglyphcount. The eightiin/twoin names do not retrospectively resolve faint or apparently missing physical strokes. For example, E550's prior description of1424as having two prominent low lobes is unchanged; prominent visible parts, source-label spelling and primitivecharacter count are different claims. No prior visualrecord or prediction was regraded after labels became available.

Twelve source-free fixtures passed before the new fields were read, including invalidUTF8poison behind excludedIDs/unrequestedcolumns, selectedpoison refusal, Unicodepreservation, duplicate/missing/null link refusal and the narrowquoteddefaultheader. The latter was known from E527and qualified as a separatetarget-header extension before thissourceapplication. Itsvalues remainunread; arbitraryquotedtargetnames and selectingdefault refuse. Oldreaders/earlierfailures unchanged.

Four bounded sequentialpasses over the unchanged smallprojectarchive decode only source IDs needed by the selected15TRAINlineages, plus explicit allograph/charactername fields. No image, graphdisplaylabel, hand/scribe, Unicodepoint, note, newnativeword, SQLexecution or newmanualview. Independentbyteframing/selector/foreignjoin audit replays {a['selected_source_fields_checked']}selectedsourcefields and all15chains, sharing only the qualified COPYunescape and tar/gzipprimitives; productionprojector/join notimported. Outputfreeze and a separatecategory-unblinding exposurelog precede audit. Guards clean; noGPU/Azure/network/otherprotectedvalues.

This is thirdpartyauthor metadata for preselectedshapes, not an independentpaleographicgoldstandard, writerreplication, unitizationproof or translation. E550's6core-edgecases/9readyrows and unknownattachments remain. E549'sweakaveragecontrastwin/failed8of15pairedprediction and E548'sUNKNOWNalignment remain. Sourcecategories may organize subsequentTRAINquestions, but must not silently define primitive units or be used to claim fresh/blind confirmation of alreadyseenexamples.

## Plain-language explanation

**Question.** What did the dataset's author call the15shapes we inspected before seeing their labels?

**Approach.** After freezing our observations, we followed only those shapes through the database's category links and checked the result independently.

**Findings.** The recurring shape families agree with the author's coarse categories. Some category names contain several transcription symbols, reinforcing that a database item called a character need not be one established physical writing unit.

**Limitations.** A category name does not reveal a sound or prove where one character ends. Faint marks and clipped neighbors remain real problems, and this source is a selected thirdparty annotation set.

**Next step.** Quantify specific physical connections and apparent gaps with known and adversarial controls, preserving uncertain pixels. Then test a frozen connection prediction on additional permittedtraining occurrences instead of treating these categorystrings as a decipherment key.
''',encoding='utf8')
dump(Path('results/E551/retention_validation.json'),dict(status='pass_selected_source_taxonomy_only',P1=s['P1'],P2=s['P2'],selected_annotations=15,character_label_counts=s['character_label_counts'],new_manual_views=0,prior_visual_observations_unchanged=True,primitive_units_sounds_or_language=False))
print(dict(sealed=seal('E551',report,'E551 selected15TRAINcategorylineages verified:iin8/in2/k2/sh3,P1/P2PASScoarsetaxonomyonly. Priorblindphysicalobservations unchanged; no primitiveunits/sounds/reading truth.', ['src/corpus/selected_taxonomy_projection.py','tests/test_selected_taxonomy_projection.py'],'Selected TRAIN source-category provenance and blinded-shape consistency, not character-unit or language validation',bindings)))
