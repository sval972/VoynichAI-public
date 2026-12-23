from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'tools/checkpoint_selected_scopes_target1_v38_stream.py';old=p.read_text(encoding='utf8');needle='in [13,14,15,16,17,18,19,20,21,22,23,24,25,26,27]';assert old.count(needle)==1
(R/'tools/checkpoint_selected_scopes_target1_v40_stream.py').open('x',encoding='utf8',newline='\n').write(old.replace(needle,needle[:-1]+',28]'))
s=(R/'tools/checkpoint_selected_scopes_target1_v39_stream.py').read_text(encoding='utf8').replace('v38_stream','v40_stream');(R/'tools/checkpoint_selected_scopes_target1_v41_stream.py').open('x',encoding='utf8',newline='\n').write(s)
s=(R/'tools/checkpoint_next_closed_scope_OP_v25.py').read_text(encoding='utf8').replace('v39_stream','v41_stream').replace('E1053_partial_checkpoint_qualification','E1054_checkpoint_successor_qualification');(R/'tools/checkpoint_next_closed_scope_OP_v26.py').open('x',encoding='utf8',newline='\n').write(s)
print('Additive successor checkpoint helpers prepared; old failed paths retained.')
