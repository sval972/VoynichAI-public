"""One registered projection of an emitted TRAIN parameter definition."""
import gzip,hashlib,json
from pathlib import Path
from datetime import datetime,timezone

R=Path(__file__).resolve().parents[1]
OUT=R/'results/preparation/20261121_profile_hurdle'
SOURCE='results/E1507/producer.json.gz'
SHA='0181b8aef91d17a34dc0811b8b08d845f4a6a166cad6be62dbe17680587b71e8'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'classgroup_admission.json').open('x') as f:
        json.dump(dict(source=SOURCE,sha256=SHA,status='ADMISSION_STARTED',
                       utc=datetime.now(timezone.utc).isoformat(),allowed_passes=1),f,indent=2)
    raw=(R/SOURCE).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
    p=json.loads(gzip.decompress(raw))
    split=json.loads((R/'data/metadata/folio_split.json').read_text())
    folds=json.loads((R/'data/metadata/E005_development_folds.json').read_text())['folds']
    assert p['outcome']=='TRAIN_CURRENT_PARAMETERS'
    # Validate BOTH views' roles before projecting any class memberships.
    for v,b in p['views'].items():
        assert v in ('ZL_EVA','IT_EVA')
        assert all(split[g]['split']=='train' for g in b['train_groups'])
        assert all(r['group'] in b['train_groups'] and r['page'] in split[r['group']]['pages']
                   and r['fold']==folds[r['group']] for r in b['identities'])
    out=dict(role='FROZEN_TRAIN_PROFILE_CLASSGROUP_DEFINITION',source=SOURCE,source_sha256=SHA,
             original_metadata_reads=0,original_inputs_reopened=False,
             full_composite_TRAIN_counts_tables_incidentally_decoded=True,
             full_counts_used_for_spelling_fitting=False,views={})
    for v,b in p['views'].items():
        a,bb=map(set,(b['class_groups']['A'],b['class_groups']['B']))
        assert not a&bb and a|bb<=set(b['train_groups'])
        assert set(b['train_groups'])=={r['group'] for r in b['identities']}
        assert len(b['identities'])==len({r['source_index'] for r in b['identities']})
        support={str(f):{z:dict(groups=len([g for g in b['class_groups'][z] if folds[g] not in (f,(f+1)%5)]),
                               folds=sorted({folds[g] for g in b['class_groups'][z] if folds[g] not in (f,(f+1)%5)}))
                         for z in ('A','B')} for f in range(5)}
        out['views'][v]=dict(class_groups=b['class_groups'],train_groups=b['train_groups'],
                             identities=b['identities'],three_fold_group_support=support,
                             unknown_groups=sorted(set(b['train_groups'])-a-bb))
    data=json.dumps(out,indent=2,sort_keys=True).encode()
    with (OUT/'classgroup_definition.json').open('xb') as f:f.write(data)
    receipt=dict(status='CLOSED_PROJECTION_COMPLETE',admissions=1,remaining=0,
                 source_sha256=SHA,output_sha256=hashlib.sha256(data).hexdigest(),
                 views={v:dict(groups={z:len(x) for z,x in b['class_groups'].items()},
                               unknown_groups=len(b['unknown_groups']),
                               minimum_threefold_groups=min(c['groups'] for a in b['three_fold_group_support'].values() for c in a.values()),
                               minimum_threefold_occupied_folds=min(len(c['folds']) for a in b['three_fold_group_support'].values() for c in a.values()))
                        for v,b in out['views'].items()})
    with (OUT/'classgroup_receipt.json').open('x') as f:json.dump(receipt,f,indent=2)
    print(json.dumps(receipt))


if __name__=='__main__':main()
