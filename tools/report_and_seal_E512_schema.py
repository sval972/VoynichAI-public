from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E512_preregistration.json');f=load('data/metadata/E512_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E512/v1/summary.json');a=load('results/E512/v1/independent_head_schema_audit.json');assert a['status']=='pass';check_guard('E512_FIXED_TRAIN_SCHEMA_PROBES');check_guard('E512_HEADER_SCHEMA_AUDIT');report='reports/E512_FIXED_TRAIN_SCHEMA_OBSERVATIONS_REPORT.md'
Path(report).write_text('''# E512 — TRAIN probes have ten-column records, multiword tokens and one header-only source

All eight fixed source heads read under the registered24line/16KBbudgets:12097bytes/172physical lines,80record rows, alltenfields. Tenfixtures and independentbyteprefix/lineclassification/count checks pass. Seven heads have records, one85byteArthaśāstrachapter isheaderonly; no replacementchosen. No whole-corpusformat claim from these prefixes. Externalprotected/global-lookup/nativevalues remainclosed; fullfilesnottextmaterialized inthisprobe.

Observed IDs include integerwordrows and multiwordranges. Source comments contain displayed text, while rangeFORM canjoin several analyzed componentrows; summing allrows would double-count the surface. LEMMA and Unsandhied/UnsandhiedReconstructed fields differ from FORM, and some non-FORMfields are literallyempty. Preserve them rather than silentlyrewrite underscore ornormalizeUnicode. The READMEfield11statement does not match these observedten-columnrecords; sampled LemmaId lives in MISC. This supports a scoped stale-documentation observation, not a claim everysourcefilehasbeen checked orrepaired.

Source#text comments and reconstructed surfaceFORM remainproviderrepresentations, notcertified originalspace/compoundorthography. In these TRAINexamples some compounds appearjoined viaMWT whileothercomponentsarespaced; a contextprior mustdeclarewhich layerituses. No wordfrequency/script-ranking/transliteration/prior model adopted. ExistingUDHRwordviews/encodedkeys/tokenization unchanged. Source/dataSHAandallliteralheadbytes retained. Physicalstorage guardsclean.

Nextqualify anexplicitprovider-compatible ten-field parser: preserveallrows/metadata; validateintegerorder/MWTcoverage/empty-node roles; distinguishsurfaceFORMtokens, commenttext andlemma/unsandhiedanalysis. Defaultspacing/reconstructed text mustnot masqueradeasoriginalwordtruth. Header-only/no-record inputs retained asunusabletext, notlookupfailures. Known-controlsource gaps andsplit/exposure scope alsoneedchecking beforeindependentcontextscores.

## Plain-language explanation

**Question.** Do the new files contain the kind of text structure we expected?

**Approach.** We inspected only fixed training prefixes and checked their bytes, columns and record types independently.

**Findings.** The observed records have ten columns. Some rows describe whole written strings while others describe their analyzed pieces, so they must not all be counted as separate words. One source has only a header.

**Limitations.** This is not a full parser, a corpus-wide validation or a context model. The displayed text and word analysis are not necessarily original orthography.

**Next step.** Qualify a parser that preserves the different layers and refuses ambiguous or empty cases, then test a clearly defined context representation.
''',encoding='utf8')
dump(Path('results/E512/retention_validation.json'),dict(status='pass_fixed_TRAIN_schema_observations',heads=8,head_bytes=12097,head_lines=172,record_rows=80,all_observed_ten_fields=True,header_only_sources=1,context_representation_not_adopted=True))
print(dict(sealed=seal('E512',report,'E512eightTRAINheads12097bytes/172lines/80tenfieldrecords,oneheader-onlysource;MWT/FORM/lemma distinctions and emptyfields retained. Independentprefix/schemaauditpass, priornotready.', ['src/corpus/conllu_schema_probe.py','tests/test_conllu_schema_probe.py'],'Bounded TRAIN header/schema exploration, not full parser or context prior',bindings)))
