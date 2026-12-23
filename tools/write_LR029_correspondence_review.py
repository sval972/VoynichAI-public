from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
R=Path('results/LR029');assert not (R/'review.json').exists();reg=load('data/metadata/LR029_scope_registration.json');assert sha(reg['scope'])==reg['scope_sha256']
summary='Yale’s catalogue transcribes Marci’s accompanying letter and retains a1666-or1665 date. Marci reports inheritance from an unnamed friend, earlier decipherment attempts, an account received from Raphael about Rudolf and Roger Bacon, and suspended judgment. The newer finding aid derives from the same catalogue description, not an independent witness. Zandbergen’s editorial overview describes Baresch’s medical interpretation as a guess from illustrations; the full original or translation was unavailable here. Its21April date differs from27April in an institutional search-index record. Original handwriting, the complete Baresch letter and the date conflict were not verified.'
assert len(summary.split())<=180
sources=[dict(id='Yale_catalogue',url='https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM',level='institutional catalogue transcription; original image not inspected',support='Marci Latin transcription and retained date alternatives',return_path='literature/raw/LR029_web_call3.json'),dict(id='Yale_finding_aid',url='https://ead-pdfs.library.yale.edu/13090.pdf',level='institutional finding aid derived from same catalogue description, not independent witness',path='literature/raw/LR029/Yale_MS408A_finding_aid.pdf',sha256=sha('literature/raw/LR029/Yale_MS408A_finding_aid.pdf'),support='catalogue identity and original-language transcription, text extraction only'),dict(id='Zandbergen_locator',url='https://www.voynich.nu/letters.html',level='authored editorial overview/locator; not original archival object',support='source links and clearly attributed partial letter/translation excerpt; no complete Baresch reading',return_path='literature/raw/LR029_web_call2.json'),dict(id='GATE_index_locator',url='https://gate.unigre.it/mediawiki/index.php/Athanasius_Kircher_Correspondence_metadata_%28EMLO%29/Light_view',level='institutional search excerpt only; page retrieval failed',support='date discrepancy locator, not verified original date',return_path='literature/raw/LR029_web_call4.json'),dict(id='EMLO_record',url='https://emlo.bodleian.ox.ac.uk/profile/work/5cd1b05b-b6c9-459f-9a74-91c92b3b993d',level='inaccessible archival-metadata route; no body read',support=None,return_path='literature/raw/LR029_web_call5.json')]
matrix=[dict(item='inheritance',evidence='catalogue-transcribed first-person report',allowed_constraint='historical possession claim, with unnamed predecessor',not_allowed='original composition date, language or authorship identity'),dict(item='Rudolf/RogerBacon',evidence='catalogue-transcribed reported account and attribution',allowed_constraint='account exists in surviving documentary tradition',not_allowed='hard author/plaintext-language prior; subject attribution unresolved here'),dict(item='medical subject',evidence='editorially supplied excerpt of Baresch interpretation',allowed_constraint='locator for contextual comparison, explicitly provisional',not_allowed='decoded genre or independently identified plant/word'),dict(item='absence of a surviving solution',evidence='no complete interpretation verified in this bounded review',allowed_constraint='none beyond scope/access status',not_allowed='proof of meaninglessness or universal unreadability'),dict(item='several modern hosts',evidence='derivative presentations of documents',allowed_constraint='provenance and editorial alternatives preserved',not_allowed='independent witness multiplication')]
dump(R/'review.json',dict(status='bounded_review_complete',source_summary=summary,source_summary_words=len(summary.split()),source_summary_budget=180,sources=sources,attribution_matrix=matrix,original_handwriting_not_inspected=True,full_Baresch_letter_not_read=True,date_conflicts_preserved=True,no_language_author_taxon_or_semantic_anchor_adopted=True,no_new_native_features_or_protected_text=True,incidental_catalogue_folio_ranges_documentary_only_not_target_analysis=True))
report='reports/LR029_PRIMARY_CORRESPONDENCE_CONSTRAINTS_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# LR029: historical correspondence and permissible reading constraints

