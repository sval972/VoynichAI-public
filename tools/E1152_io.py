import sys,json,gzip,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
from tools.E1151_io import load,sha,write,gz,models
SOURCE='results/E030/v1/records.jsonl.gz'
MEMBERS='results/E030/v1/memberships.json'
def records():
    with gzip.open(R/SOURCE,'rt',encoding='utf-8') as stream:
        for line in stream:yield json.loads(line)
def verify():
    for name in ('data/metadata/E1152_preregistration.json','data/metadata/E1151_model_freeze.json'):
        for p,h in load(name)['bindings'].items():assert sha(p)==h,p
def scope():return load('data/metadata/E1152_preregistration.json')['scope']
