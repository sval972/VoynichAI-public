from pathlib import Path
R=Path(__file__).resolve().parents[1]
def create(p,t):
    with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(t)
for role in ['A','B']:
    p=R/('tools/E1082_projection_'+role+'.py');old=p.read_text();create('tools/E1082_projection_'+role+'_pre_geometry_v1.py',old)
    if role=='A':
        needle="            ok=group['box']is not None and group['localisation_confidence']=='HIGH'"
        insert="""            if group['box']is not None and leaf['row_box']is not None:
                x0,y0,x1,y1=group['box'];rx0,ry0,rx1,ry1=leaf['row_box'];assert rx0<=x0<x1<=rx1 and ry0<=y0<y1<=ry1
            if name=='NEXT_GROUP'and group['box']is not None and leaf['groups'][0]['box']is not None:assert leaf['groups'][0]['box'][0]<group['box'][0]
"""
    else:
        needle="            good=g['box']is not None and g['localisation_confidence']=='HIGH'"
        insert="""            if g['box']is not None and leaf['row_box']is not None:
                b=g['box'];r=leaf['row_box']
                if b[0]<r[0]or b[1]<r[1]or b[2]>r[2]or b[3]>r[3]:raise ValueError('Group outside row')
            if j==1 and g['box']is not None and groups[0]['box']is not None and g['box'][0]<=groups[0]['box'][0]:raise ValueError('Left-to-right order')
"""
    assert needle in old;p.write_text(old.replace(needle,insert+needle),encoding='utf8',newline='\n')
t=(R/'tools/qualify_E1082_delivery.py').read_text().replace("root=io.BASE+'/qualification/delivery'", "root=io.BASE+'/qualification/delivery/v2'")
a=t.index('for i,fault in enumerate(');b=t.index('for raw,want in',a);block=t[a:b]
block=block.replace("target_role='ENGLISH'", "target_role=target_role")
block=block.replace("root+'/delivery_flow_'", "root+'/'+target_role+'_delivery_flow_'")
t=t[:a]+"for target_role in ['ENGLISH','CHARACTERY']:\n"+'\n'.join('    '+line if line else''for line in block.splitlines())+'\n'+t[b:]
create('tools/qualify_E1082_delivery_v2.py',t)
create('experiments/E1082_PREPIXEL_SCHEMA_QUALIFICATION_REFINEMENT.md','''# E1082 — Complete geometric consistency and both-target controls

Before any source capture or pixels, make the registered within-first-row and
left-to-right candidate-box constraints explicit in both observation validators.
Reject a nonnull group box outside a nonnull row box, or reversed first/next
group left edges. This verifies record geometry, not physical ownership of ink.
Original pre-geometry code is preserved. No targets, first-row/group rule,
confidence threshold, source, display budget or scientific question changes.

Delivery qualification v1 passed its owned cases and English process flows.
Because its broad bindings include observation files, preserve that edition and
run fresh nested v2 after this refinement, with process faults in BOTH target
positions as well as both worker positions. No actual data informed this change.
''')
print('E1082 pre-pixel record consistency refined and fresh both-target delivery qualification prepared; no source capture or pixels.')
