from pathlib import Path
R=Path(__file__).resolve().parents[1]
t=(R/'tools/qualify_E1071.py').read_text().replace('E1071','E1082')
t=t.replace('from tools.E1082_delivery_A','from tools.E1071_delivery_A').replace('from tools.E1082_delivery_B','from tools.E1071_delivery_B')
t=t.replace("root=io.BASE+'/qualification'", "root=io.BASE+'/qualification/delivery'")
t=t.replace("owned=dict(s,original_image_bytes", "owned=dict(s,**s['targets'][0]);owned.update(original_image_bytes")
t=t.replace("c=dict(mode='DELIVERY',owned_spec=owned,", "c=dict(mode='DELIVERY',target_role='ENGLISH',owned_spec=owned,")
a=t.index('record=dict(whole_frame_visible=');b=t.index("for raw,want in",a);t=t[:a]+t[b:]
t=t.replace("'tools/E1070_projection_A.py','tools/E1070_projection_B.py','data/metadata/E1070_qualification.json',", "'tools/E1071_delivery_A.py','tools/E1071_delivery_B.py',")
t=t.replace('fresh_observation_flow=True,unchanged_observation_qualification_reused=True,','fresh_delivery_flow=True,')
t=t.replace("'data/metadata/E1082_qualification.json'", "'data/metadata/E1082_delivery_qualification.json'")
with(R/'tools/qualify_E1082_delivery.py').open('x',encoding='utf8',newline='\n')as f:f.write(t)
print('E1082 owned-only delivery qualification prepared using unchanged E1071 consumers; zero captures or source pixels.')
