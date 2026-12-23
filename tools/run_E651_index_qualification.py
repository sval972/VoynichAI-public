from pathlib import Path
import sys,random,time,unittest,io,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.lossless_external_index import index_source
from src.corpus.external_index_summary import IndexSummary
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E651_'+n+'.json')['bindings'])
out=Path('results/E651/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_lossless_external_index'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==16
rng=random.Random(651);parts=['أب','أ','أ','שלום','हिन्दी','αβ','abc','١٢','Ⅳ','َ','\u200c','\u200d','ـ','\r\n','\n',' ','\t','!?','|','#','~~','~~~','PageV01P003','ms0001','xms0001','PageV01P003x','\u2060','_'];batch=[];paths=[];totalspans=0;start=time.monotonic()
for i in range(1000):
    body=''.join(rng.choice(parts) for j in range(rng.randint(0,40)));prefix='######OpenITI#\n#META# synthetic :: אב\n#META#Header#End#' if i%3==0 else '';text=prefix+body;blob=text.encode('utf8');offset=len(prefix.encode('utf8'));rows=list(index_source(blob,offset));stats=IndexSummary()
    for row in rows:stats.add(row)
    summary=stats.result(blob);batch.append(dict(case_id=f'Q{i:04}',source_utf8=text,body_start_byte=offset,spans=rows,summary=summary));totalspans+=len(rows)
    if len(batch)==100:
        path=out/'batches'/f'batch_{len(paths):03}.jsonl.gz';savegz(path,batch);batch.clear();paths.append(path.as_posix())
    assert time.monotonic()-start<1200
assert not batch
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',cases=1000,spans=totalspans,fixtures=16,batches=paths,seed=651,unicode_version=unicodedata.unidata_version,seconds=time.monotonic()-start));print(dict(cases=1000,spans=totalspans))
