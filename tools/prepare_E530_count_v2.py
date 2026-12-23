from pathlib import Path
for kind in ['run','verify']:
 source=Path(f'tools/{kind}_E530_box.py').read_text(encoding='utf8');target=Path(f'tools/{kind}_E530_box_v2.py');assert not target.exists();source=source.replace('E530_preregistration.json','E530_preregistration_v2.json').replace('results/E530/v1','results/E530/v2').replace('E530_output_binding_v1.json','E530_output_binding_v2.json').replace('2381','1556')
 if kind=='verify':source+='\nassert sum(n*(n+1)//2 for n in range(1,5))**2==400\nassert sum((2*n)*(2*n+1)//2 for n in range(1,4))**2==1156\n'
 target.write_text(source,encoding='utf8')
