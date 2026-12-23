from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
created={};old={}
for src,dst in [('tools/prepare_E439_fixed_alignment_display.py','tools/prepare_E445_direct_reference_display.py'),('tools/freeze_E439_display.py','tools/freeze_E445_display.py'),('tools/verify_E439_alignment_display.py','tools/verify_E445_direct_reference_display.py')]:
    old[src]=sha(src);assert not Path(dst).exists();text=Path(src).read_text(encoding='utf8').replace('E439','E445').replace('tools.E445_display_coordinates','tools.E439_display_coordinates').replace('tests.test_E445_display_coordinates','tests.test_E439_display_coordinates').replace('[2412,2375]','[3600,3551]').replace('(2412,2375)','(3600,3551)')
    if 'prepare_' in dst:
        a=text.index("future=load('results/E438/v1/fixed_future_view_plan.json')");b=text.index('\nwith Image.open',a)
        text=text[:a]+"box=p['box'];r=next(r for r in load('results/E438/v1/mapped_records.json') if r['id']==1);assert r['source_index']==0;points=display_points(r['source_vertices_fraction'],box,p['display_scale'])"+text[b:]
    if 'verify_' in dst:text=text.replace("r['mapped_vertices_fraction']","r['source_vertices_fraction']")
    Path(dst).write_text(text,encoding='utf8');created[dst]=sha(dst)
assert all(sha(k)==v for k,v in old.items());dump(Path('data/metadata/E445_entrypoint_derivation.json'),dict(originals_preserved=old,created=created,separate_reference_coordinates_source_and_scope=True,reuses_qualified_E439_display_and_rectangle_helpers=True))
