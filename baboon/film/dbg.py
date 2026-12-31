from loco import *
reset(); e=engine(); 
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    for p in o.data.polygons:
        if p.area>.5: c=p.center; print(o.name, o.parent==e.b, [round(x,2) for x in c], round(p.area,2), o.data.materials[p.material_index].name[:22], len(p.vertices), [round(x,2) for x in p.normal])
