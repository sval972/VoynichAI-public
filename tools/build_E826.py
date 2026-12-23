"""Exact reused-PNG derivative; source-free fixtures adapted to two-page stop."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
paths={16:'results/E820/v1/render/pages/page-016.png',31:'results/E824/v1/render/pages/page-031.png'}
for name in ['E810_contract.py','E810_reference.py','run_E810_pre_view.py','run_E810_final.py','prepare_E810_next_view.py','record_E810_observation.py','freeze_E810.py']:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E810','E826').replace('PAGES=[9,12,14,15,16]','PAGES=[16,31]\nPATHS='+repr(paths)).replace('(9,12,14,15,16)','(16,31)').replace('len(rows)!=5','len(rows)!=2').replace('<=5','<=2').replace('len(observations)!=5','len(observations)!=2').replace('n>5','n>2').replace('n!=5','n!=2').replace('five rows','two rows').replace('ALL_FIVE','ALL_TWO')
 s=s.replace('f"results/E807/v1/render/pages/page-{r[\'PDF_page\']:02}.png"',"PATHS[r['PDF_page']]").replace("'results/E807/v1/render/pages/page-%02d.png'%expected",repr(paths)+'[expected]')
 if name=='freeze_E810.py':s=s.replace('E826_WILLIS_CVC_TRANSCRIPTION_PROTOCOL.md','E826_WILLIS_PRINTED_FORM_IDENTIFICATION_PROTOCOL.md').replace("registration_commit='c75f7ec5b'","registration_commit='7f644ff8e'")
 if name=='E810_contract.py':s+='\nfrom tools.E826_forms import forms\n'
 if name=='E810_reference.py':s+='\nfrom tools.E826_forms_reference import forms\n'
 (R/'tools'/name.replace('E810','E826')).open('xb').write(s.encode('utf8'))
s=(R/'tools/E825_io.py').read_text(encoding='utf8').replace('E825','E826');(R/'tools/E826_io.py').open('xb').write(s.encode('utf8'))
s=(R/'tools/audit_E810.py').read_text(encoding='utf8').replace('E810','E826').replace('selection,sequence','selection,sequence,forms')
a=s.index("    reg,bindings=frozen();old=");b=s.index("    write(B+'/pre_view_audit.json'",a)
s=s[:a]+'''    reg,bindings=frozen()
    for r in reg['images']:
        origin=reg['origin_scopes'][str(r['PDF_page'])];old=read(f'results/{origin}/v1/pre_view_audit.json');assert old['ready']
        assert [z for z in old['pages'] if z['PDF_page']==r['PDF_page']]==[r]
        o=read(f'results/{origin}/v1/observations/{r['PDF_page']:02}_observation.json')
        a=read(f'results/{origin}/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['source_sha256']==reg['source_sha256']
        assert o['view_status']=='COMPLETE' and all(o[k]==r[k] for k in r) and sha(r['path'])==r['sha256']
        with Image.open(R/r['path']) as im:assert im.format=='PNG' and list(im.size)==r['pixels'];im.verify()
        with Image.open(R/r['path']) as im:im.load()
'''+s[b:]
a=s.index("    old=read('results/E807/v1/independent_audit.json')");b=s.index("    g=read('logs/storage",a);s=s[:a]+s[b:]
s=s.replace("transcription_decision.json","form_decision.json")
at=s.index("    for p,h in a['bindings'].items()",s.index('def final():'))
s=s[:at]+"    p1,anchors=forms(obs,decision);assert decision['P1']==p1\n"+s[at:]
s=s.replace("P1='PRIOR_TITLE_IDENTITY_WITH_UNRESOLVED_PARATEXT_LAYERS'","P1=p1,form_anchors=anchors").replace("P3='TWO_WORD_DERIVATIONS_NOT_YET_RUN_FULL_ENCODER_NOT_READY'","P3='FULL_PHYSICAL_ENCODER_NOT_READY'").replace('p.read_text())',"p.read_text(encoding='utf8'))")
(R/'tools/audit_E826.py').open('xb').write(s.encode('utf8'))
print('E826 exact two-page reused-image pipeline built; no source pixels decoded.')
