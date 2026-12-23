from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
stage=sys.argv[1];p=load('data/metadata/LR075_preregistration.json');verify_bindings(p['bindings']);out=Path('results/LR075/v1');report=Path('reports/LR075_MEDICAL_COMPARATOR_METADATA_REPORT.md')
if stage=='prepare':
    out.mkdir(parents=True,exist_ok=False);assert not report.exists()
    ledger=dict(queries=2,substantive_opens=6,finds=2,web_tool_calls=5,ordinary_downloads=0,images=0,corpus_admissions=0,operation_sequence=['two fixed searches','open primary OpenITI documentation and Perseus Latin repository','follow documented metadata app and Scaife links','follow release repository and tracking metadata links','two final literal finds'],provenance='Retrospective operation ledger from retained tool outputs; queries and limits preregistered',arabic_named_medical_work='NOT_READY',latin_named_medical_work='NOT_READY',source_editions_or_text_versions_admitted=[],web_representations_not_raw_HTTP_bytes=True)
    dump(out/'operation_ledger.json',ledger)
    report.write_text('''# LR075: medical comparator editions remain unadmitted

## Plain-language explanation

**Question.** Could independently sourced medical texts improve the genre
coverage of future comparisons, given our current Bible-derived vocabularies?

**Approach.** Make two fixed searches and follow a small number of primary
project links. Check documentation and edition metadata before acquiring text.
Keep the running decoding experiment and its dictionaries unchanged.

**Findings.** Two scholarly corpus projects provide useful documentary routes,
but this bounded check does not identify and admit either requested medical
edition. The OpenITI metadata endpoint says it moved; the Scaife reader returns
an access refusal. The search/metadata finds do not locate the named books.

**Limitations.** This does not show that either book is absent or unavailable
elsewhere. No medical text, vocabulary, manuscript language or botanical name is
established. General corpus documentation cannot certify a particular edition.

**Next step.** A future registered metadata-only check could follow OpenITI's
explicit release metadata folder or a documented Perseus catalog route. Acquire
and split any actual text only after source/version/quality checks. No automatic
dictionary enlargement or native fit selection follows from this review.

## Source-specific observations

OpenITI documents minimally marked text with YAML provenance, changing GitHub
versions and fixed releases. It warns that digitization quality varies and
describes a noncommercial share-alike license. These are project statements,
not our certification of Ibn Baytar's title, edition or historical spelling.
[Primary documentation](https://github.com/OpenITI/documentation/blob/master/index.md),
[release repository](https://github.com/OpenITI/RELEASE).

Perseus describes Latin XML resources, cautions that headers are still being
checked, and states a general share-alike license with item-specific exceptions.
The observed tracking representation and failed reader route do not establish
a Celsus edition or its spelling, completeness or reuse status.
[Primary repository](https://github.com/PerseusDL/canonical-latinLit).

The Latin medical title occurs in a third-party discovery hit, retained only as
search-return data; it is not primary edition evidence. A name not found by the
two final literal searches does not prove the associated corpus lacks that work.
No antiquity/medieval date, botanical taxonomy or source-word mapping is inferred.

## Bounds and preservation

Exactly two queries, six substantive opens/clicks and two finds in five web-tool
calls. No ordinary downloads, images, source-text extraction, corpus admission,
protected/native exposure or source replacement. Complete RETURNED web
representations are preserved and hashed; they contain selected lines/search
extracts and are not original HTTP bodies or complete source-file copies.
The moved-page and Anubis refusal are access outcomes, not disk errors. No
bypass, researcher contact, publication, GPU or Azure resource provisioning.
Reading a public hosted metadata endpoint creates no user cloud resource.

The E377 omission controls remain relevant: missing words can yield a unique
wrong mapping. Better genre coverage is therefore a future design requirement,
not a reason to select a more flattering current dictionary result.

[Registered scope](../literature/notes/LR075_medical_comparator_metadata_scope.md),
[operation ledger](../results/LR075/v1/operation_ledger.json).
''',encoding='utf8')
    paths=[q.as_posix() for q in Path('literature/raw/LR075').glob('*.json')]+[report.as_posix(),(out/'operation_ledger.json').as_posix(),'tools/LR075_metadata_checkpoint.py'];dump(Path('data/metadata/LR075_output_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_artifact_audit=True,bindings={x:sha(x) for x in paths}))
elif stage=='audit':
    verify_bindings(load('data/metadata/LR075_output_freeze.json')['bindings']);d=load(out/'operation_ledger.json');assert d['queries']==2 and d['substantive_opens']==6 and d['finds']==2 and d['web_tool_calls']==5 and not d['source_editions_or_text_versions_admitted'] and d['ordinary_downloads']==d['images']==d['corpus_admissions']==0
    files=sorted(Path('literature/raw/LR075').glob('*.json'));assert len(files)==5;strings={q.name:load(q) for q in files};assert all(isinstance(t,str) and t for t in strings.values());joined='\n'.join(strings.values())
    for phrase in ['OpenITI','canonical-latinLit','This page has been moved','Access Denied','No matching text found']:assert phrase in joined,phrase
    for phrase in ['Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']:assert phrase in report.read_text(encoding='utf8')
    dump(out/'independent_artifact_audit.json',dict(status='pass_bounds_representations_and_nonadmission_scope',all_complete=True,files=5,queries=2,opens=6,finds=2,admitted_texts=0,independence='Fresh artifact/operation checks; not independent scholarship or complete HTTP/source verification'))
elif stage=='seal':
    b=dict(p['bindings']);b.update(load('data/metadata/LR075_output_freeze.json')['bindings']);verify_bindings(b);assert load(out/'independent_artifact_audit.json')['all_complete'];dump(Path('results/LR075/retention_validation.json'),dict(status='pass_bounded_metadata_review_no_medical_text_admission',all_complete=True,queries=2,opens=6,finds=2,texts_admitted=0,new_native_or_source_views=0));print(seal('LR075',report.as_posix(),'LR075primary corpus documentation retained;named medical editions not admitted. Twoqueries/sixopens/twofinds, moved metadata endpoint and reader refusal preserved. Current dictionaries unchanged.',['literature/notes/LR075_medical_comparator_metadata_scope.md']+[q.as_posix() for q in Path('literature/raw/LR075').glob('*.json')],'Medical comparator metadata readiness only; no text acquisition or language evidence',b))
else:raise ValueError(stage)
