import copy,shutil
from tools import E1091_io as io
from tools.E1091_driver import run
MANIFEST='data/metadata/E1091_owned_code_manifest_v1.json'
def reject(callback):
    try:callback()
    except Exception:return True
    return False
def flow(root,i,name,faults=None,expected_count=None):
    row=io.read('data/metadata/E1091_owned_inputs_v1.json')['records'][name];folder=root+'/'+str(i);io.owned(folder).mkdir(parents=True,exist_ok=False);source=folder+'/owned.pdf';shutil.copyfile(io.owned(row['path']),io.owned(source));config=folder+'/config.json';io.write(config,dict(source=source,source_bytes=row['bytes'],source_SHA256=row['SHA256'],expected_page_count=row['count']if expected_count is None else expected_count,owned_manifest=MANIFEST,faults=faults or{}));a=run(config,folder+'/run',True);io.write(folder+'/audit.json',a);return a
def full_record(a,role):
    actor=next(v for v in a['actors']if v['role']==role);v=io.read(actor['result']);ledger=io.read(v['ledger']['path']);return dict(common=ledger['projection'],private=ledger['private'])
