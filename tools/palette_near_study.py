"""Frozen broad-relative count on saved complete cohorts; no sampling or I/O."""
import hashlib,json
from tools import palette_near_core as core,common_near_study as common
from tools.prepare_unit_edit_reference import validate as validate_definitions
from tools.profile_cell_runner import encode
VIEWS=('ZL_EVA','IT_EVA');MODELS=('POOL_BASE','PROFILE_FRESH','POST_EVENT_IDENTITY')

def palettes(packet):
    assert packet['role']=='REFERENCE_RULE_DEFINITIONS_NOT_CORPUS'
    assert packet['source_sha256']=='bb91fd7b68e1042eda554b7802ffbda08fd7bea5cab95c06729bee2e1455a746'
    assert packet['all_segmentations_allowed'] and packet['external_manuscript_informed_rule_palette']
    assert validate_definitions(packet['source_inventory'])==packet['palettes']
    out={v:tuple(packet['palettes'][v.split('_')[0]]) for v in VIEWS}
    assert [len(out[v]) for v in VIEWS]==[46,56] and max(map(len,out[VIEWS[0]]+out[VIEWS[1]]))==5
    return out

def geometry(frames,matched,owned):
    assert sum(map(len,frames.values()))==2257 and sum(len(r['text'].split(' ')) for rs in frames.values() for r in rs)==17676
    assert all(r['group'].startswith('OWN') is owned for rs in frames.values() for r in rs)
    assert [len(matched[v]) for v in VIEWS]==([682,682] if owned else [679,679])
    assert [sum(len(r['text'].split(' ')) for r in matched[v]) for v in VIEWS]==([5000,5537] if owned else [4968,5023])

def project(main,packet,split,folds,owned,audit,budget):
    assert main['source_role']=='DERIVED_TRAIN_POST_EVENT_IDENTITY' and main['protected_access'] is False
    assert main['global_parameters_unchanged_after_query'] and main['raw_frames_preserved'] and main['original_MS_first_words_omitted']
    assert main['models']==list(MODELS) and main['generation_cohorts']==19
    units=palettes(packet);frames=main['original_frames'];matched,disposition=common.match_locations(frames,split,folds,audit)
    assert disposition==main['matching_disposition'] and {v:common.qualified.old.base.digest(rs) for v,rs in matched.items()}==main['matched_record_digests']
    groups=sorted({r['group'] for r in matched[VIEWS[0]]});assert groups==main['common_groups'] and len(groups)==43
    geometry(frames,matched,owned);records={};panels={}
    for fv in VIEWS:
        for ov in VIEWS:
            key=fv+'__'+ov;book={}
            assert set(main['panels'][key])==set(groups)
            for g in groups:
                rs=[r for r in matched[ov] if r['group']==g];records[(key,g)]=rs;old=main['panels'][key][g]
                counted=core.records_count(rs,[r['text'] for r in rs],units[ov],audit,budget)
                assert counted[:2]==[old['observed'][3],old['observed'][5]] and len(rs)==old['records']
                assert sum(len(r['text'].split(' ')) for r in rs)==len(old['words'])
                book[g]=dict(records=len(rs),observed=counted,generation={m:[None]*19 for m in MODELS},source_typed_generation={m:[[d['moments'][3],d['moments'][5]] for d in old['generation'][m]] for m in MODELS},source_generation_record_hashes={m:[d['generated_record_sha256'] for d in old['generation'][m]] for m in MODELS})
            panels[key]=book
    return frames,matched,disposition,units,records,panels

def consume_generation(panels,records,units,groups,rows,audit,budget,checkpoint):
    seen=set();drawn=0
    for identity in rows:
        assert set(identity)=={'cell','group','model','draw','texts','operation_counts','seed'}
        key,g,m,d=(identity[x] for x in ('cell','group','model','draw'));tag=(key,g,m,d)
        assert tag not in seen and key in panels and g in panels[key] and m in MODELS and type(d)==int and 0<=d<19;seen.add(tag)
        fv,ov=key.split('__');fi=VIEWS.index(fv);oi=VIEWS.index(ov);mi=MODELS.index(m);gi=groups.index(g)
        assert identity['seed']==224100000+1000000*fi+100000*oi+10000*mi+100*gi+d
        target=panels[key][g];assert hashlib.sha256(encode(identity)).hexdigest()==target['source_generation_record_hashes'][m][d]
        counted=core.records_count(records[(key,g)],identity['texts'],units[ov],audit,budget)
        assert counted[:2]==target['source_typed_generation'][m][d] and counted[0]==target['observed'][0]
        target['generation'][m][d]=counted;drawn+=sum(len(t.split(' ')) for t in identity['texts'])
        if d==18:checkpoint(dict(stage='EXISTING_COHORT_GROUP_MODEL_RECOUNTED',cell=key,group=g,model=m,cohorts=19,record_rows_seen=len(seen),generated_words_recounted=drawn))
        budget()
    assert len(seen)==4*43*3*19 and all(all(d is not None for d in r['generation'][m]) for book in panels.values() for r in book.values() for m in MODELS)
    return drawn,len(seen)

