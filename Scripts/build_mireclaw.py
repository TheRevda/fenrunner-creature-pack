"""Original rigged six-legged enemy. Custom surfaces, no imported models."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Quaternion
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'Exports'; SOURCE=ROOT/'SourceAssets'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.01;scene.render.fps=24
slots=['Shell','Joints','Ridge','Eye','Pupil']
colors=[(.20,.095,.035,1),(.055,.048,.025,1),(.27,.13,.045,1),(.35,.21,.055,1),(.007,.008,.004,1)]
materials=[]
for name,color in zip(slots,colors):
    m=bpy.data.materials.new('M_Mireclaw_'+name);m.diffuse_color=color;m.use_nodes=True
    bsdf=m.node_tree.nodes['Principled BSDF'];bsdf.inputs['Base Color'].default_value=color;bsdf.inputs['Roughness'].default_value=.43 if name!='Eye' else .16
    if name in ('Shell','Ridge'):
        noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=32;noise.inputs['Detail'].default_value=3
        bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.7
        m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs[0],bsdf.inputs['Normal'])
    materials.append(m)
data=bpy.data.armatures.new('Mireclaw_Skeleton');rig=bpy.data.objects.new('Mireclaw_Rig',data);bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
bones=[('root',(0,0,0),(0,0,20),None),('body',(-30,0,55),(45,0,55),'root'),('head',(45,0,63),(95,0,65),'body')]
legs={}
for side,sign in [('L',1),('R',-1)]:
    for index,x in enumerate([-55,0,50]):
        points=[(x,sign*48,55),(x-20+index*16,sign*99,70),(x-30+index*23,sign*140,5)]
        name=f'leg{index}_{side}';legs[name]=points
        bones.extend([(name+'_upper',points[0],points[1],'body'),(name+'_lower',points[1],points[2],name+'_upper')])
    bones.append(('claw_'+side,(80,sign*40,60),(133,sign*55,50),'head'))
    bones.append(('claw_tip_'+side,(133,sign*62,50),(169,sign*62,48),'claw_'+side))
for name,head,tail,parent in bones:
    b=data.edit_bones.new(name);b.head=head;b.tail=tail
    if parent:b.parent=data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT');parts=[]
def tube(name,centers,radii,weights,slot=0,count=20):
    verts=[];faces=[];assign=[]
    for i,(center,radius,w) in enumerate(zip(centers,radii,weights)):
        c=Vector(center);t=(Vector(centers[min(i+1,len(centers)-1)])-Vector(centers[max(i-1,0)])).normalized()
        u=t.cross(Vector((0,0,1)))
        if u.length<.01:u=Vector((1,0,0))
        u.normalize();v=t.cross(u).normalized()
        for j in range(count):
            a=j*math.tau/count;verts.append(c+u*math.cos(a)*radius[0]+v*math.sin(a)*radius[1]);assign.append(w)
    faces.append(tuple(reversed(range(count))))
    for i in range(len(centers)-1):
        for j in range(count):faces.append((i*count+j,i*count+(j+1)%count,(i+1)*count+(j+1)%count,(i+1)*count+j))
    faces.append(tuple((len(centers)-1)*count+j for j in range(count)))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    for m in materials:mesh.materials.append(m)
    for p in mesh.polygons:p.material_index=slot;p.use_smooth=True
    groups={n:obj.vertex_groups.new(name=n) for n,_,_,_ in bones}
    for i,w in enumerate(assign):
        for n,value in w.items():groups[n].add([i],value,'REPLACE')
    parts.append(obj);return obj
body=tube('Mireclaw_Carapace',[(-100,0,51),(-85,0,56),(-55,0,61),(-15,0,64),(25,0,62),(60,0,57),(82,0,54)],[(1,1),(40,21),(66,35),(74,41),(68,37),(47,26),(16,14)],[{'body':1}]*7,0,40)
for row,(x,width,cz,rz) in enumerate([(-70,57,59,30),(-38,69,63,39),(-4,74,64,41),(30,66,61,35),(60,47,57,26)]):
    centers=[]
    for t in [-.93,-.7,-.35,0,.35,.7,.93]:
        centers.append((x-5*(1-abs(t)),width*t,cz+rz*math.sqrt(1-t*t)+4))
    tube('Layered_DorsalPlate_'+str(row),centers,[(14,2.8)]*len(centers),[{'body':1}]*len(centers),2,16)
for name,points in legs.items():
    a,b=name+'_upper',name+'_lower'
    tube('Segmented_'+name,[points[0],Vector(points[0]).lerp(Vector(points[1]),.45),points[1],Vector(points[1]).lerp(Vector(points[2]),.6),points[2]],[(10,11),(9,10),(7,7),(5,5),(1,2)],[{a:1},{a:1},{a:.5,b:.5},{b:1},{b:1}],0,16)
    tube('Joint_'+name,[Vector(points[1])+Vector((0,0,-5)),Vector(points[1])+Vector((0,0,5))],[(8,7),(8,7)],[{a:.5,b:.5}]*2,1,16)
for side,sign in [('L',1),('R',-1)]:
    claw='claw_'+side
    tube('PincerArm_'+side,[(65,sign*37,61),(94,sign*54,63),(121,sign*64,52),(137,sign*57,49)],[(12,12),(16,17),(17,15),(9,8)],[{'head':.3,claw:.7},{claw:1},{claw:1},{claw:1}],0,24)
    for fork in [-1,1]:
        tube(f'CurvedPincer_{side}_{fork}',[(125,sign*62+fork*7,51),(145,sign*62+fork*17,49),(164,sign*62+fork*9,48),(169,sign*62+fork*3,48)],[(8,7),(6,6),(3,3),(.3,.5)],[{'claw_tip_'+side:1} if fork==1 else {claw:1}]*4,2,16)
    for fork in [-1,1]:
        for tooth in range(5):
            x=137+tooth*4;y=sign*62+fork*(12-tooth*.5)
            bone='claw_tip_'+side if fork==1 else claw
            tube(f'PincerDenticle_{side}_{fork}_{tooth}',[(x,y,50),(x+1,y-fork*4,49),(x+2,y-fork*5,49)],[(1.9,2),(1,1),(.1,.2)],[{bone:1}]*3,2,8)
    tube('Mandible_'+side,[(71,sign*17,42),(91,sign*20,37),(103,sign*7,38)],[(6,5),(5,4),(1,2)],[{'head':1}]*3,1,12)
    tube('Eyestalk_'+side,[(65,sign*31,76),(80,sign*33,88),(86,sign*33,92)],[(6,6),(4,4),(5,5)],[{'head':1}]*3,1,16)
    tube('AmberEye_'+side,[(83,sign*33,92),(91,sign*33,92),(94,sign*33,92)],[(3,4),(4,5),(.5,1)],[{'head':1}]*3,3,20)
    tube('EyePupil_'+side,[(92,sign*33,92),(95,sign*33,92)],[(2,3),(1,2)],[{'head':1}]*2,4,12)
# Subdivision retains skin weights and gives shells and limbs rounded silhouettes.
for obj in parts:
    bpy.context.view_layer.objects.active=obj
    sub=obj.modifiers.new('Authored_SurfaceRefinement','SUBSURF');sub.levels=2 if obj==body else 1
    bpy.ops.object.modifier_apply(modifier=sub.name)
bpy.ops.object.select_all(action='DESELECT')
for obj in parts:obj.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join();mesh=bpy.context.object;mesh.name='SK_Mireclaw'
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(island_margin=.015);bpy.ops.object.mode_set(mode='OBJECT')
modifier=mesh.modifiers.new('Mireclaw_Deform','ARMATURE');modifier.object=rig;mesh.parent=rig
def rotate(name,axis,degrees):
    p=rig.pose.bones[name];p.rotation_mode='QUATERNION';local=p.bone.matrix_local.to_3x3().inverted() @ Vector(axis);p.rotation_quaternion=Quaternion(local,math.radians(degrees))
clips={'Idle':48,'Walk':24,'Attack':24,'Death':30};actions={}
for clip,duration in clips.items():
    action=bpy.data.actions.new('A_Mireclaw_'+clip);action.use_fake_user=True;rig.animation_data_create();rig.animation_data.action=action
    for frame in range(1,duration+2):
        phase=(frame-1)/duration;wave=phase*math.tau
        for p in rig.pose.bones:p.location=(0,0,0);p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0)
        if clip=='Walk':
            for side,sign in [('L',1),('R',-1)]:
                for i in range(3):
                    a=wave+(i%2)*math.pi+(math.pi if sign<0 else 0)
                    rotate(f'leg{i}_{side}_upper',(0,0,1),math.sin(a)*17)
                    rotate(f'leg{i}_{side}_lower',(1,0,0),sign*max(0,math.cos(a))*18)
            rotate('body',(1,0,0),math.sin(wave)*1.5)
        elif clip=='Attack':
            def ease(t):return t*t*(3-2*t)
            if phase<.5:amount=-.25*ease(phase/.5)
            elif phase<.72:amount=-.25+1.25*ease((phase-.5)/.22)
            else:amount=1-ease((phase-.72)/.28)
            rotate('head',(0,1,0),-12*amount)
            rotate('claw_L',(0,0,1),-25*amount);rotate('claw_R',(0,0,1),25*amount)
            rotate('claw_tip_L',(0,0,1),-28*amount);rotate('claw_tip_R',(0,0,1),-28*amount)
        elif clip=='Death':
            t=phase*phase*(3-2*phase)
            rig.pose.bones['root'].location=data.bones['root'].matrix_local.to_3x3().inverted() @ Vector((0,0,-26*t))
            rotate('body',(1,0,0),22*t)
            for side,sign in [('L',1),('R',-1)]:
                for i in range(3):rotate(f'leg{i}_{side}_lower',(1,0,0),sign*48*t)
        else:
            rotate('head',(0,1,0),math.sin(wave)*1.6)
            rotate('claw_L',(0,0,1),math.sin(wave)*2);rotate('claw_R',(0,0,1),-math.sin(wave)*2)
        for p in rig.pose.bones:p.keyframe_insert('location',frame=frame,group=p.name);p.keyframe_insert('rotation_quaternion',frame=frame,group=p.name)
    actions[clip]=action
def export(path,animation):
    bpy.ops.object.select_all(action='DESELECT');mesh.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE',bake_anim=animation,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0)
rig.animation_data.action=None
for p in rig.pose.bones:p.location=(0,0,0);p.rotation_quaternion=(1,0,0,0)
export(OUT/'SK_Mireclaw.fbx',False)
for clip,duration in clips.items():
    rig.animation_data.action=actions[clip];scene.frame_start=1;scene.frame_end=duration+1;scene.frame_set(1);export(OUT/f'A_Mireclaw_{clip}.fbx',True)
rig.animation_data.action=actions['Idle'];scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'Mireclaw.blend'))
triangles=sum(len(p.vertices)-2 for p in mesh.data.polygons)
bad=[v.index for v in mesh.data.vertices if abs(sum(g.weight for g in v.groups)-1)>.001]
report={'name':'Mireclaw','vertices':len(mesh.data.vertices),'triangles':triangles,'bones':len(data.bones),'uv_channels':len(mesh.data.uv_layers),'material_slots':slots,'colors':colors,'invalid_weights':bad,'animations':{n:{'frames':d,'seconds':d/24,'loop':n in ('Idle','Walk')} for n,d in clips.items()},'external_assets':[]}
(OUT/'mireclaw-manifest.json').write_text(json.dumps(report,indent=2)+'\n');assert not bad
print('MIRECLAW_READY',report['vertices'],triangles,'triangles',len(data.bones),'bones')
