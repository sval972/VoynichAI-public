from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','version_page_request_freeze','parent_environment_repair','raw_metadata_request_freeze','method_freeze','unpadded_key_amendment_v2','method_v2_freeze','output_v2_freeze']:b.update(load('data/metadata/LR078_'+n+'.json')['bindings'])
verify_bindings(b)
for tag in ['LR078_EXACT_VERSION_METADATA_PAGE_V2','LR078_EXACT_RAW_VERSION_METADATA','LR078_LITERAL_METADATA_REVIEW_V2','LR078_INDEPENDENT_METADATA_AUDIT_V2']:check_guard(tag)
a=load('results/LR078/v2/independent_metadata_audit.json');assert a['all_complete'] and a['records']==10 and a['bytes']==849
d=load('results/LR078/v2/literal_metadata_blocks.json');bykey={r['key_literal']:r['raw_text'] for r in d['records']};assert not d['duplicate_keys_preserved']
assert 'OpenITI Clean operation, 2023' in bykey['90#VERS#COMMENT##'] and 'pre-clean/data/' in bykey['90#VERS#COMMENT##'] and 'YYYY-MM-DD' in bykey['90#VERS#DATE#####']
p=Path('reports/LR078_MEDICAL_VERSION_QUALITY_REPORT.md');assert not p.exists()
p.write_text(f'''# LR078: medical source metadata documents cleaning, not measured accuracy

## Plain-language explanation

**Question.** What do the source's own notes tell us about the medical text we
downloaded, and what would we need before using it as a comparison corpus?

**Approach.** Obtain the exact version's metadata, preserve every line and inspect
its provenance and editing notes. Do not change the text or extract a dictionary.

**Findings.** The notes describe a 2023 cleaning operation that removed editorial
material and link to the earlier text. Several other fields still contain
template placeholders. The version identifier matches our selected source.

**Significance.** We can prepare a comparator of this particular digital text
with explicit limitations. We cannot treat its spelling, word boundaries or
catalog flags as certified medieval writing or a measured error-free transcript.

**Limitations.** No collation to page images, named annotator/date certification,
complete provenance trail or item-level rights conclusion is established here.
The earlier text is a related version, not an independent test source, and was
not fetched. No new word inventory, language score or native comparison.

**Next step.** Register a lossless text reader and assign the work an explicit
external DEVELOPMENT role before lexical inspection. Preserve markup and byte
offsets, document the proposed word boundary rules, and keep the existing fitting
dictionaries fixed. A later experiment must separately admit any new word list.

## Documentary observations and retained uncertainty

The 849-byte YAML contains ten literal field blocks. Its URI matches
`0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1`. Length fields reproduce
catalog values; they are not newly measured word/token counts. The source
notes identify cleaning and a pre-clean link. The annotator/date fields are
placeholders; based/collated/link fields contain template entries. Primary and
cleaned labels do not establish accuracy. These are documentary observations,
not an independent assessment of editorial success.
[Exact version metadata](https://github.com/OpenITI/RELEASE/blob/master/data/0646IbnBaytarAndalusi/0646IbnBaytarAndalusi.JamicLiMufradat/0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1.yml).

Inference: source-specific private comparator preparation can proceed under a
separate declared protocol that keeps these limitations. This phase makes no
corpus admission or licensing/legal recommendation. A specific digital
comparator is not evidence that Voynich is Arabic or names these medicines.

## Exact route, format correction and audit

One ordinary GET of the exact previously listed version page, followed by the
Raw link actually advertised there. One logical YAML fetch uses two standard
HTTPS hops,302 then200, verified TLS; no retry/auth/bypass. The missing local
parent initially halted the unchanged page worker before any request. A separate
environment receipt creates only that parent; original failed guard retained.

The first literal-block parser requires hash padding after a field name; the
actual ANNOTATOR key has none. Preserve its eight passing fixtures and real-file
refusal. A v2 derivative accepts padded and unpadded keys, adds a ninth fixture
and retains all source bytes. Its initial derivation also stops on a static
replacement-count assertion (expected four, actual three); the separate v2b
continuation preserves earlier derivatives and completes the correct auditor
before any v2 analysis. No source, field value, criterion or HTTP request changed.

All nine v2 fixtures and independent byte-span/receipt audit pass. Exact field
blocks include multiline continuations, URLs, whitespace, duplicate-key capacity
and original line endings. This is a limited flat OpenITI format inspector,
not a general YAML loader; no metadata object construction or source execution.
YAML SHA256: `{a['source_sha256']}`. Mutable route bound to actual bytes.

All successful guards terminate cleanly; original logical failures show no
physical disk event. Existing source body, dictionaries, splits, closed image
gates and E650 running controls remain unchanged. No GPU/Azure, contact,
publication or reset.

[Scope](../literature/notes/LR078_exact_version_metadata_quality_scope.md),
[literal blocks](../results/LR078/v2/literal_metadata_blocks.json),
[independent audit](../results/LR078/v2/independent_metadata_audit.json).
''',encoding='utf8')
dump(Path('results/LR078/retention_validation.json'),dict(status='pass_exact_version_metadata_review',all_complete=True,bytes=849,records=10,fixtures=9,corpus_admission=False,measured_accuracy='UNKNOWN',item_level_rights='UNKNOWN',preparation_can_proceed_under_separate_protocol=True))
paths=['src/corpus/openiti_version_metadata_blocks.py','src/corpus/openiti_version_metadata_blocks_v2.py','tests/test_openiti_version_metadata_blocks.py','tests/test_openiti_version_metadata_blocks_v2.py','literature/notes/LR078_exact_version_metadata_quality_scope.md']+[q.as_posix() for q in Path('literature/raw/LR078').rglob('*') if q.is_file()]+[q.as_posix() for q in Path('results').glob('LR078*.json')]
print(seal('LR078',p.as_posix(),'LR078 exact849byte version metadata documents cleaning and placeholders;9v2fixtures/independent byte audit pass. Source quality remains conditional, no corpus/dictionary admission.',paths,'Exact version metadata and quality scope, not linguistic or legal certification',b))
