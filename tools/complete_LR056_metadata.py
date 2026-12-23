from pathlib import Path
from datetime import datetime,timezone
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR056_preregistration.json');verify_bindings(p['bindings'])
source='literature/raw/LR056_settled_dom_source.json';r=load(source)
def fingerprint(text):
    b=text.encode('utf-16-le');h=2166136261
    for i in range(0,len(b),2):h=((h^int.from_bytes(b[i:i+2],'little'))*16777619)&0xffffffff
    return dict(utf16Units=len(b)//2,fnv1a32=format(h,'08x'))
assert fingerprint(r['firstDom'])==r['firstFingerprint']
second=r['firstDom'].replace('Jyotiratnamala','Jyotiṣaratnamālā')
assert r['secondEqualsFirstWithTitleReplacement'] and fingerprint(second)==r['secondFingerprint']
assert '- paragraph: No items found' in r['firstDom'] and '- paragraph: No items found' in second
assert r['searchSubmissions']<=2 and r['textStateReads']<=12 and r['screenshots']==0
out=Path('results/LR056');out.mkdir(parents=True,exist_ok=False)
for ordinal,body in enumerate([r['firstDom'],second],1):
    (out/('settled_search_'+str(ordinal)+'.txt')).write_text(body,encoding='utf8')
dump(out/'action_receipts.json',dict(recorded_utc=datetime.now(timezone.utc).isoformat(),
 initial_call='await cua.createBrowserTab("iab", "https://digital.bodleian.ox.ac.uk/search/", { visible: false });',
 metadata_only='await oxfordTab.click(25); await oxfordTab.getAXState({emit:false});',
 first_submit='await oxfordTab.setValue(17,"Jyotiratnamala"); await oxfordTab.click(22);',
 second_submit='await oxfordTab.playwright.getByRole("textbox",{name:"Search",exact:true}).fill("Jyotiṣaratnamālā"); await oxfordTab.playwright.getByRole("button",{name:"Search",exact:true}).click();',
 source_receipts=source,queries=2,navigations_including_search_routes=3,text_states=7,
 screenshots=0,source_pixel_views=0,temporary_tab_closed=True,no_auth_contact_or_download=True,
 receipt_is_observer_record_not_raw_MCP_envelope=True))
dump(out/'retention_validation.json',dict(status='NOT_READY',search_submissions=2,
 settled_no_item_results=2,individual_record_resolved=False,source_images=0,
 technical_issue_banner_present=True,script_and_period_criteria_unchanged=True,
 exact_settled_DOM_transfer_fingerprints_pass=True,not_original_HTTP_or_image_bytes=True,
 H012_refuted=False))
report='reports/LR056_INTERACTIVE_ASTROLOGY_METADATA_REPORT.md'
Path(report).write_text('''# LR056 — Interactive metadata search also leaves the astrology lead unresolved

The institution's actual search interface was usable. Both fixed title spellings returned a settled “No items found” result with manuscript-text search disabled and metadata search enabled. The site also displayed a technical-issues notice. This describes the two query results, not the absence of the work from the library, all catalogs or all digitization projects. [Institutional metadata search](https://digital.bodleian.ox.ac.uk/search/?q=Jyotiratnamala&exclude-text=true).

The exact individual script, shelfmark and image route remain unresolved. No comparator is admitted and the1250–1650window is unchanged. The copied1644narrative lead is not replaced with a guessed item or visually attractive source. H012remains untested.

Two search submissions, three navigations including result routes and seven text-state reads. No screenshots, source-pixel views, source downloads, transcription extraction, authentication or external messages occurred. The temporary background tab was closed.

The two complete settled DOM text states are preserved, with the second exactly reconstructible by replacing the title in the first. In-session equality and independent UTF16/FNV transfer checks pass; artifact SHA256checksums protect the saved bytes. These are interface-text representations, not originalHTTP/image bytes or cryptographic server-authenticity proof. Initial/transient accessibility frames remain in the tool/chat log and are not mislabelled as complete on-disk snapshots.

Next defer this named-item route and use a separately declared collection-level metadata selection or a different interpretation experiment. Do not extend the query grid to obtain a favorable handwriting comparison. No Indic language, historical origin or script resemblance is established.

## Plain-language explanation

**Question.** Was the exact manuscript record hidden by the static search page?

**Approach.** We used the live catalog interface and both documented title spellings, searching metadata only.

**Findings.** Both searches showed no matching item. The exact historical sample is still not ready for comparison.

**Limitations.** The site reports technical issues, and an empty search does not prove the library lacks the manuscript or suitable Indian handwriting.

**Next step.** Keep the clue open while returning to a separately planned source or decoding-method question.
''',encoding='utf8')
print(dict(sealed=seal('LR056',report,
 'LR056 two live metadata title searches show no items;exactsettledDOMtransferchecks pass,technicalissues retained. No images,script/record unresolved,H012untested;temporarytabclosed.',
 [source,'tools/complete_LR056_metadata.py'],
 'Bounded text-only institutional UI metadata, no source pixels or script-family inference',
 {**p['bindings'],source:sha(source)})))
