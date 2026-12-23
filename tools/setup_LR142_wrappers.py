from pathlib import Path
R=Path(__file__).resolve().parents[1]
for i in range(2):
    with (R/f'tools/prepare_LR142_doc_{i:02d}.py').open('x',encoding='utf8') as f:f.write(f"from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.prepare_LR142_document import main\nmain({i})\n")
print('Two exclusive document-intent wrappers prepared')
