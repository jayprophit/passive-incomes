"""Re-open all coloured GLBs in Blender, check world dimensions, render the scene."""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector

folder=Path(sys.argv[sys.argv.index("--")+1]).resolve()
dimensions=json.loads((folder/"dimensions.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("Sky")
scene.world.color=(.48,.52,.58)
results={}
for name,(x,y) in zip(dimensions,[(-3.8,1.2),(1.8,2.3),(2.3,-2.1),(-2.9,-3.7)]):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=str(folder/(name+".glb")))
    selected=list(bpy.context.selected_objects)
    meshes=[o for o in selected if o.type=="MESH"]
    assert len(meshes)==dimensions[name]["coloured_parts"],name
    verts=[obj.matrix_world@Vector(c) for obj in meshes for c in obj.bound_box]
    lengths=[1000*(max(v[i] for v in verts)-min(v[i] for v in verts)) for i in range(3)]
    assert all(abs(a-b)<.1 for a,b in zip(lengths,dimensions[name]["bounds_mm"])),(name,lengths)
    results[name]={"imported_meshes":len(meshes),"blender_world_mm":[round(i,4) for i in lengths]}
    for o in selected:
        if o.parent is None:
            o.scale*=100
            o.location=Vector((x,y,0))
    for o in meshes:
        for mat in o.data.materials:
            if mat and mat.use_nodes:
                for node in mat.node_tree.nodes:
                    if node.type=="BSDF_PRINCIPLED":
                        node.inputs["Metallic"].default_value=.13
                        node.inputs["Roughness"].default_value=.37
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02))
plane=bpy.context.object
mat=bpy.data.materials.new("Sea glass");mat.diffuse_color=(.19,.37,.36,1);plane.data.materials.append(mat)
target=Vector((-.35,0,3.15))
bpy.ops.object.camera_add(location=(8,-18,14))
camera=bpy.context.object;camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
camera.data.type="ORTHO";camera.data.ortho_scale=17.7;scene.camera=camera
for pos,energy,size,color in [((-7,-8,13),2350,8,(1,.88,.73)),((5,5,12),2050,7,(.79,.9,1)),((8,-9,7),680,6,(.78,.88,1))]:
    bpy.ops.object.light_add(type="AREA",location=pos)
    light=bpy.context.object;light.data.energy=energy;light.data.shape="DISK";light.data.size=size;light.data.color=color
    light.rotation_euler=(target-light.location).to_track_quat("-Z","Y").to_euler()
scene.render.engine="CYCLES";scene.cycles.samples=22;scene.cycles.use_denoising=False
scene.render.resolution_x=1152;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=92
scene.render.filepath=str(folder/"Harbour-models.jpg")
bpy.ops.render.render(write_still=True)
(folder/"blender-import.json").write_text(json.dumps(results,indent=2)+"\n")
