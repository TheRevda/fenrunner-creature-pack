"""Run with Blender 4.5 LTS --background --python Scripts/build_creature.py.

Original procedural model, FK deform rig, palettes and in-place animation.
No downloaded meshes, textures, motion capture or game assets are used.
"""
import bpy
import json
import math
from pathlib import Path
from mathutils import Vector, Quaternion

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'SourceAssets'
EXPORT = ROOT / 'Exports'
SOURCE.mkdir(exist_ok=True, parents=True)
EXPORT.mkdir(exist_ok=True, parents=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = .01
scene.render.fps = 24

COLORS = {
    'Marsh': [(0.035,.28,.26,1),(.68,.73,.48,1),(.025,.09,.13,1),(.85,.43,.12,1),(.95,.76,.24,1),(.008,.014,.018,1),(.3,.35,.30,1)],
    'Sunset': [(.55,.13,.075,1),(.88,.67,.40,1),(.20,.075,.23,1),(.64,.30,.43,1),(.95,.78,.30,1),(.008,.014,.018,1),(.36,.22,.20,1)],
}
SLOTS = ['Body','Belly','Markings','Fins','Eye','Pupil','Claw']
palettes = {}
for palette, colors in COLORS.items():
    materials=[]
    for slot, color in zip(SLOTS, colors):
        mat=bpy.data.materials.new(f'M_{palette}_{slot}')
        mat.diffuse_color=color
        mat.use_nodes=True
        shader=mat.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=color
        shader.inputs['Roughness'].default_value=.65
        materials.append(mat)
    palettes[palette]=materials

arm_data=bpy.data.armatures.new('Fenrunner_Skeleton')
rig=bpy.data.objects.new('Fenrunner_Rig',arm_data)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bones = [
    ('root',(0,0,0),(0,0,20),None),
    ('pelvis',(-60,0,80),(-20,0,85),'root'),
    ('spine',(-20,0,85),(35,0,90),'pelvis'),
    ('chest',(35,0,90),(72,0,100),'spine'),
    ('neck',(72,0,100),(99,0,109),'chest'),
    ('head',(99,0,109),(145,0,104),'neck'),
    ('jaw',(111,0,95),(158,0,89),'head'),
    ('tail_01',(-85,0,78),(-130,0,70),'pelvis'),
    ('tail_02',(-130,0,70),(-172,0,77),'tail_01'),
    ('tail_03',(-172,0,77),(-215,0,90),'tail_02'),
]
leg_points={}
for side, sign in [('L',1),('R',-1)]:
    for limb, points, parent in [
        ('front',[(50,sign*27,84),(58,sign*31,44),(64,sign*32,10),(86,sign*32,7)],'chest'),
        ('hind',[(-62,sign*26,80),(-82,sign*31,43),(-62,sign*33,10),(-37,sign*33,7)],'pelvis'),
    ]:
        leg_points[f'{limb}_{side}']=points
        upper=f'{limb}_upper_{side}'; lower=f'{limb}_lower_{side}'; foot=f'{limb}_foot_{side}'
        bones.extend([(upper,points[0],points[1],parent),(lower,points[1],points[2],upper),(foot,points[2],points[3],lower)])
for name, head, tail, parent in bones:
    bone=arm_data.edit_bones.new(name)
    bone.head=head; bone.tail=tail
    if parent: bone.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True

parts=[]
def mesh_object(name, vertices, faces, weights, face_slots):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces); mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    for material in palettes['Marsh']: mesh.materials.append(material)
    for face, slot in zip(mesh.polygons,face_slots): face.material_index=slot; face.use_smooth=True
    groups={name:obj.vertex_groups.new(name=name) for name,_,_,_ in bones}
    for index, assignment in enumerate(weights):
        for name, weight in assignment.items():
            if weight>0: groups[name].add([index],weight,'REPLACE')
    parts.append(obj)
    return obj

def loft(name, rings, count=12, slots=None):
    # ring: center, radius_y, radius_z, bone-weight dictionary
    vertices=[]; weights=[]; faces=[]; face_slots=[]
    for center, ry, rz, assignment in rings:
        for j in range(count):
            angle=2*math.pi*j/count
            vertices.append((center[0],center[1]+math.cos(angle)*ry,center[2]+math.sin(angle)*rz))
            weights.append(assignment)
    faces.append(tuple(reversed(range(count)))); face_slots.append(0)
    for i in range(len(rings)-1):
        for j in range(count):
            faces.append((i*count+j,i*count+(j+1)%count,(i+1)*count+(j+1)%count,(i+1)*count+j))
            face_slots.append(slots(i,j,count) if slots else 0)
    faces.append(tuple((len(rings)-1)*count+j for j in range(count))); face_slots.append(0)
    return mesh_object(name,vertices,faces,weights,face_slots)

