from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR058_preregistration.json');verify_bindings(p['bindings'])
def fp(t):
    b=t.encode('utf-16-le');h=2166136261
    for i in range(0,len(b),2):h=((h^int.from_bytes(b[i:i+2],'little'))*16777619)&0xffffffff
    return len(b)//2,format(h,'08x')
src='literature/raw/LR058_hitop_menu_excerpt.txt';first=Path(src).read_text(encoding='utf8');assert fp(first)==(906,'caf772db')
second=first.replace('2b276db3-7815-4ec3-b3a4-e3cdf7058621','f6e2a7fa-dba5-44fc-accb-3d376ea29106');assert fp(second)==(906,'cdcb38a0')
out=Path('results/LR058');out.mkdir(parents=True,exist_ok=False)
(out/'jambu_menu_excerpt.txt').write_text(second,encoding='utf8')
records=load('results/LR057/admitted_metadata_records.json')
for r,label in zip(records,['fol. 2r','1r']):
    r['manifest_url']='https://iiif.bodleian.ox.ac.uk/iiif/manifest/'+r['object_url'].rstrip('/').rsplit('/',1)[1]+'.json'
    assert r['manifest_url'] in (first if r['rank']==3 else second)
    r['selected_first_text_leaf_label']=label
    r['label_role_status']='Catalog contents primary text; damaged' if r['rank']==3 else 'First numbered leaf; primary-text role not yet independently verified'
dump(out/'advertised_manifest_routes.json',records)
dump(out/'retention_validation.json',dict(status='MANIFEST_ROUTES_READY',navigations=2,menu_actions=2,text_states=6,manifest_downloads=0,source_pixel_views=0,screenshots=0,automatic_interface_loading_unmeasured=True,both_agent_tabs_closed=True,exact_menu_excerpts_transfer_checked=True,second_in_session_exact_ID_replacement_verified=True,not_raw_HTTP_or_full_DOM=True,H012_tested=False))
report='reports/LR058_DOCUMENTED_MANIFEST_ROUTE_REPORT.md'
Path(report).write_text('''# LR058 — Advertised manifest routes resolved for both selected comparators

Each institutional viewer exposes a direct IIIF manifest link. We used the two LR057selected records and their visible viewer menus, with no guessed endpoints. [Śāradā manifest](https://iiif.bodleian.ox.ac.uk/iiif/manifest/2b276db3-7815-4ec3-b3a4-e3cdf7058621.json), [Jainanāgarī manifest](https://iiif.bodleian.ox.ac.uk/iiif/manifest/f6e2a7fa-dba5-44fc-accb-3d376ea29106.json).

The Śāradā contents identify fol.2r as the first primary text leaf, explicitly damaged. Modern catalog cards are not substituted. The second viewer begins at1r; that identifies the first numbered leaf, but its primary-text role remains to be inspected under a separate image protocol. Date and script qualifications remain those of LR057, including tentative dating of the Śāradā record.

Two navigations, two menu actions and six text states. Exact menu excerpts pass transfer fingerprints; the second is verified in-session to differ only by the advertised object ID and is saved separately. These excerpts are not rawHTTP/fullDOM. Both temporary tabs are closed. No screenshots, downloads, source-pixel inspections, logins or contacts. Automatic interface loading is unmeasured. H012remains untested.

## Plain-language explanation

**Question.** Can we access fixed historical pages without selecting whichever looks most like Voynich?

**Approach.** We used the library's own image-index links and the first documented text leaves.

**Findings.** Both exact indexes are located; the first sample's initial text leaf is damaged, and that limitation is retained.

**Limitations.** We have not downloaded the indexes or looked at the handwriting yet. A numbered first leaf is not automatically a verified text page.

**Next step.** Retrieve the indexes under fixed limits, validate their page selection, then register a limited visual assessment.
''',encoding='utf8')
print(dict(sealed=seal('LR058',report,'LR058 both institutional manifest routes advertised; first leaf labels fixed, damaged/role uncertainty retained. Exact menu excerpts checked; no pixels, H012untested.',[src,'tools/complete_LR058_metadata.py'],'Bounded metadata menu route resolution, no source image acquisition',{**p['bindings'],src:sha(src)})))
