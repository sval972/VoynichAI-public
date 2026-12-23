from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1089_companion_v1 import PHASES
for phase in PHASES:
    text="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1089_companion_v1 import stage\nstage('"+phase+"')\n";(R/('tools/run_E1089_companion_'+phase+'_OP.py')).open('x',encoding='utf8',newline='\n').write(text)
source=(R/'tools/close_E1089_v2_OP.py').read_text();source=source.replace('386 closed scopes','388 closed scopes').replace('387 closed scopes','389 closed scopes').replace('387closed','389closed')
anchor="report='reports/E1089_FIXED_PAGE_TWO_GRAPHIC_LABEL_PAIR_REPORT.md'";assert source.count(anchor)==1
prefix="from tools.E1089_companion_v1 import actual as companion_proof,verify_phase,BASE as COMPANION_BASE\nassert companion_proof()\nfor phase in ['font_gate','raster','image_prepare','delivery','pair_prepare','view_record','final','prepare','record']:\n    if io.local(COMPANION_BASE+'/'+phase+'_return.json').exists():assert verify_phase(phase)\nassert verify_phase('font_gate')and verify_phase('final')and verify_phase('prepare')and verify_phase('record')\n"
source=source.replace(anchor,prefix+anchor)
old='audit all bounded page2 font declarations and its source-defined viewport through\npypdf and MuPDF.';new='audit the original page-level pypdf font subset and MuPDF inventory separately,\nplus the source-defined viewport. E1091 adds two complete supported font-resource\ngraph inventories and a sealed whole-metadata receipt before this phase.';assert old in source;source=source.replace(old,new)
old='**Why it matters toward decipherment.**';new='''**Prospective companion safeguard.** E1090 found a real coverage gap on owned
nested-font examples before any source callback. The original frozen E1089
readerA remains a page-level subset; its successful earlier controls are not
upgraded. Prospectively registered E1091 independently covered the supported
source font-resource graph in both methods and found eight declared embedded
fonts, without validating their programs or viewing glyphs. Eight is an observed
result, not a new threshold. A separately qualified/frozen companion wrapper
checks the complete sealed source/code/guard/receipt proof before EVERY original
phase, image capture and paired emission. E1091's two graph workers and E1089's
two original font workers are separate exposures; original fixed image/label
criteria and all uncertainty remain unchanged. No source-guided profile repair.

**Why it matters toward decipherment.**''';assert old in source;source=source.replace(old,new)
old="source_defined_viewport_page=2,font_metadata_workers=2,";new="source_defined_viewport_page=2,font_metadata_workers=2,prior_E1091_complete_graph_metadata_workers=2,companion_graph_proof_checked_before_each_phase=True,";assert old in source;source=source.replace(old,new)
anchor="io.local(report).open('x',encoding='utf8',newline='\\n').write(text)";assert anchor in source
source=source.replace(anchor,"text+='\\nThe original E1089 fixed-page fontA inventory is a page-level subset; complete supported graph coverage is supplied by the separately preserved E1091 witnesses. No independent physical or semantic review is implied.\\n'\n"+anchor)
old="extra=[archive]+[p.relative_to(R).as_posix()for p in(R/'logs/storage_resume_2026_10_03').glob('OP_E1089*')if p.is_file()and'closure_v1'not in p.name]";assert old in source
new="extra=[archive]+[p.relative_to(R).as_posix()for p in(R/'logs/storage_resume_2026_10_03').glob('OP_E1089*')if p.is_file()and'closure_v1'not in p.name]+[p.relative_to(R).as_posix()for p in io.local(COMPANION_BASE).rglob('*')if p.is_file()]+['data/metadata/E1089_companion_definition_v1.json','data/metadata/E1089_companion_qualification_v1.json','data/metadata/E1089_companion_code_freeze_v1.json','results/E1091/report_artifact_manifest.json','data/metadata/E1091_process_outcome.json','results/E1091/v1/reading/return.json']";source=source.replace(old,new)
(R/'tools/close_E1089_v3_OP.py').open('x',encoding='utf8',newline='\n').write(source);print('E1089 NEW companion phase entrypoints/current389-count reporting helper created; all old frozen paths unchanged, no source callbacks.')
