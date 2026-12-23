import ast
from pathlib import Path
import subprocess
import sys


def test_extracted_helpers_have_identical_scientific_ast():
    destination=ast.parse(Path('tools/internal_template_pure_helpers.py').read_text())
    for path,name in [('tools/E2221_verify.py','LiteralMemory'),
                      ('tools/readable_hurdle_study.py','FreshHurdleKernel'),
                      ('tools/count_extent_width_study.py','opportunity_inference'),
                      ('tools/E2230_verify.py','indexed_counts')]:
        original=next(n for n in ast.parse(Path(path).read_text()).body if getattr(n,'name',None)==name)
        copied=next(n for n in destination.body if getattr(n,'name',None)==name)
        if name=='FreshHurdleKernel':
            original.bases=[ast.Name(id='HurdleKernel',ctx=ast.Load())]
        assert ast.dump(original)==ast.dump(copied),name


def test_real_study_and_checker_helper_imports_cannot_read_metadata_or_data():
    script='''
from pathlib import Path
import os,sys
root=Path.cwd()
def guard(event,args):
    if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
        p=Path(os.fsdecode(args[0])).resolve()
        if p.is_relative_to(root):
            assert p.suffix.lower() in ('.py','.pyc','.pyd','.dll'),str(p)
sys.addaudithook(guard)
from tools import internal_template_study
from tools.internal_template_pure_helpers import indexed_counts
from tools.prepare_unit_edit_reference import working_set
assert working_set()>0
print('CODE_ONLY_IMPORT_PASS')
'''
    result=subprocess.run([sys.executable,'-B','-X','utf8','-c',script],capture_output=True,text=True,timeout=90)
    assert result.returncode==0,result.stderr
    assert result.stdout.strip()=='CODE_ONLY_IMPORT_PASS'
