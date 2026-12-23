from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E514_preregistration.json');f=load('data/metadata/E514_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E514/v1/summary.json');a=load('results/E514/v1/independent_coverage_projection_audit.json');assert a['status']=='pass';check_guard('E514_PROVIDER_PARSER_QUALIFICATION');check_guard('E514_SURFACE_COVERAGE_AUDIT');report='reports/E514_SURFACE_PARSER_QUALIFICATION_REPORT.md'
Path(report).write_text(f'''# E514 — Provider surface projection qualified on complete finite cases

Twenty-fivefixtures and242completegenerated cases pass. Everycontiguouspartition/token-spacingcombination upto5analysiswords tested, includingMWTcontainers/children and anemptyanalysisnode. Allliteralrawsource lines/Unicode/emptyotherfields roundtrip; everyexpectedouterFORMtoken anddefault-spacedstring exact. Independentinterval-membershipprojection checks all242cases/{a['surface_tokens_checked']}surfacetokens without importingproductionprojection logic. Fixture suite also replayed, still exercisesproduction; not independently reimplementednegativeparser. No naturalcorpusvalues parsed here.

Supportedstructural subset explicitlypreserves tenfields, positivecontiguousintegerIDs, validnonoverlappingMWTranges andpositive-baseemptynodes; refusesunsupported/malformedroles/spacing/ambiguouscomments. Sentence-initial0.1nodes andotherunsupportedformats retained asrefusals. Badblocksnevervanish, goodblocksnotstitchedthroughbadones. Metadata-onlytext NO_USABLE_TEXT. SourceLF/CRLFandliteralUnicodeLineSeparatorinsideFORM retained, no NFC orunderscorerewriting. This isprovider-compatible structural qualification, notuniversalUDvalidation orlinguistictruth. [Officialformat](https://universaldependencies.org/format.html).

OuterFORMsurface, integeranalysiswords, LEMMA/Unsandhied andcommenttext staydistinct. Coveredchildren/emptynodesarenotdouble-countedassurfacewords. ExactSpaceAfterNoappliesonlytoemittedtokens; defaultspacesarederived FORM_RECONSTRUCTED_DEFAULT_SPACING. Comments canmatch,differorbeabsent; notautocorrected. Evenagreementcannotcertifyoriginalorthography ortruewordboundaries. Headers/recordfieldsunchanged anduncertaintyvisible.

Sources/models/nativetext/keyinference/trainingprotectedvalues/cloudunchanged. Allstorageguardsclean; noGPU/Azure. Nextseparatelyregister applicationto the eightfrozenexternalTRAINchapterbodies, preserveempty85bytesource/refusedblocks andaudit allrawlines/acceptedprojectionsbeforeproposingaspecificcontextprior. E513originalreferenceTRAINscope/[missing?]markersandbothcorpusprotectedrolesremainexplicit.

## Plain-language explanation

**Question.** Can we read the new annotation format without counting a whole written string and its analyzed pieces twice?

**Approach.** We tested every small grouping and spacing combination, plus deliberately invalid examples, while preserving the source text.

**Findings.** The parser selects the expected whole strings, retains their analyzed pieces separately and keeps invalid cases visible. A separate projection method agrees.

**Limitations.** Correct parsing does not establish original spelling, grammar or meanings. Default spacing is an explicit reconstruction, and some valid formats are outside this parser's supported subset.

**Next step.** Apply the unchanged parser to the fixed training sample and audit the result before context scoring.
''',encoding='utf8')
dump(Path('results/E514/retention_validation.json'),dict(status='pass_finite_provider_surface_projection',finite_cases=242,fixtures=25,surface_tokens_checked=a['surface_tokens_checked'],not_original_orthography_or_universal_UD_certification=True,no_natural_corpus_values=True))
print(dict(sealed=seal('E514',report,'E514providerpreservingparser passes25fixtures/242completeprojections;independentintervalcoverage/rawsourceauditpass. Defaultspacing notoriginalorthography, no naturalcorpus.', ['src/corpus/conllu_surface_preserving.py','tests/test_conllu_surface_preserving.py'],'Finite mechanical source-preserving surface projection, not linguistic model',bindings)))
