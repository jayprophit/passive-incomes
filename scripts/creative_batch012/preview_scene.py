import bpy
from mathutils import Vector
scene=bpy.context.scene
bpy.ops.object.camera_add(location=(9,-8,6));cam=bpy.context.object
cam.rotation_euler=(Vector((3,0,.45))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=8.7;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=False;scene.cycles.device='CPU'
scene.world.color=(.25,.25,.25)
bpy.ops.object.light_add(type='AREA',location=(2,-5,6));bpy.context.object.data.energy=1400;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=6;bpy.context.object.rotation_euler=(Vector((3,0,.4))-bpy.context.object.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(5,3,5));bpy.context.object.data.energy=1000;bpy.context.object.data.size=5;bpy.context.object.rotation_euler=(Vector((3,0,.4))-bpy.context.object.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=900;scene.render.resolution_y=500;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath='//field-preview.png';bpy.ops.render.render(write_still=True)
