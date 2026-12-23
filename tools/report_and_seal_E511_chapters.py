from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E511_preregistration.json');f=load('data/metadata/E511_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E511/v1/summary.json');a=load('results/E511/v1/independent_selection_source_audit.json');assert a['status']=='pass';check_guard('E511_FIXED_TRAIN_CHAPTER_SOURCES');check_guard('E511_CHAPTER_SOURCE_AUDIT');report='reports/E511_FIXED_TRAIN_CHAPTER_SOURCE_REPORT.md'
Path(report).write_text('''# E511 — Eight fixed external TRAIN source probes available

Eight first-eligible `.conllu` chapters received at the pinned originalcreatorcommit,661511bodybytes. Sixteen requests/eight listings and eight rawfiles, allHTTP200/no redirects, no alternatefolder/chapter/extension or favorabletextselection. Every exactbody SHA256/Gitblob matches the frozen role/metadata path and size. Independent firsteligible-selection/receipt/hash audit agrees; source/storage guards clean. Originalbytes/version/checksums retained.

Selection is rawfilenamelexicographic order, not verified semanticchronology orrepresentativeness. Eightfolders areTRAIN, includingtitle-prefix-related root/commentary sources inonegroup, not eight independenttexts. No words/schema/characterstatistics or prior score inspected in this acquisition. RawTRAINbodyreceipt logged separately from featureextraction. One file is only85bytes; sourcevalidity does not guarantee it contains usable sentences, and no replacementselected. That question belongs to separately frozen parsing/qualification.

External35VAL/39FINALtextfolders remainunopened; global lookupfiles, native/protectedtext/images and modelweights notrequested. ExistingUDHRwordview/sourceversions/tokenization unchanged. No scriptconversion, contextpriortraining, scoring, languagehypothesis, GPU/Azure/contact/publication. Known-language methodcontrol only.

Next inspecttheseTRAINprobes under a recorded exploratoryschema exposure, then qualifystrictCoNLLUcolumn/ID/MWT/surface parsing with deliberatewrong/empty/overlap/missing-raw-text controls. PreserveFORM/LEMMA/Unsandhied/additionalpunctuation separately and do notclaim recoveredraworthography withoutsourceproof. The pinnedREADMEten-column/field11 inconsistencyremainsuntilchecked againstactualrecords. Parserfailure/emptychapter mustremainretained,not triggerbetterchapterselection.

## Plain-language explanation

**Question.** Can we obtain a small, fixed training sample without changing source versions or touching evaluation texts?

**Approach.** We downloaded the first eligible chapter from each of eight previously selected training folders and checked its exact file hashes.

**Findings.** All eight source files arrived intact. One is very small and may have no usable text; we have not parsed it yet.

**Limitations.** Intact files do not mean the word representation or context model is ready. The sources are not necessarily independent or representative.

**Next step.** Check and qualify the text parser, retaining empty or unusable examples instead of replacing them.
''',encoding='utf8')
dump(Path('results/E511/retention_validation.json'),dict(status='pass_fixed_TRAIN_source_acquisition',sources=8,body_bytes=661511,requests=16,protected_body_values=0,word_schema_or_prior_not_qualified=True))
paths=[q.as_posix() for q in Path('data/raw/E511_DCS_TRAIN_chapters').rglob('*') if q.is_file()];print(dict(sealed=seal('E511',report,'E511eightfixedTRAINchapters661511bodybytes/16requests intact,firsteligible/Gitblob/SHAauditpass;85bytesource retained withoutreplacement. No parser/prior/protectedbodyuse.',paths,'Fixed external TRAIN source acquisition, not representation or context-model qualification',bindings)))
