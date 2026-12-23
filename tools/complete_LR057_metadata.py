from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR057_preregistration.json')
v=load('data/metadata/LR057_date_screen_clarification_v2.json')
verify_bindings(p['bindings']);verify_bindings(v['bindings'])
def fingerprint(t):
    b=t.encode('utf-16-le');h=2166136261
    for i in range(0,len(b),2):h=((h^int.from_bytes(b[i:i+2],'little'))*16777619)&0xffffffff
    return dict(utf16Units=len(b)//2,fnv1a32=format(h,'08x'))
names=['selection_excerpt','yasna_panel','hitop_panel','jambu_panel']
expected=[(2451,'38d42acd'),(2615,'21cbd6be'),(3400,'b0b73f35'),(2459,'95165f22')]
rawpaths=['literature/raw/LR057_'+n+'.txt' for n in names]
checks={}
for path,(length,fnv) in zip(rawpaths,expected):
    t=Path(path).read_text(encoding='utf8')
    assert fingerprint(t)==dict(utf16Units=length,fnv1a32=fnv),(path,fingerprint(t))
    checks[path]=dict(sha256=sha(path),fingerprint=fingerprint(t))
selection=Path(rawpaths[0]).read_text(encoding='utf8').splitlines()
rows=[]
for i in range(0,len(selection),3):
    rows.append(dict(rank=i//3+1,shelfmark=selection[i].split('"')[1],date=selection[i+2].split(': ',1)[1]))
assert len(rows)==19
qualified=[2,3,11,15]
for r in rows:
    r['date_lead']=r['rank'] in qualified
    r['opened']=r['rank'] in [2,3,11]
    r['decision']=('SCRIPT_NOT_INDIC' if r['rank']==2 else 'ADMITTED_DATE_ESTIMATE' if r['rank']==3 else 'ADMITTED_CATALOG_DATE' if r['rank']==11 else 'NOT_OPENED_TWO_ADMITTED_STOP' if r['rank']==15 else 'DATE_INTERVAL_NOT_WHOLLY_IN_WINDOW')
out=Path('results/LR057');out.mkdir(parents=True,exist_ok=False)
dump(out/'selection_ledger.json',rows)
records=[dict(rank=3,shelfmark=rows[2]['shelfmark'],script='Śāradā',language='Sanskrit; modern catalog card German with Sanskrit',date_statement=rows[2]['date'],date_interval_estimate=[1600,1650],date_uncertainty='Probably first half; century uncertain; not a securely bounded date',object_url='https://digital.bodleian.ox.ac.uk/objects/2b276db3-7815-4ec3-b3a4-e3cdf7058621/',catalog_url='https://south-asian.bodleian.ox.ac.uk/catalog/manuscript_03257',first_primary_text_label='fol. 2r',first_primary_text_damaged=True,rights='Photo © Bodleian Libraries, University of Oxford; CC BY-NC 4.0',image_route='individual digital viewer; exact raw image and manifest unresolved'),
dict(rank=11,shelfmark=rows[10]['shelfmark'],script='Jainanāgarī',language='Ardhamāgadhī Prākrit',date_statement=rows[10]['date'],catalog_ce_date=1596,date_uncertainty='Institutional conversion retained; not independently dated',object_url='https://digital.bodleian.ox.ac.uk/objects/f6e2a7fa-dba5-44fc-accb-3d376ea29106/',catalog_url='https://south-asian.bodleian.ox.ac.uk/catalog/manuscript_00162',first_primary_text_label=None,rights='Photo © Bodleian Libraries, University of Oxford; CC BY-NC 4.0',image_route='individual digital viewer; exact raw image and manifest unresolved')]
dump(out/'admitted_metadata_records.json',records)
dump(out/'retention_validation.json',dict(status='METADATA_COMPARATORS_READY_RAW_IMAGES_PENDING',transfer_checks=checks,filtered_full_dom_fingerprint=dict(utf16Units=25553,fnv1a32='f91f4466'),full_dom_preserved_in_tool_log_not_on_disk=True,raw_files_are_exact_partial_DOM_excerpts=True,selection_rows=19,individual_records=3,admitted=2,date_rule_v2_outcome_informed_before_details=True,query_submissions=1,navigations=6,text_states=12,result_pages=1,screenshots=0,source_pixel_views=0,source_image_downloads=0,automatic_thumbnail_loading_unmeasured=True,all_four_agent_tabs_closed=True,H012_tested=False))
report='reports/LR057_HISTORICAL_INDIC_METADATA_COMPARATORS_REPORT.md'
Path(report).write_text('''# LR057 — Two documented historical Indic comparators are ready at the metadata level

The institution's metadata search returned19records under the1250–1650overlap filter. Its date filter is not a guarantee that an item's entire dating interval lies within the window. A separately frozen, outcome-informed clarification applied the original wholly-contained rule to list dates before opening individual details. Four list entries were leads; three were opened in original relevance order. We stopped after two admissions, without opening the remaining1457lead. No handwriting pixels influenced selection.

[Hitopadeśa, MS. Sansk. e.56](https://digital.bodleian.ox.ac.uk/objects/2b276db3-7815-4ec3-b3a4-e3cdf7058621/) is explicitly described as Śāradā on birch bark, probably from the first half of the1600s. That estimated dating qualifies provisionally, not as secure chronological proof. The contents distinguish modern catalog cards from primary text; the first primary leaf is damaged.

[Jambūdvīpaprajñaptisūtra, MS. Ind. Inst. Sansk.109(R)](https://digital.bodleian.ox.ac.uk/objects/f6e2a7fa-dba5-44fc-accb-3d376ea29106/) is explicitly Jainanāgarī on paper, with Ardhamāgadhī Prākrit text. The catalog supplies1652Vikrama/1596CE; we retain its conversion rather than independently redating it. Both records provide an individual viewer and CC BY-NC4.0photo rights. Exact manifest and raw leaf image routes remain pending.

[Yasna, MS. Zend. e.1](https://digital.bodleian.ox.ac.uk/objects/b12e6529-d1d4-4a44-9122-6a7e5faf0815/) was excluded: Sanskrit is listed as a language but its hand is Avestan. This shows why language keywords must not substitute for script identification.

The three complete metadata-panel excerpts and nineteen shelfmark/date lines are saved with independently checked UTF16/FNV transfer fingerprints and SHA256artifact hashes. These are partial DOM text representations, not rawHTTP or full on-disk browser snapshots. The complete filtered DOM fingerprint and its tool-log retention are explicitly distinguished. There were six navigations, twelve text states, one result page and three individual records. No screenshots, research image downloads, source-pixel views, login or contact. Automatic thumbnail loading is unmeasured. Four agent-created tabs were closed.

H012remains untested: source readiness does not establish resemblance, ancestry or an Indian language. The next separately registered step is to resolve each manifest and select its first primary text leaf by contents, including damaged leaves rather than seeking an attractive match. These two late comparators cannot represent the full diversity or exact era of Voynich. No native protected text is exposed.

## Plain-language explanation

**Question.** Can we obtain real historical Indian handwriting to investigate your visual clue?

**Approach.** We selected catalog entries using their dates and explicitly named writing systems before looking at handwriting.

**Findings.** Two suitable records are identified: one Śāradā sample and one Jainanāgarī sample. A Sanskrit-related record in Avestan writing was rejected.

**Limitations.** One date is tentative, both examples are later than Voynich's usual dating, and no visual comparison has happened. A similar-looking stroke would not identify a language.

**Next step.** Obtain fixed, documented text leaves and assess specific structural features, while keeping the clue open.
''',encoding='utf8')
print(dict(sealed=seal('LR057',report,'LR057 selects two explicit Indic metadata comparators in source order; one tentative date retained, Avestan lead excluded. Exact excerpt transfer checks pass; zero source views, H012untested. Raw image routes pending.',rawpaths+['tools/complete_LR057_metadata.py'],'Metadata-only historical source selection with outcome-informed date-screen clarification, no paleographic inference',{**p['bindings'],**v['bindings'],**{s:sha(s) for s in rawpaths}})))
