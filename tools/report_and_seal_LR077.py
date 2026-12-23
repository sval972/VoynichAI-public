from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','directory_delivery_amendment','text_request_freeze','frame_method_freeze','frame_output_freeze']:b.update(load('data/metadata/LR077_'+n+'.json')['bindings'])
verify_bindings(b)
for tag in ['LR077_EXACT_DIRECTORY_DELIVERY','LR077_SELECTED_MEDICAL_TEXT_ACQUISITION','LR077_SOURCE_FRAME_INSPECTION','LR077_INDEPENDENT_FRAME_AUDIT']:check_guard(tag)
a=load('results/LR077/v1/independent_frame_audit.json');assert a['all_complete'];c=load('data/metadata/LR077_external_medical_candidate.json');frame=load('results/LR077/v1/source_frame.json')
directory=Path('literature/raw/LR077/directory_fetch/body.html').read_text(encoding='utf8');links=load('results/LR077_directory_links.json')['selected_links'];assert len(links)==2 and all(link in directory for link in links)
assert c['version_uri'] in links[0] and c['version_uri']+'.yml' in links[1] and not c['corpus_admission'] and not c['fitting_dictionaries_changed']
p=Path('reports/LR077_MEDICAL_SOURCE_ACQUISITION_REPORT.md');assert not p.exists()
p.write_text(f'''# LR077: one cataloged medical text preserved for source review

## Plain-language explanation

**Question.** Can we obtain an actual medical reference text, rather than just
a catalog entry? Our current comparison vocabularies come from biblical text,
which may omit many plant and medicine names.

**Approach.** Follow the first previously selected digital version, retain the
original download and check its file format without extracting a new dictionary.
Keep its modern publication metadata and unmeasured accuracy separate.

**Findings.** We acquired a 3,702,592-byte text of the cataloged Ibn Baytar work
Jamic Li Mufradat. Its OpenITI header and body boundary pass independent byte
checks and ten scientific fixtures. Page and continuation markers are present;
they will need explicit handling before any later word analysis.

**Significance.** We now have a concrete source for investigating a medical
comparison corpus. This addresses a coverage limitation in the research tools;
it gives no evidence that Voynich is Arabic or names the same plants.

**Limitations.** The source is a modern digital edition. No manuscript-image
accuracy check, botanical identity, item-level rights certification or measured
text accuracy is established. The catalog's other version is related material,
not a separate independent sample. The version YAML page returned a web-reader
cache miss and was not downloaded. We computed no word inventory or language
statistics and changed no active fitting vocabulary.

**Next step.** Review edition/provenance/markup and source quality, then register
an explicit work-aware exposure/split and parsing plan before comparator use.
Treat the already exposed opening excerpt and related versions honestly; no
external held-out-text claim is made here.

## Source route and exact preservation

Selected version: `0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1`,
the first named-work record in LR076, selected before this acquisition. The
initial directory URL is mechanically derived from its published local_path;
it was not already advertised by LR076. No alternative work/repository was
selected after results. The primary directory lists the exact extensionless
text and its YAML. The text page explicitly advertises Raw.
[Primary text page](https://github.com/OpenITI/RELEASE/blob/master/data/0646IbnBaytarAndalusi/0646IbnBaytarAndalusi.JamicLiMufradat/0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1).

The web reader's initial directory cache miss is preserved. A prospective
delivery amendment allows one ordinary GET of the identical directory; actual
HTTP200 delivers 318,208 bytes, without redirect/auth/retry/bypass. This is an
interface-delivery repair, not evidence that the source was initially absent.
Five substantive navigation opens (four web calls' open/click items plus one
ordinary directory request), zero web searches/finds; local literal link
selection uses the exact version and license patterns. One separate ordinary
text GET follows the advertised raw target, HTTP200, one hop, verified TLS.
No second version, YAML body, PDF or images downloaded.

Source text SHA256: `{c['source_sha256']}`.
Mutable master/refs/heads/master routes are bound to actual received bytes,
not called immutable commits. Cached web representations are retained separately
and are not asserted identical to the complete raw download.

Strict UTF-8, no BOM/NUL, one literal header-end marker. Header end at character
{frame['header_end_character_offset']}, body starts at byte
{frame['body_start_byte_offset']}; these differ because of multibyte characters.
Exact header, tabs, all line endings, continuation/page markers and missing final
newline are preserved. No silent spelling/Unicode/token normalization. A
separate byte-split audit shares no production frame parser. These are format
checks, not a guarantee that the text or edition is linguistically correct.

The first shell-based representation archive failed on quotation, followed by a
process creation access error. Both are logical/tool-delivery failures, not disk
events. The unchanged stored web results were archived as file data through the
patch tool, without shell evaluation. Error receipt remains. All four monitored
stages finish cleanly without physical storage errors.

Candidate role remains `CANDIDATE_NOT_FITTING`. Header and web opening excerpt
exposure are recorded; automated framing scans the complete body. No protected
native text, images or existing split is opened/changed. No GPU/Azure,
publication/contact or reset. Applicable general corpus cautions from LR075
remain; no new item-level license conclusion.

[Scope](../literature/notes/LR077_selected_medical_source_acquisition_scope.md),
[candidate registry](../data/metadata/LR077_external_medical_candidate.json),
[framing audit](../results/LR077/v1/independent_frame_audit.json).
''',encoding='utf8')
dump(Path('results/LR077/retention_validation.json'),dict(status='pass_candidate_acquisition_and_independent_frame',all_complete=True,bytes=c['bytes'],source_sha256=c['source_sha256'],fixtures=10,corpus_admission=False,fitting_dictionaries_changed=False))
paths=['src/corpus/openiti_source_frame.py','tests/test_openiti_source_frame.py']
for folder in ['literature/raw/LR077','data/raw/external_medical/LR077']:
    paths += [q.as_posix() for q in Path(folder).rglob('*') if q.is_file()]
paths += [q.as_posix() for q in Path('results').glob('LR077*.json')]+['literature/notes/LR077_selected_medical_source_acquisition_scope.md']
print(seal('LR077',p.as_posix(),'LR077 acquires3702592byte medical source;10fixtures/independent byte framing pass. Candidate only, no new vocabulary/native result; interface failures preserved.',paths,'Exact medical-text candidate acquisition and framing, no corpus/dictionary admission',b))
