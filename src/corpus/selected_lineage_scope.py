"""ID-only lineage in an explicit already-admitted TRAIN image scope."""
from src.corpus.selected_taxonomy_projection import index_exact,references

def join_selected(annotations,projections,allowed_image_ids):
    if not annotations or not allowed_image_ids or any(type(s) is not str for s in allowed_image_ids):raise ValueError('Explicit nonempty admitted scope required')
    ids=[r['id'] for r in annotations]
    if len(ids)!=len(set(ids)) or any(r['image_id'] not in allowed_image_ids for r in annotations):raise ValueError('Duplicate annotation or outside admitted scope')
    graphs=index_exact(projections['digipal_graph'],{r['graph_id'] for r in annotations});idiographs=index_exact(projections['digipal_idiograph'],references(projections['digipal_graph'],'idiograph_id'));allographs=index_exact(projections['digipal_allograph'],references(projections['digipal_idiograph'],'allograph_id'));references(projections['digipal_allograph'],'character_id');rows=[]
    for annotation in annotations:
        g=graphs[annotation['graph_id']];i=idiographs[g['idiograph_id']];a=allographs[i['allograph_id']];rows.append(dict(annotation_id=annotation['id'],image_id=annotation['image_id'],graph_id=g['id'],idiograph_id=i['id'],allograph_id=a['id'],character_id=a['character_id']))
    return rows