Bounded review complete, with access limits. An institutional catalogue transcription of Marci’s letter is available; original handwriting and the full Baresch letter were not verified. No language, author, taxon, sound mapping or semantic anchor is adopted. [Scope](../literature/notes/LR029_primary_correspondence_scope.md); [source and attribution ledger](../results/LR029/review.json).

## Source-derived summary

{summary}

Sources: [Yale catalogue transcription](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM), [Yale finding aid](https://ead-pdfs.library.yale.edu/13090.pdf), [editorial locator](https://www.voynich.nu/letters.html), [institutional index locator](https://gate.unigre.it/mediawiki/index.php/Athanasius_Kircher_Correspondence_metadata_%28EMLO%29/Light_view). The last page could not be opened; only its retained search excerpt supports the discrepancy locator. No independent reading of its archival original follows.

## Our inferences: how this changes the research strategy

Historical ownership and a successful reading answer different questions. A later possessor’s suggestion cannot become a hard plaintext-language or author constraint. The surviving report is several steps removed from creation. An illustration-based subject guess can guide comparative-source discovery, but cannot supply a decoded word or botanical crib.

| Item | Evidence level | Permissible use | Inference to avoid |
|---|---|---|---|
| Inheritance | Catalogue-transcribed first-person report | Historical possession claim | Writing date or language identity |
| Rudolf/Roger Bacon | Reported account and attribution | Preserve a documentary claim | Treat an attribution as confirmed authorship |
| Medical subject | Editorial excerpt of an interpretation | Provisional comparison locator | Read a pictured label as an established plant name |
| No verified solution here | Bounded access/readiness result | Preserve an open question | Conclude there was no meaning or no possible reading |
| Multiple modern hosts | Derivative presentations | Preserve source/version differences | Count copies as independent witnesses |

The consequence is methodological: future proposed readings must earn constraints from independently supported physical correspondences, fixed encoding rules and period language resources. Our earlier source/key symmetry cannot be broken by repeatedly citing one historical attribution. E340’s negative fixed predictor remains negative; this review supplies no reason to choose a language model or change its parameters. A future conditional likelihood estimator would need separate qualification, rather than a historical guess as supervision.

## Access, versions and retention

Four queries, nine substantive opens/clicks and two finds close the bounded discovery stage. Two ordinary public download attempts yield one112,578-byte Yale finding aid with six extracted pages. [Original PDF](../literature/raw/LR029/Yale_MS408A_finding_aid.pdf), SHA256`0c8f7c333af1e88355b1ff73853f298b869be608f77e239cd8c02cf9975742ea`. Its compiled2023June/export2025December metadata are retained separately from the HTTP2026Last-Modified header; neither dates the original letter. Extraction preserves ligatures/private-use glyphs and is not original handwriting or visual layout verification.

The first local acquisition worker failed before making requests because an optional library was absent. The separately preserved standard-library fallback made the two scoped requests. The Baresch editorial route failed normal TLS certificate validation; verification remained enabled. Four editorial web body routes and institutional record routes also failed; no generic failure is converted into an invented HTTP status. All exact returned data and failed logs remain. No access bypass or further retries follow this scope.

Incidental native catalogue descriptions and search leads remain documentary material, not new character features, aggregate native measurements or fresh anchors. No manuscript image, native target text, protected validation/final, GPU, Azure, researcher contact, publication or reset is used. Retention/audit checks can verify bytes and explicit evidence levels, not certify historical judgments.

## Plain-language explanation

**Question.** Can the old letters tell us what the manuscript means or which language to decode?

**Approach.** Check the available archival records and separate direct reports from secondhand stories, visual guesses and modern copies.

**Findings.** The available letter transcription records an attribution rather than a verified reading. The medical suggestion is also a guess. Original-document access and some dates remain unresolved.

**Limitations.** We did not inspect the original handwriting or obtain the complete Baresch letter. Repeated versions of one account are not independent evidence.

**Next step.** Keep historical claims as qualified hypotheses. Investigate physical or contextual constraints that can be checked independently; any new estimator or semantic test needs its own protocol.
''',encoding='utf-8')
dump(R/'review_draft_receipt.json',dict(report=report,report_sha256=sha(report),source_summary_words=len(summary.split()),review_sha256=sha(R/'review.json'),pending_independent_retention=True));print(dict(status='reviewed',summary_words=len(summary.split())))
