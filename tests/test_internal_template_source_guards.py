from copy import deepcopy
from pathlib import Path
import pytest
from tools.internal_template_runner import validate_sources,NATIVE_SOURCES


def native():
    return dict(id='E2234',owned=False,status='FROZEN_READY',sources=dict(NATIVE_SOURCES),
        bindings={},out='results/E2234',source_role='DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY')


def owned():
    root='results/preparation/20261121_internal_template/owned/INVENTED'
    return dict(owned=True,status='OWNED_FROZEN',owned_root=root,out=root+'/study',
        layout=root+'/owned_layout.json',sources={root+'/archive.json.gz':'0'*64,root+'/models.json.gz':'1'*64},
        bindings={},source_role='OWNED_INVENTED_INTERNAL_TEMPLATE_IDENTITY')


def test_source_roles_refuse_before_any_body_read(monkeypatch):
    monkeypatch.setattr(Path,'read_bytes',lambda self:(_ for _ in ()).throw(AssertionError('BODY MUST NOT OPEN')))
    validate_sources(native(),False);validate_sources(owned(),True)
    cases=[]
    n=native();n['sources']['results/E1111/v1/ZL_EVA/occurrences.jsonl.gz']='2'*64;cases.append((n,False))
    n=native();n['sources']=owned()['sources'];cases.append((n,False))
    n=native();n['source_role']='VAL';cases.append((n,False))
    n=native();n['out']='results/../../data';cases.append((n,False))
    n=owned();n['sources']=dict(NATIVE_SOURCES);cases.append((n,True))
    n=owned();n['sources'][next(iter(n['sources']))]=next(iter(NATIVE_SOURCES.values()));cases.append((n,True))
    n=owned();n['owned_root']='results/E2233/owned/OLD';cases.append((n,True))
    n=owned();n['sources']['results/E2232/producer.json.gz']='3'*64;cases.append((n,True))
    n=owned();n['layout']='data/metadata/folio_split.json';cases.append((n,True))
    for spec,role in cases:
        with pytest.raises(AssertionError):validate_sources(spec,role)

def test_actual_dispatch_rejects_native_archives_as_owned_before_decode():
    import json
    from pathlib import Path
    import subprocess
    import sys
    import tempfile
    from tools import internal_template_runner as run
    base=Path('results/preparation/20261121_internal_template/owned')
    base.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='dispatch_refusal_',dir=base) as temporary:
        folder=Path(temporary).as_posix()
        request=folder+'/refused_spec.json'
        Path(request).write_text(json.dumps(dict(owned=True,status='OWNED_FROZEN',
            source_role='OWNED_INVENTED_INTERNAL_TEMPLATE_IDENTITY',sources=run.NATIVE_SOURCES,
            source_order=list(run.NATIVE_SOURCES),bindings={},owned_root=folder,
            out=folder+'/study',layout=folder+'/layout.json')),encoding='utf-8')
        script='''
import sys
from tools import internal_template_runner as run
def forbidden(*args,**kwargs):
    raise RuntimeError('SOURCE_BODY_DECODE_ATTEMPTED')
run.read_archive=forbidden
sys.argv=['runner','producer','--spec',sys.argv[1],'--freeze-commit','not-needed','--owned']
run.main()
'''
        result=subprocess.run([sys.executable,'-B','-X','utf8','-c',script,request],
            capture_output=True,text=True,timeout=30)
        assert result.returncode!=0 and 'AssertionError' in result.stderr
        assert 'SOURCE_BODY_DECODE_ATTEMPTED' not in result.stderr
        assert not (Path(folder)/'study').exists()
