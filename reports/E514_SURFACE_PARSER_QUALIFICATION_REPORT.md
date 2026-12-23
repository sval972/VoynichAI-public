# E514 — Provider surface projection qualified on complete finite cases

Twenty-fivefixtures and242completegenerated cases pass. Everycontiguouspartition/token-spacingcombination upto5analysiswords tested, includingMWTcontainers/children and anemptyanalysisnode. Allliteralrawsource lines/Unicode/emptyotherfields roundtrip; everyexpectedouterFORMtoken anddefault-spacedstring exact. Independentinterval-membershipprojection checks all242cases/810surfacetokens without importingproductionprojection logic. Fixture suite also replayed, still exercisesproduction; not independently reimplementednegativeparser. No naturalcorpusvalues parsed here.

Supportedstructural subset explicitlypreserves tenfields, positivecontiguousintegerIDs, validnonoverlappingMWTranges andpositive-baseemptynodes; refusesunsupported/malformedroles/spacing/ambiguouscomments. Sentence-initial0.1nodes andotherunsupportedformats retained asrefusals. Badblocksnevervanish, goodblocksnotstitchedthroughbadones. Metadata-onlytext NO_USABLE_TEXT. SourceLF/CRLFandliteralUnicodeLineSeparatorinsideFORM retained, no NFC orunderscorerewriting. This isprovider-compatible structural qualification, notuniversalUDvalidation orlinguistictruth. [Officialformat](https://universaldependencies.org/format.html).

OuterFORMsurface, integeranalysiswords, LEMMA/Unsandhied andcommenttext staydistinct. Coveredchildren/emptynodesarenotdouble-countedassurfacewords. ExactSpaceAfterNoappliesonlytoemittedtokens; defaultspacesarederived FORM_RECONSTRUCTED_DEFAULT_SPACING. Comments canmatch,differorbeabsent; notautocorrected. Evenagreementcannotcertifyoriginalorthography ortruewordboundaries. Headers/recordfieldsunchanged anduncertaintyvisible.

Sources/models/nativetext/keyinference/trainingprotectedvalues/cloudunchanged. Allstorageguardsclean; noGPU/Azure. Nextseparatelyregister applicationto the eightfrozenexternalTRAINchapterbodies, preserveempty85bytesource/refusedblocks andaudit allrawlines/acceptedprojectionsbeforeproposingaspecificcontextprior. E513originalreferenceTRAINscope/[missing?]markersandbothcorpusprotectedrolesremainexplicit.

## Plain-language explanation

**Question.** Can we read the new annotation format without counting a whole written string and its analyzed pieces twice?

**Approach.** We tested every small grouping and spacing combination, plus deliberately invalid examples, while preserving the source text.

**Findings.** The parser selects the expected whole strings, retains their analyzed pieces separately and keeps invalid cases visible. A separate projection method agrees.

**Limitations.** Correct parsing does not establish original spelling, grammar or meanings. Default spacing is an explicit reconstruction, and some valid formats are outside this parser's supported subset.

**Next step.** Apply the unchanged parser to the fixed training sample and audit the result before context scoring.
