from pathlib import Path
import json
x=json.loads(Path('data/raw/LR007_naibbe/03_tree.json').read_bytes());h=json.loads(Path('data/raw/LR007_naibbe/01_head.json').read_bytes());history=json.loads(Path('data/raw/LR007_naibbe/02_history.json').read_bytes());print(dict(entries=len(x['tree']),truncated=x['truncated'],head=h['sha'],date=h['commit']['committer']['date'],history=len(history)));print([(z['sha'],z['commit']['committer']['date'],z['commit']['message'].splitlines()[0]) for z in history[:6]])
