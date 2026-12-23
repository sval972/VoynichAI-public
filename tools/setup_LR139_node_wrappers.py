from pathlib import Path
R=Path(__file__).resolve().parents[1]
for i in range(6):
    code=f"from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.check_LR139_node import main\nmain({i})\n"
    with (R/f'tools/check_LR139_node_{i:02d}.py').open('x',encoding='utf8') as f:f.write(code)
print('Six exclusive guarded wrappers prepared; no page/source read')
