"""Typed whole common/private graph contracts; no physical or semantic assertion."""
import json
from tools import E1091_io as io
def typed(v):return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)
def validate(value,role,count,s):
    assert type(value)is dict and set(value)=={'common','private'};c=value['common'];p=value['private']
    assert type(c)is dict and set(c)=={'format','page_count','physical_PDF_page','graph_profile_supported','all_declared_fonts_supported','font_records'}and c['format']=='PDF'and type(c['page_count'])is int and c['page_count']==count and type(c['physical_PDF_page'])is int and c['physical_PDF_page']==2 and type(c['graph_profile_supported'])is bool
    assert type(p)is dict and p['engine']==('pypdf'if role=='A'else'MuPDF')and type(p['font_programs_decoded'])is type(p['document_text_APIs'])is int and p['font_programs_decoded']==p['document_text_APIs']==0 and type(p['whole_supported_graph_claim'])is type(p['private_trace_complete'])is bool and p['whole_supported_graph_claim']is p['private_trace_complete']is c['graph_profile_supported']
    assert type(p['resource_containers'])is type(p['font_declarations'])is type(p['XObject_edges'])is type(p['graphics_states'])is list and len(p['resource_containers'])<=s['resource_container_cap']and len(p['font_declarations'])<=s['font_declaration_cap']
    declarations=p['font_declarations'];assert [v['index']for v in declarations]==list(range(1,len(declarations)+1))and all(type(v['index'])is type(v['xref'])is int and v['xref']>0 and type(v['resource_path'])is type(v['container_path'])is type(v['alias'])is str for v in declarations)
    identities=[]
    for row in p['resource_containers']:
        ident=row['identity'];assert type(ident)is list and len(ident)==2 and ident[0]in ['PAGE','FORM']and type(ident[1])is int and ident[1]>0 and type(row['depth'])is int and 0<=row['depth']<=s['resource_depth_cap']and type(row['resource_path'])is str and type(row['keys'])is list and all(type(k)is str for k in row['keys']);identities.append(typed(ident))
    assert len(identities)==len(set(identities))
    if c['graph_profile_supported']:
        assert p['profile_refusal']is None and type(c['all_declared_fonts_supported'])is bool and type(c['font_records'])is list and len(c['font_records'])<=s['unique_font_cap']
        records=c['font_records'];ids=[]
        for v in records:assert type(v)is dict and set(v)=={'xref','classification'}and type(v['xref'])is int and v['xref']>0 and type(v['classification'])is str and v['classification']in io.CLASSES;ids.append(v['xref'])
        assert ids==sorted(set(ids))and set(ids)=={v['xref']for v in declarations}and c['all_declared_fonts_supported']is all(v['classification']!='UNSUPPORTED_FONT_PROFILE'for v in records)
        if role=='A':observed={v['xref']:v['metadata']['classification']for v in declarations}
        else:
            assert type(p['font_metadata'])is type(p['full_page_font_tuples'])is list and all(type(v)is list and v and type(v[0])is int and v[0]>0 for v in p['full_page_font_tuples'])and {v[0]for v in p['full_page_font_tuples']}==set(ids)and all(type(v['xref'])is int and v['xref']>0 for v in p['font_metadata']);observed={v['xref']:v['metadata']['classification']for v in p['font_metadata']}
        assert observed=={v['xref']:v['classification']for v in records}
        paths=[v['resource_path']for v in p['resource_containers']];assert len(paths)==len(set(paths));assert len([v for v in p['resource_containers']if v['identity'][0]=='PAGE'and v['resource_path']=='PAGE2'and v['depth']==0])==1
        forms={tuple(row['identity'])for row in p['resource_containers']if row['identity'][0]=='FORM'};edge_forms=set()
        for row in p['resource_containers']:
            for key in ['Font_aliases','XObject_aliases']:assert type(row[key])is list and all(type(x)is str for x in row[key])and len(row[key])==len(set(row[key]))
            assert [v['alias']for v in declarations if v['container_path']==row['resource_path']]==row['Font_aliases']and [v['alias']for v in p['XObject_edges']if v['resource_path']==row['resource_path']]==row['XObject_aliases']
        assert all(v['container_path']in paths and v['resource_path']==v['container_path']+'/Font'for v in declarations)
        for edge in p['XObject_edges']:
            assert type(edge['xref'])is int and edge['xref']>0 and type(edge['alias'])is type(edge['resource_path'])is type(edge['subtype'])is str and edge['resource_path']in paths
            if edge['subtype']in ['Form','/Form']:assert ('FORM',edge['xref'])in forms;edge_forms.add(('FORM',edge['xref']))
            else:assert edge['subtype']in ['Image','/Image']
        assert forms==edge_forms
    else:assert c['all_declared_fonts_supported']is c['font_records']is None and type(p['profile_refusal'])is str and p['profile_refusal']
    return True
