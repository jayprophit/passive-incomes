"""Original Field Station modular props. blender -b -t 2 -P game.py -- OUTPUT."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index("--")+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def material(name, rgb, metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(*rgb,1);bs.inputs["Metallic"].default_value=metal;bs.inputs["Roughness"].default_value=.5
    return m
shell=material("Sage ceramic",(.18,.39,.31));frame=material("Graphite",(.035,.065,.082),.35);accent=material("Sun amber",(.95,.55,.12));light=material("Pale shell",(.77,.84,.77));solar=material("Solar blue",(.06,.17,.31),.3);soil=material("Soil",(.16,.09,.06))
def block(name,loc,dim,mat,bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("Edge radius","BEVEL");mod.width=bevel;mod.segments=1;bpy.ops.object.modifier_apply(modifier=mod.name)
    return o
def cyl(name,loc,r,depth,mat,vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(mat);return o
def crate():
    block("Base", (0,0,.08),(1.0,.75,.16),frame);block("Cargo", (0,0,.37),(.94,.69,.48),shell);block("Lid",(0,0,.66),(1,.75,.12),light)
    for x in (-.36,.36):
        for y in (-.35,.35):block("Corner protector",(x,y,.38),(.12,.08,.57),frame)
    block("Label panel",(0,-.355,.40),(.28,.025,.15),accent,.01)
def beacon():
    cyl("Foot",(0,0,.065),.30,.13,frame);cyl("Mast",(0,0,.49),.085,.74,light)
    cyl("Housing",(0,0,.91),.20,.16,shell);cyl("Signal lens",(0,0,1.04),.14,.10,accent)
    for a in range(4):
        theta=a*math.pi/2
        block("Foot tab",(.25*math.cos(theta),.25*math.sin(theta),.06),(.13,.13,.12),frame)
def planter():
    block("Base",(0,0,.06),(.94,.68,.12),frame)
    block("Growing medium",(0,0,.23),(.86,.60,.30),soil)
    for x in (-.45,.45):block("Side",(x,0,.24),(.10,.68,.38),shell)
    for y in (-.33,.33):block("Rim",(0,y,.24),(.86,.10,.38),shell)
    for x in (-.26,0,.26):
        cyl("Stem",(x,0,.48),.025,.24,shell,8);o=block("Leaf A",(x-.06,0,.57),(.17,.08,.045),light,.008);o.rotation_euler.y=.45
        o=block("Leaf B",(x+.06,.04,.65),(.17,.08,.045),shell,.008);o.rotation_euler.y=-.55
def power():
    block("Foot",(0,0,.07),(.64,.64,.14),frame);cyl("Column",(0,0,.55),.07,.88,light)
    o=block("Panel",(0,0,1.04),(.88,.62,.08),solar);o.rotation_euler.x=.28
    for x in (-.28,0,.28):
        o=block("Panel division",(x,0,1.082),(.022,.60,.012),light,.002);o.rotation_euler.x=.28
    block("Battery",(.18,0,.32),(.24,.35,.36),shell);block("Charge indicator",(.18,-.18,.34),(.09,.02,.08),accent)
models={"cargo_crate":crate,"signal_beacon":beacon,"planting_pod":planter,"solar_station":power}
metadata={}
for name,func in models.items():
    before=set(bpy.data.objects);func();objects=sorted(set(bpy.data.objects)-before,key=lambda o:o.name)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.export_scene.gltf(filepath=str(out/f"{name}.glb"),export_format="GLB",use_selection=True)
    bpy.ops.wm.obj_export(filepath=str(out/f"{name}.obj"),export_selected_objects=True,export_materials=True)
    metadata[name]={"mesh_parts":len(objects),"vertices":sum(len(o.data.vertices) for o in objects),"triangles":sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objects),"units":"metres","up":"Z in Blender; glTF/OBJ exporter conventions"}
    # Source project is a showroom; individual exports stay at their original placement.
    for o in objects:o.location.x+=list(models).index(name)*2.0
bpy.ops.wm.save_as_mainfile(filepath=str(out/"field-station.blend"),compress=True)
(out/"models.json").write_text(json.dumps(metadata,indent=2)+"\n")
# Re-open actual exports in a new empty scene one by one to catch native import errors.
for name in models:
    for ext in ("glb","obj"):
        bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
        if ext=="glb":bpy.ops.import_scene.gltf(filepath=str(out/f"{name}.{ext}"))
        else:bpy.ops.wm.obj_import(filepath=str(out/f"{name}.{ext}"))
        meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
        assert meshes and all(len(o.data.vertices)>0 and len(o.data.polygons)>0 for o in meshes)
        print("PASS native import",name,ext,len(meshes))
