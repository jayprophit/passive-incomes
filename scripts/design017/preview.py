"""Render original robot previews from editable assets; Blender 4.3."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
folder=Path(sys.argv[sys.argv.index("--")+1]).resolve()
for key in ("moss-scout","dune-courier"):
    bpy.ops.wm.open_mainfile(filepath=str(folder/(key+".blend")))
    scene=bpy.context.scene;scene.frame_set(13)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015))
    floor=bpy.context.object;mat=bpy.data.materials.new("Preview floor");mat.diffuse_color=(.16,.20,.19,1);floor.data.materials.append(mat)
    target=Vector((0,0,.75))
    bpy.ops.object.camera_add(location=(2.8,-4.4,2.4))
    camera=bpy.context.object;camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.type="ORTHO";camera.data.ortho_scale=1.95;scene.camera=camera
    for position,energy,size in [((2,-3,4),450,4),((-3,-1,3),300,3),((1,3,4),500,3)]:
        bpy.ops.object.light_add(type="AREA",location=position)
        light=bpy.context.object;light.data.energy=energy;light.data.shape="DISK";light.data.size=size;light.rotation_euler=(target-light.location).to_track_quat("-Z","Y").to_euler()
    scene.world.color=(.3,.3,.3);scene.render.engine="CYCLES";scene.cycles.samples=48;scene.cycles.use_denoising=False
    scene.render.resolution_x=480;scene.render.resolution_y=480;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG";scene.render.filepath=str(folder/(key+"-preview.png"))
    bpy.ops.render.render(write_still=True)
