from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E509_preregistration.json');f=load('data/metadata/E509_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E509/v1/summary.json');selection=load('results/E509/v1/selection.json');a=load('results/E509/v1/independent_metadata_audit.json');assert a['status']=='pass_metadata_preservation' and selection['status']=='PINNED_METADATA_READY';check_guard('E509_PINNED_DCS_METADATA');check_guard('E509_PINNED_METADATA_AUDIT');report='reports/E509_PINNED_DCS_METADATA_READINESS_REPORT.md'
Path(report).write_text(f'''# E509 — Original DCS metadata pinned; context representation still unqualified

Four fixed publicGETresponses available,297442bytes/no redirects. Exact originalcreator commit `{selection['commit']}` pinned from git-ref, with every later directory/documentation request using that SHA. All rawJSON/headers/checksums and decodedREADME/Gitblob hash preserved. Independent checks agree; source/storage guards clean. No CoNLLcorpusbody or modelweights downloaded, no native/protected values or feature extraction.

The files listing contains271directories, not271chapter files or independent writers. PinnedREADME says each text has a folder and each chapter its own file. Its surfaceFORM supports multiword-token annotation, LEMMA/Unsandhied and added punctuation have distinct roles; do not substitute them for original space-bounded strings. It describes ten entries but also contains a lemma-field11reference, a documentation inconsistency preserved for a later schema qualification. No script/transliteration, sentence rendering or round-trip correspondence to the frozen modernUDHRview has been checked. The README's advertised corpus totals are attributed documentation, not our measured statistics, and not reported as new data counts here.

Pinned child-directory terms explicitly CC BY4.0with Hellwig citation2010–2024. Earlier websiteCCBY3.0scope and source-term records remain distinct. This is source-term preservation, not a corpus redistribution or broad legal certification. [Pinned original documentation](https://github.com/OliverHellwig/sanskrit/blob/{selection['commit']}/dcs/data/conllu/readme.md).

Metadata completeness under the documented directory limit is checked; the underlying corpus/chapter manifest still uninspected. Word/writer/text-family independence, known-control overlap, dates/genres, segmentation and script remain unresolved. The corpus is not yet a scoring prior. Next allocate whole-text-folder TRAIN/VAL/FINAL roles, conservatively keep obvious title-prefix relationships in one role and preserve uncertainty about other relatives. Acquire only fixedTRAIN chapter/schema probes before selecting a qualified surface representation; retain raw versions and close protected values. No blanket normalization or frozenUDHRretokenization.

## Plain-language explanation

**Question.** Can we identify an exact source version before using new context data?

**Approach.** We fetched only the creator's version identifier, directory lists and documentation, then checked every saved response and its hashes.

**Findings.** We now have a pinned version and271text folders. The documentation explains several different text/word representations, which must stay separate.

**Limitations.** We have not downloaded the text, established its independence from the known control, or shown that it can score decoding candidates. One schema description is inconsistent.

**Next step.** Assign roles by complete text, inspect a fixed training sample and qualify the representation before fitting any context model. This is a known-language method test, not a Voynich-language claim.
''',encoding='utf8')
dump(Path('results/E509/retention_validation.json'),dict(status='pass_pinned_metadata_only',commit=selection['commit'],text_directory_entries=271,metadata_bytes=297442,corpus_body_reads=0,context_prior_not_qualified=True,documentation_column_inconsistency_preserved=True))
paths=[q.as_posix() for q in Path('data/raw/E509_DCS_metadata').rglob('*') if q.is_file()];print(dict(sealed=seal('E509',report,'E509 pinnedDCS metadata fourGET/297442bytes/271textfolders; raw+Gitblob auditpass,0corpusbodies. FORM/MWT/lemma and stalefield11ambiguity retained, priornotready.',paths,'Pinned original metadata/documentation readiness, not corpus extraction or context scoring',bindings)))
