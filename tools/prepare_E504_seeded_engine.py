"""Create separately preserved seed-aware derivatives; never edit old engines."""
from pathlib import Path
source=Path('src/statistics/unit_expansion_dictionary_forward.py').read_text(encoding='utf8')
new=source.replace('def infer_forward(','def infer_seeded_forward(',1).replace('gate_cache_entries=20000):','gate_cache_entries=20000, initial_key=None):',1)
marker='    words=sorted(set(vocabulary));'
validation="""    seed=dict(initial_key) if initial_key is not None else {}
    present={u for row in encoded for u in row}
    if any(type(u) is not int or u<0 or u not in present or type(v) is not str or not 1<=len(v)<=max_expansion for u,v in seed.items()):raise ValueError('In-domain bounded literal seed key required')
    if len(seed)!=len(set(seed.values())):raise ValueError('Injective seed key required')
"""
assert new.count(marker)==1;new=new.replace(marker,validation+marker,1).replace("initial=forward({});stack=[('search',tuple(range(len(encoded))),{})]","initial=forward(seed);stack=[('search',tuple(range(len(encoded))),dict(seed))]",1)
dest=Path('src/statistics/unit_expansion_dictionary_seeded.py');assert not dest.exists();dest.write_text(new,encoding='utf8')
source=Path('tools/E498_independent_recursive_forward.py').read_text(encoding='utf8')
new=source.replace('def replay(','def replay_seeded(',1).replace('max_gate_calls,gate_cache_entries):','max_gate_calls,gate_cache_entries,initial_key=None):',1).replace('key={};used=set()','key=dict(initial_key or {});used=set(key.values())',1)
dest=Path('tools/E504_independent_recursive_seeded.py');assert not dest.exists();dest.write_text(new,encoding='utf8')
