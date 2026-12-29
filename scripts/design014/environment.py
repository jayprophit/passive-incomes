"""Original modular rain-court environment. Blender 4.3.2; no external assets."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index("--")+1]);out.mkdir(parents=True,exist_ok=True)
def reset():
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
reset()
def mat(name,colour,rough=.7,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*colour,1);m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(*colour,1);bs.inputs["Roughness"].default_value=rough;bs.inputs["Metallic"].default_value=metal;return m
stone=mat("Warm slate",(.23,.28,.28));trim=mat("Dark frame",(.075,.115,.13),.5,.4);sage=mat("Weathered green",(.19,.36,.27));ochre=mat("Sandstone",(.56,.37,.17));leaf=mat("Plant green",(.24,.42,.16));soil=mat("Potting soil",(.14,.075,.045));light=mat("Cool lime plaster",(.69,.72,.58))
def box(name,pos,dims,material,bevel=.018):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material)
    if bevel:
        m=o.modifiers.new("Edge easing","BEVEL");m.width=bevel;m.segments=1;bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def cylinder(name,pos,r,h,material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=h,location=pos);o=bpy.context.object;o.name=name;o.data.materials.append(material);return o
def tile():
    box("Tile",(0,0,.09),(1.98,1.98,.18),stone)
    for x in (-.63,.63):box("Drain strip",(x,0,.188),(.025,1.82,.014),trim,.001)
def wall():
    for x in (-.92,.92):box("Post",(x,0,1.25),(.16,.18,2.5),trim)
    box("Lower panel",(0,0,.47),(1.84,.13,.82),sage);box("Header",(0,0,2.36),(1.82,.18,.18),trim)
    for j in range(7):box("Louvre",(0,0,1.03+j*.18),(1.7,.18,.075),light,.008)
def shade():
    for x in (-.9,.9):box("Column",(x,0,1.3),(.13,.15,2.6),trim)
    box("Roof beam",(0,0,2.63),(2.1,.18,.18),ochre)
    for i in range(7):box("Roof fin",(-.9+i*.3,0,2.78),(.10,2.0,.10),sage,.01)
def bed():
    box("Bed base",(0,0,.07),(1.5,.9,.14),trim)
    box("Soil fill",(0,0,.24),(1.32,.73,.21),soil)
    for x in (-.70,.70):box("Bed side",(x,0,.24),(.10,.9,.34),ochre)
    for y in (-.4,.4):box("Bed rim",(0,y,.24),(1.3,.10,.34),ochre)
    for x in (-.42,0,.42):
        cylinder("Stem",(x,0,.49),.025,.30,leaf)
        for k in (-1,1):
            o=box("Leaf",(x+k*.09,.04,.58),(.23,.10,.04),leaf,.008);o.rotation_euler.y=-k*.5
def tank():
    cylinder("Tank foot",(0,0,.06),.42,.12,trim);cylinder("Reservoir",(0,0,.7),.37,1.16,sage)
    for z in (.25,.57,.9,1.24):cylinder("Band",(0,0,z),.39,.05,trim)
    cylinder("Cap",(0,0,1.32),.28,.1,light);box("Valve mockup",(0,-.42,.30),(.16,.2,.10),ochre)
def bench():
    for x in (-.60,.60):box("Bench legs",(x,0,.24),(.12,.42,.48),trim)
    for y in (-.15,0,.15):box("Seat",(0,y,.50),(1.45,.13,.10),ochre)
modules={"tile":tile,"louvre_wall":wall,"shade_frame":shade,"garden_bed":bed,"rain_tank":tank,"bench":bench}
def construct(name,loc=(0,0,0),yaw=0):
    before=set(bpy.data.objects);modules[name]();objects=list(set(bpy.data.objects)-before)
    for o in objects:
        x,y,z=o.location;cs,sn=math.cos(yaw),math.sin(yaw)
        o.location=(x*cs-y*sn+loc[0],x*sn+y*cs+loc[1],z+loc[2]);o.rotation_euler.z+=yaw
    return objects
def export(path):bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB")
recs={}
for name in modules:
    reset();objs=construct(name);export(out/f"{name}.glb")
    recs[name]={"mesh_parts":len(objs),"triangles":sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs),"unit":"metre"}
reset()
for x in (-2,0,2):
    for y in (-2,0,2):construct("tile",(x,y,0))
for x in (-2,0,2):construct("louvre_wall",(x,2.9,.18))
for x in (-2,0,2):construct("shade_frame",(x,0,.18))
construct("garden_bed",(-2,-1.7,.18));construct("garden_bed",(2,-1.7,.18))
construct("rain_tank",(2.25,2,.18));construct("bench",(-2,1.8,.18))
export(out/"rain-court.glb")
bpy.ops.wm.save_as_mainfile(filepath=str(out/"rain-court.blend"),compress=True)
recs["rain-court"]={"mesh_parts":sum(o.type=="MESH" for o in bpy.context.scene.objects),"unit":"metre"}
(out/"modules.json").write_text(json.dumps(recs,indent=2)+"\n")
# Actual preview in a disposable scene; no camera/light data in interchange asset.
scene=bpy.context.scene;bpy.ops.object.camera_add(location=(9,-12,9));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=11;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=30;scene.cycles.use_denoising=False;scene.cycles.device='CPU';scene.world.color=(.25,.25,.25)
for loc,energy,size in [((1,-6,8),1800,6),((-4,4,6),1500,5)]:
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=energy;o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=900;scene.render.resolution_y=600;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/"rain-court-preview.png");bpy.ops.render.render(write_still=True)
for key,rec in recs.items():
    reset();bpy.ops.import_scene.gltf(filepath=str(out/(key+".glb")))
    actual=sum(o.type=="MESH" for o in bpy.context.scene.objects)
    assert actual==rec["mesh_parts"],(key,actual,rec)
    print("ENVIRONMENT_NATIVE_IMPORT",key,actual)