def evaluate(main,packet,rows,split,folds,owned,audit,budget,checkpoint):
    frames,matched,disposition,units,records,panels=project(main,packet,split,folds,owned,audit,budget)
    words,cohorts=consume_generation(panels,records,units,main['common_groups'],rows,audit,budget,checkpoint)
    expected=19*len(MODELS)*len(VIEWS)*sum(len(r['text'].split(' ')) for rs in matched.values() for r in rs)
    assert words==main['new_generation_words']==expected
    assessment={k:core.assess(book,audit) for k,book in panels.items()}
    return dict(source_role='DERIVED_TRAIN_PALETTE_RELATIVE_COUNTS',protected_access=False,original_frames=frames,raw_frames_preserved=True,matching_disposition=disposition,matched_record_digests=main['matched_record_digests'],common_groups=main['common_groups'],panels=panels,assessment=assessment,outcome=core.verdict(assessment),all_four_stronger_lower_beyond_margin=all(x['stronger_primary_lower_beyond_margin'] for x in assessment.values()),models=list(MODELS),cohorts=19,words_from_existing_GENERATION=words,generation_record_rows=cohorts,new_generations=0,new_model_fits=0,source_old_retention_outcome_unchanged=main['outcome'],typed_pair_reproduction_exact=True,original_MS_first_words_omitted=True,all_pair_denominators_retained=True,definition_is_pairwise_palette_union_not_unique_STA_parse=True,palette_counts={v:len(u) for v,u in units.items()},source_observed_words={v:sum(len(r['text'].split(' ')) for r in matched[v]) for v in VIEWS})

def verify_new_output(data,packet,rows,split,folds,audit,budget,checkpoint,owned=False):
    assert data['source_role']=='DERIVED_TRAIN_PALETTE_RELATIVE_COUNTS' and data['protected_access'] is False
    assert data['new_generations']==data['new_model_fits']==0 and data['typed_pair_reproduction_exact'] and data['all_pair_denominators_retained']
    frames=data['original_frames'];matched,disposition=common.match_locations(frames,split,folds,True)
    geometry(frames,matched,owned)
    assert disposition==data['matching_disposition'] and {v:common.qualified.old.base.digest(rs) for v,rs in matched.items()}==data['matched_record_digests']
    units=palettes(packet);groups=data['common_groups'];assert len(groups)==43
    assert set(data['panels'])=={f+'__'+o for f in VIEWS for o in VIEWS}
    records={};rebuilt={}
    for key,book in data['panels'].items():
        fv,ov=key.split('__');assert fv in VIEWS and ov in VIEWS and set(book)==set(groups)
        rebuilt[key]={}
        for g,r in book.items():
            rs=[x for x in matched[ov] if x['group']==g];records[(key,g)]=rs
            counted=core.records_count(rs,[r['text'] for r in rs],units[ov],audit,budget)
            assert counted==r['observed'] and len(rs)==r['records']
            rebuilt[key][g]=dict(r,generation={m:[None]*19 for m in MODELS})
    words,cohorts=consume_generation(rebuilt,records,units,groups,rows,audit,budget,checkpoint)
    assert words==data['words_from_existing_GENERATION'] and cohorts==data['generation_record_rows']
    assert all(rebuilt[k][g]['generation']==data['panels'][k][g]['generation'] for k in rebuilt for g in rebuilt[k])
    assessed={k:core.assess(book,True) for k,book in rebuilt.items()};assert core.verdict(assessed)==data['outcome']
    return assessed,dict(existing_generated_words_recounted=words,generated_record_rows=cohorts,original_source_archives_reopened=0,raw_typed_and_palette_graphs_reconstructed=True,all_widths_and_hashes_reconstructed=True,model_or_sampler_rerun=False)
