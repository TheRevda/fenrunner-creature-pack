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
    bone.head=(head[0],head[1],head[2]*.82); bone.tail=(tail[0],tail[1],tail[2]*.82)
    if name.startswith(('front_','hind_')): bone.head.y*=1.45; bone.tail.y*=1.45
    if parent: bone.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True

exec(compile((ROOT/'Scripts'/'anatomy.py').read_text(),str(ROOT/'Scripts'/'anatomy.py'),'exec'))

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

exec(compile((ROOT/'Scripts/gait.py').read_text(),str(ROOT/'Scripts/gait.py'),'exec'))
clips={'Idle':(48,0),'Walk':(12,0),'Run':(12,0),'Bite':(18,0)}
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
            locomotion_pose(clip,frame,duration)
        elif clip=='Idle':
            rotate('chest',(0,1,0),math.sin(phase)*1.8)
            rotate('head',(0,0,1),math.sin(phase)*2)
        else:
            seconds=(frame-1)/24
            if seconds<.12: opening=smoothstep(seconds/.12)
            elif seconds<.25: opening=1-smoothstep((seconds-.12)/.13)
            else: opening=0
            thrust=smoothstep(min(1,seconds/.25)) if seconds<.25 else 1-smoothstep(min(1,(seconds-.25)/.5))
            rotate('jaw',(0,1,0),32*opening)
            rotate('head',(0,1,0),-12*thrust)
            rotate('chest',(0,1,0),-4*thrust)
            bpy.context.view_layer.update()
            for limb,side in [('front','L'),('front','R'),('hind','L'),('hind','R')]:
                solve_leg(limb,side,rig.data.bones[f'{limb}_foot_{side}'].head_local.copy(),0)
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
    'unweighted_or_unnormalized_vertices':weight_errors,'external_assets':[],'textures':{'resolution':2048,'maps':['Albedo','Normal','Roughness'],'authorship':'original deterministic periodic skin synthesis'}}
(EXPORT/'gait-contact.json').write_text(json.dumps({'walk_speed':160,'run_speed':360,'stance_samples':len(gait_samples),'max_height_error':max(x['height_error'] for x in gait_samples),'max_target_error':max(x['target_error'] for x in gait_samples),'samples':gait_samples},indent=2)+'\n')
(EXPORT/'asset-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
if weight_errors: raise RuntimeError('Invalid skin weights')
print(f'FENRUNNER_ASSETS_READY vertices={len(mesh.data.vertices)} triangles={triangles} bones={len(rig.data.bones)}')
