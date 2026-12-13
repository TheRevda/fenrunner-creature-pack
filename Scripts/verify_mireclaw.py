"""Independent imported-FBX check for the separate enemy skeleton and clips."""
import bpy,json
from pathlib import Path
r=Path(__file__).resolve().parents[1];manifest=json.loads((r/'Exports/mireclaw-manifest.json').read_text());report={'failures':[],'clips':{}}
def check(value,label):
    if not value:report['failures'].append(label)
for name in ['Mesh','Idle','Walk','Attack','Death']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(r/'Exports'/('SK_Mireclaw.fbx' if name=='Mesh' else f'A_Mireclaw_{name}.fbx')))
    rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'];meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    check(len(rigs)==1,name+' one skeleton')
    if not rigs:continue
    rig=rigs[0];check(len(rig.data.bones)==manifest['bones'],name+' expected distinct skeleton')
    if name=='Mesh':
        m=meshes[0];check(sum(len(p.vertices)-2 for p in m.data.polygons)==manifest['triangles'],'mesh triangle preservation')
        check(len(m.data.uv_layers)==1,'UV channel preserved')
        check(all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in m.data.vertices),'weights normalized')
    else:
        action=rig.animation_data.action;start,end=map(round,action.frame_range)
        def pose(frame):
            bpy.context.scene.frame_set(frame);return [v for p in rig.pose.bones for row in p.matrix for v in row]
        a=pose(start);b=pose(round(start+(end-start)*.25));middle=pose(round((start+end)/2));c=pose(end)
        delta=max(max(abs(x-y) for x,y in zip(a,b)),max(abs(x-y) for x,y in zip(a,middle))); closure=max(abs(x-y) for x,y in zip(a,c))
        check(delta>1e-4,name+' actual motion')
        if name in ('Idle','Walk'):check(closure<.002,name+' loop closes')
        report['clips'][name]={'pose_delta':delta,'loop_error':closure}
(r/'Exports/mireclaw-roundtrip.json').write_text(json.dumps(report,indent=2)+'\n')
assert not report['failures'],report['failures']
print('MIRECLAW_ROUNDTRIP_PASS',manifest['triangles'],'triangles',manifest['bones'],'bones, four clips')