body=loft('Fenrunner_Body',[
    ((-97,0,79),7,9,{'pelvis':1}),((-82,0,83),25,26,{'pelvis':1}),
    ((-50,0,87),34,32,{'pelvis':.75,'spine':.25}),((-12,0,89),37,33,{'pelvis':.15,'spine':.85}),
    ((28,0,91),34,34,{'spine':.65,'chest':.35}),((58,0,94),28,29,{'chest':1}),
    ((79,0,101),19,22,{'chest':.45,'neck':.55}),((96,0,108),15,17,{'neck':1}),
],16,lambda i,j,n:1 if math.sin((j+.5)*2*math.pi/n)<-.25 else 2 if j in (1,6) and i in (1,3,5) else 0)
loft('Fenrunner_Head',[
    ((86,0,111),13,13,{'head':1}),((105,0,114),24,22,{'head':1}),
    ((129,0,111),27,18,{'head':1}),((153,0,103),24,11,{'head':1}),((163,0,100),12,6,{'head':1}),
],12,lambda i,j,n:2 if i==3 else 0)
loft('Fenrunner_Jaw',[
    ((108,0,94),15,5,{'jaw':1}),((135,0,91),24,5,{'jaw':1}),((159,0,91),17,4,{'jaw':1}),
],10,lambda i,j,n:1)
loft('Fenrunner_Tail',[
    ((-88,0,78),15,16,{'pelvis':.35,'tail_01':.65}),((-112,0,72),12,12,{'tail_01':1}),
    ((-135,2,71),9,10,{'tail_01':.4,'tail_02':.6}),((-158,4,74),6,8,{'tail_02':1}),
    ((-183,7,82),4,7,{'tail_02':.3,'tail_03':.7}),((-215,10,91),.6,1,{'tail_03':1}),
],10,lambda i,j,n:2 if j<3 else 0)

def limb_tube(name, points, assignments):
    vertices=[]; weights=[]; faces=[]
    radii=[(12,12),(9,9),(6,6),(13,4)]
    for center,(ry,rz),assignment in zip(points,radii,assignments):
        # Limb cross sections remain horizontal; knee deformation is blended.
        for j in range(8):
            a=2*math.pi*j/8
            vertices.append((center[0]+math.sin(a)*rz,center[1]+math.cos(a)*ry,center[2]))
            weights.append(assignment)
    faces.append(tuple(reversed(range(8))))
    for i in range(3):
        for j in range(8): faces.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j))
    faces.append(tuple(24+j for j in range(8)))
    mesh_object(name,vertices,faces,weights,[0 if i<17 else 2 for i in range(len(faces))])

for name,points in leg_points.items():
    limb,side=name.split('_'); upper=f'{limb}_upper_{side}'; lower=f'{limb}_lower_{side}'; foot=f'{limb}_foot_{side}'
    limb_tube(name,points,[{upper:1},{upper:.5,lower:.5},{lower:.65,foot:.35},{foot:1}])

def ellipsoid(name, location, scale, bone, slot, segments=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=location)
    obj=bpy.context.object; obj.name=name; obj.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    # Bake location into vertices so all joined geometry shares the rig origin.
    bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
    for material in palettes['Marsh']: obj.data.materials.append(material)
    for poly in obj.data.polygons: poly.material_index=slot; poly.use_smooth=True
    obj.vertex_groups.new(name=bone).add(list(range(len(obj.data.vertices))),1,'REPLACE')
    parts.append(obj)
for side,sign in [('L',1),('R',-1)]:
    ellipsoid('Eye_'+side,(121,sign*25,122),(8,4,7),'head',4)
    ellipsoid('Pupil_'+side,(123,sign*28,122),(3,1.2,4),'head',5)
    ellipsoid('Nostril_'+side,(151,sign*17,108),(3,2,2),'head',5)
    for limb,xx in [('front',79),('hind',-45)]:
        for yy in [-7,0,7]:
            ellipsoid(f'Claw_{limb}_{side}_{yy}',(xx+8,sign*32+yy,7),(6,2,2),f'{limb}_foot_{side}',6,8,4)
for index,x in enumerate([-76,-52,-26,1,27,51]):
    z=114 if x<0 else 123
    bone='pelvis' if x<-40 else 'spine' if x<30 else 'chest'
    verts=[(x-10,-3,z),(x+10,-3,z),(x+3,0,z+23),(x-10,3,z),(x+10,3,z)]
    mesh_object('ReedFin_'+str(index),verts,[(0,1,2),(3,2,4),(0,2,3),(1,4,2),(0,3,4,1)],[{bone:1}]*5,[3]*5)

bpy.ops.object.select_all(action='DESELECT')
for obj in parts: obj.select_set(True)
bpy.context.view_layer.objects.active=body
bpy.ops.object.join()
mesh=bpy.context.object; mesh.name='SK_Fenrunner'
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.02)
bpy.ops.object.mode_set(mode='OBJECT')
modifier=mesh.modifiers.new('Fenrunner_Deform','ARMATURE'); modifier.object=rig
mesh.parent=rig
mesh['design']='Original stylized marsh quadruped; procedural source, no external assets'
rig['rig_type']='FK deform skeleton; no IK or retargeting claims'

