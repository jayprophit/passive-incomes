"""Original rigid articulated robot characters; Blender 4.3.2; no external art."""
import bpy,sys,json,math,struct
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index("--")+1]).resolve();out.mkdir(parents=True,exist_ok=True)

def reset():
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    for action in list(bpy.data.actions):
        if action.users==0:bpy.data.actions.remove(action)

def mat(name,color,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Metallic"].default_value=metal;bs.inputs["Roughness"].default_value=.52
    return m

def pivot(name,pos,parent=None):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.empty_display_type='PLAIN_AXES';o.parent=parent;o.location=pos
    return o

def box(name,pos,dim,m,parent,bevel=.035):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.parent=parent;o.location=pos;o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new("Edge ease","BEVEL");b.width=bevel;b.segments=1
        bpy.ops.object.modifier_apply(modifier=b.name)
    return o

def sphere(name,pos,scale,m,parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8);o=bpy.context.object;o.name=name;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.parent=parent;o.location=pos;o.data.materials.append(m);return o

def combine_scan(path):
    # Merge simultaneous rigid-object animation channels into one portable scan clip.
    raw=path.read_bytes()
    magic,version,total=struct.unpack_from("<4sII",raw)
    assert (magic,version,total)==(b"glTF",2,len(raw))
    n,typ=struct.unpack_from("<I4s",raw,12)
    assert typ==b"JSON"
    doc=json.loads(raw[20:20+n]);tail=raw[20+n:]
    clips=doc["animations"]
    if len(clips)>1:
        combined={"name":"Scan","channels":[],"samplers":[]}
        for clip in clips:
            offset=len(combined["samplers"])
            for channel in clip["channels"]:
                combined["channels"].append({**channel,"sampler":channel["sampler"]+offset})
            combined["samplers"].extend(clip["samplers"])
        doc["animations"]=[combined]
    else:
        doc["animations"][0]["name"]="Scan"
    assert len(doc["animations"])==1 and len(doc["animations"][0]["channels"])>=3
    encoded=json.dumps(doc,separators=(",",":")).encode()
    encoded+=b" "*((-len(encoded))%4)
    path.write_bytes(struct.pack("<4sII",b"glTF",2,20+len(encoded)+len(tail))+struct.pack("<I4s",len(encoded),b"JSON")+encoded+tail)

def create(key,body_color,accent_color,wide):
    reset()
    shell=mat(key+" ceramic",body_color,.1);accent=mat(key+" accents",accent_color,.2);dark=mat(key+" joints",(.06,.085,.10),.3);glow=mat(key+" optics",(.36,.82,.82))
    root=pivot("RobotRoot",(0,0,0))
    torso=pivot("Torso",(0,0,.73),root)
    w=.66 if wide else .52
    box("Body",(0,0,0),(w,.40,.48),shell,torso)
    box("Front panel",(0,-.208,.04),(w*.68,.035,.23),dark,torso,.012)
    for i in range(3):box("Status lamp "+str(i),((i-1)*.08,-.231,.08),(.04,.025,.035),accent,torso,.006)
    head=pivot("HeadYaw",(0,0,.37),torso)
    box("Head",(0,0,.15),(w*.84,.37,.30),shell,head)
    box("Visor",(0,-.197,.165),(w*.7,.035,.14),dark,head,.02)
    for s in (-1,1):
        sphere("Optic",((s*.11),-.224,.16),(.047,.035,.047),glow,head)
    box("Antenna",(0,.03,.39),(.04,.04,.16),accent,head,.008)
    sphere("Antenna cap",(0,.03,.485),(.05,.05,.05),accent,head)
    for s,side in [(-1,"L"),(1,"R")]:
        shoulder=pivot("Shoulder_"+side,(s*(w/2+.09),0,.13),torso)
        sphere("Shoulder hub",(0,0,0),(.12,.12,.12),dark,shoulder)
        box("Arm_"+side,(0,0,-.17),(.15,.18,.33),accent,shoulder)
        box("Gripper_"+side,(0,-.02,-.35),(.20,.18,.12),dark,shoulder)
        leg=pivot("Hip_"+side,(s*w*.30,0,-.28),torso)
        box("Leg_"+side,(0,0,-.17),(.15,.17,.32),dark,leg)
        box("Foot_"+side,(0,-.07,-.37),(.24,.30,.12),shell,leg)
    # Authored 48-frame scan animation on articulated parent pivots; not a skin/skeleton.
    scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=49;scene.render.fps=24
    for frame,z,a in ((1,0,0),(13,-.40,.18),(25,.40,-.18),(37,-.20,.13),(49,0,0)):
        head.rotation_euler.z=z;head.keyframe_insert(data_path="rotation_euler",frame=frame)
        for side,sgn in [("L",-1),("R",1)]:
            shoulder=bpy.data.objects["Shoulder_"+side];shoulder.rotation_euler.y=sgn*a
            shoulder.keyframe_insert(data_path="rotation_euler",frame=frame)
    # Combine named tracks into one animation through glTF scene animation mode.
    scene.frame_set(1)
    path=out/(key+".glb")
    bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_animations=True,export_animation_mode="SCENE",export_frame_range=True)
    combine_scan(path)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(key+".blend")))
    meshes=sum(o.type=="MESH" for o in scene.objects)
    nodes=sum(o.type=="EMPTY" for o in scene.objects)
    # Native editable binary + actual GLB import check.
    reset();bpy.ops.import_scene.gltf(filepath=str(path))
    loaded=sum(o.type=="MESH" for o in scene.objects)
    animated=[o.name for o in scene.objects if o.animation_data and (o.animation_data.action or len(o.animation_data.nla_tracks))]
    assert loaded==meshes and len(animated)>=3,(key,meshes,loaded,animated)
    print("CHARACTER_NATIVE",key,loaded,len(animated))
    return {"meshes":meshes,"articulated_pivots":nodes,"animated_objects":len(animated),"frames":[1,49],"fps":24,"clip":"Scan","rig":"rigid parented pivots, not skinned","native_glb_reimport":True}

records={}
records["moss-scout"]=create("Moss Scout",(.24,.45,.33),(.77,.62,.24),False)
# Keep stable filenames with spaces removed below.
records["dune-courier"]=create("Dune Courier",(.68,.43,.26),(.17,.42,.48),True)
for old,new in (("Moss Scout","moss-scout"),("Dune Courier","dune-courier")):
    for ext in (".blend",".glb"):
        (out/(old+ext)).rename(out/(new+ext))
(out/"characters.json").write_text(json.dumps(records,indent=2)+"\n")
