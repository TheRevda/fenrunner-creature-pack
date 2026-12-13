"""Blender round-trip verification of the exported files, independent of source scene."""
import bpy
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
report={'tool':'Blender '+bpy.app.version_string,'clips':{},'failures':[]}
gait=json.loads((root/'Exports/gait-contact.json').read_text())
def check(value,message):
    if not value: report['failures'].append(message)

for name in ['Mesh','Idle','Walk','Run','Bite']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    filename='SK_Fenrunner.fbx' if name=='Mesh' else f'A_Fenrunner_{name}.fbx'
    bpy.ops.import_scene.fbx(filepath=str(root/'Exports'/filename),use_anim=True)
    rigs=[obj for obj in bpy.context.scene.objects if obj.type=='ARMATURE']
    meshes=[obj for obj in bpy.context.scene.objects if obj.type=='MESH']
    check(len(rigs)==1,name+': expected one armature')
    if not rigs: continue
    rig=rigs[0]
    check(len(rig.data.bones)==22,name+': expected 22 deform bones')
    if name=='Mesh':
        check(len(meshes)==1,'mesh: expected one joined mesh')
        if meshes:
            mesh=meshes[0]
            triangles=sum(len(poly.vertices)-2 for poly in mesh.data.polygons)
            check(triangles==json.loads((root/'Exports/asset-manifest.json').read_text())['triangles'],'mesh: triangle count changed during export')
            check(len(mesh.data.uv_layers)==1,'mesh: UV channel lost during export')
            bad=sum(abs(sum(g.weight for g in v.groups)-1)>.001 for v in mesh.data.vertices)
            check(bad==0,'mesh: skin weights missing or unnormalized after export')
            report['mesh']={'triangles':triangles,'vertices':len(mesh.data.vertices),'bones':len(rig.data.bones),'uv_channels':len(mesh.data.uv_layers),'invalid_weights':bad}
        continue
    action=rig.animation_data.action if rig.animation_data else None
    check(action is not None,name+': no imported animation action')
    if action is None: continue
    start,end=map(round,action.frame_range)
    def pose(frame):
        bpy.context.scene.frame_set(frame)
        return [value for bone in rig.pose.bones for row in bone.matrix for value in row]
    first=pose(start); middle=pose(round((start+end)/2)); last=pose(end)
    delta=max(abs(a-b) for a,b in zip(first,middle))
    error=max(abs(a-b) for a,b in zip(first,last))
    check(delta>1e-4,name+': no actual pose motion after FBX round-trip')
    if name!='Bite': check(error<.002,name+': looping pose does not close')
    root_xy=[]
    for frame in range(start,end+1):
        bpy.context.scene.frame_set(frame)
        root_xy.append(tuple((rig.matrix_world @ rig.pose.bones['root'].matrix.translation)[:2]))
    drift=max(abs(p[i]-root_xy[0][i]) for p in root_xy for i in (0,1))
    check(drift<.001,name+': horizontal root motion found in in-place clip')
    report['clips'][name]={'start':start,'end':end,'pose_delta':delta,'loop_pose_error':error,'horizontal_root_drift':drift}
    if name in ('Walk','Run'):
        errors=[]
        for sample in gait['samples']:
            if sample['clip']!=name: continue
            limb,side=sample['limb'].split('_')
            bone=rig.data.bones[f'{limb}_foot_{side}']
            plane=(rig.matrix_world @ bone.head_local).z
            bpy.context.scene.frame_set(start+sample['frame']-1)
            actual=(rig.matrix_world @ rig.pose.bones[bone.name].matrix.translation).z
            errors.append(abs(actual-plane)*100)
        report['clips'][name]['stance_height_error']=max(errors)
        check(max(errors)<.01,name+': planted feet changed height after export')
(root/'Exports'/'fbx-roundtrip.json').write_text(json.dumps(report,indent=2)+'\n')
if report['failures']: raise RuntimeError('; '.join(report['failures']))
print('FENRUNNER_FBX_ROUNDTRIP_PASS mesh, weights, UVs, four moving clips, loops and in-place roots')
