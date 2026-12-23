from pathlib import Path
from datetime import datetime,timezone
import sys,ast,importlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E679_'+n+'.json')['bindings'])
stage=sys.argv[1];external={}
if stage=='source_code':
    check_guard('E679_INDEPENDENT_OUTLINE_QUALIFICATION');assert load('results/E679/v1/QUALIFICATION/independent_audit.json')['all_complete'];paths=['tools/verify_E679_qualification.py','tools/frame_E679_font_programs.py','tools/compare_E679_font_units.py','tools/freeze_E679_font_stages.py','results/E679/v1/QUALIFICATION/independent_audit.json','results/E679/v1/QUALIFICATION/reconstructed_raw_questions.jsonl.gz']
    for p in paths:
        if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
    modules=['fontTools','fontTools.ttLib','fontTools.ttLib.ttFont','fontTools.ttLib.ttGlyphSet','fontTools.ttLib.tables._g_l_y_f','fontTools.ttLib.tables._c_m_a_p','fontTools.pens.recordingPen','fontTools.pens.basePen','fontTools.pens.transformPen']
    for name in modules:
        mod=importlib.import_module(name);q=Path(mod.__file__).resolve();external[q.as_posix()]=sha(q)
elif stage=='unit_output':
    verify_bindings(load('data/metadata/E679_source_code_freeze.json')['bindings']);check_guard('E679_SOURCE_FONT_PROGRAM_FRAMING');paths=[p.as_posix() for p in Path('results/E679/v1/FONTS').iterdir() if p.is_file()]
elif stage=='comparison_output':
    verify_bindings(load('data/metadata/E679_unit_output_freeze.json')['bindings']);check_guard('E679_CROSS_FONT_EXACT_COMPARISON');paths=[p.as_posix() for p in Path('results/E679/v1/COMPARISON').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E679_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},external_runtime_bindings=external,no_source_answers_or_new_images=True))
