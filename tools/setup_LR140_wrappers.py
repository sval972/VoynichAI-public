from pathlib import Path
R=Path(__file__).resolve().parents[1]
for i in range(3):
    with (R/f'tools/check_LR140_node_{i:02d}.py').open('x',encoding='utf8') as f:f.write(f"from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.check_LR140_node import main\nmain({i})\n")
print('Three exclusive node wrappers created; no source calls')