def rotate(bone,axis,degrees):
    pose=rig.pose.bones[bone]
    pose.rotation_mode='QUATERNION'
    local=rig.data.bones[bone].matrix_local.to_3x3().inverted() @ Vector(axis)
    pose.rotation_quaternion=Quaternion(local,math.radians(degrees))

clips={'Idle':(48,0),'Walk':(24,25),'Run':(16,40),'Bite':(18,0)}
actions={}
for clip,(duration,swing) in clips.items():
    action=bpy.data.actions.new('A_Fenrunner_'+clip)
    rig.animation_data_create(); rig.animation_data.action=action
    action.use_fake_user=True
    for frame in range(1,duration+2):
        phase=(frame-1)/duration*2*math.pi
        for pose in rig.pose.bones:
            pose.location=(0,0,0); pose.rotation_mode='QUATERNION'; pose.rotation_quaternion=(1,0,0,0)
        if clip in ('Walk','Run'):
            for limb,side,offset in [('front','L',0),('hind','R',0 if clip=='Run' else .5),('front','R',math.pi),('hind','L',math.pi if clip=='Run' else math.pi+.5)]:
                angle=math.sin(phase+offset)*swing
                flex=max(0,math.cos(phase+offset))*swing*.85
                rotate(f'{limb}_upper_{side}',(0,1,0),angle)
                rotate(f'{limb}_lower_{side}',(0,1,0),-flex if limb=='front' else flex)
                rotate(f'{limb}_foot_{side}',(0,1,0),-angle*.45)
            bob=(1-math.cos(phase*2))*(1 if clip=='Walk' else 2.4)
            rig.pose.bones['root'].location=rig.data.bones['root'].matrix_local.to_3x3().inverted() @ Vector((0,0,bob))
            rotate('chest',(0,1,0),math.sin(phase*2)*2)
        elif clip=='Idle':
            rotate('chest',(0,1,0),math.sin(phase)*1.8)
            rotate('head',(0,0,1),math.sin(phase)*2)
        else:
            t=(frame-1)/duration
            open_amount=max(0,math.sin(math.pi*min(1,t/.65)))
            rotate('jaw',(0,1,0),38*open_amount)
            rotate('head',(0,1,0),-13*math.sin(t*2*math.pi))
            rotate('chest',(0,1,0),-6*math.sin(t*2*math.pi))
        for index in range(1,4): rotate(f'tail_0{index}',(0,0,1),math.sin(phase-index*.45)*(3 if clip=='Idle' else 7))
        for pose in rig.pose.bones:
            pose.keyframe_insert('location',frame=frame,group=pose.name)
            pose.keyframe_insert('rotation_quaternion',frame=frame,group=pose.name)
    actions[clip]=action

def export(path,animation):
    bpy.ops.object.select_all(action='DESELECT'); mesh.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'ARMATURE','MESH'},
        add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE',use_mesh_modifiers=True,
        bake_anim=animation,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
        bake_anim_simplify_factor=0,bake_anim_step=1,armature_nodetype='NULL',path_mode='AUTO')

rig.animation_data.action=None
for pose in rig.pose.bones: pose.location=(0,0,0); pose.rotation_quaternion=(1,0,0,0)
scene.frame_set(1)
export(EXPORT/'SK_Fenrunner.fbx',False)
for clip,(duration,_) in clips.items():
    rig.animation_data.action=actions[clip]; scene.frame_start=1; scene.frame_end=duration+1; scene.frame_set(1)
    export(EXPORT/f'A_Fenrunner_{clip}.fbx',True)
rig.animation_data.action=actions['Idle']; scene.frame_start=1; scene.frame_end=49; scene.frame_set(1)
bpy.context.view_layer.objects.active=mesh
# Store both palettes in the editable source through named material datablocks.
for mats in palettes.values():
    for mat in mats: mat.use_fake_user=True
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'Fenrunner.blend'))
triangles=sum(len(poly.vertices)-2 for poly in mesh.data.polygons)
weight_errors=[]
for vertex in mesh.data.vertices:
    total=sum(group.weight for group in vertex.groups)
    if abs(total-1)>.001: weight_errors.append(vertex.index)
report={'name':'Fenrunner','blender_version':bpy.app.version_string,'unit':'centimeters',
    'vertices':len(mesh.data.vertices),'triangles':triangles,'uv_channels':len(mesh.data.uv_layers),'bones':[b.name for b in rig.data.bones],
    'material_slots':SLOTS,'palettes':COLORS,'animations':{name:{'fps':24,'frames':duration,'seconds':duration/24,'in_place':True,'loop':name!='Bite'} for name,(duration,_) in clips.items()},
    'unweighted_or_unnormalized_vertices':weight_errors,'external_assets':[]}
(EXPORT/'asset-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
if weight_errors: raise RuntimeError('Invalid skin weights')
print(f'FENRUNNER_ASSETS_READY vertices={len(mesh.data.vertices)} triangles={triangles} bones={len(rig.data.bones)}')
