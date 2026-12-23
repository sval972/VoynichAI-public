import itertools
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load
def toy(words,eligible=None,**kw):
    r=dict(split='train',page='f1r',folio_group='f1',locus_type='P0',locator='@',segments=list(words),eligible=[True]*len(words) if eligible is None else eligible);r.update(kw);return r
def sequences():return [list(s) for n in range(3,7) for s in itertools.product('ab',repeat=n)]
def inputs():
    result={};split=load('data/metadata/folio_split.json')
    for i,(e,v) in enumerate(zip(read('results/E669/v1/PROVENANCE/all_train_origins.jsonl.gz'),read('results/E669/v2/DESCRIPTORS/all_train_descriptors.jsonl.gz'),strict=True)):
        r=e['source_record'];assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];assert v['v1_record_index']==i and v['source_id']==r['source_id'] and v['locus_id']==r['locus_id']
        k=(r['source_id'],r['locus_id']);assert k not in result
        result[k]=dict(record_index=i,row=r,segments=e['origin_ledger']['segments'],descriptors=v['descriptors'])
    return result
def view(e,descriptor):
    if e is None:return None
    r=e['row'];return dict(split=r['split'],page=r['page'],folio_group=r['folio_group'],locus_type=r['locus_type'],locator=r['locator'],segments=[s['text'] for s in e['segments']],eligible=[s[descriptor] for s in e['descriptors']['segments']])
