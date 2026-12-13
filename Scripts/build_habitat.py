"""Original marsh dressing: terrain, reed blades, eroded rock and hollow snag."""
import bpy, math, random
from pathlib import Path
R=Path(__file__).resolve().parents[1]; out=R/'Exports'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'; bpy.context.scene.unit_settings.scale_length=.01
rng=random.Random(191)
def asset(name,verts,faces):
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    for p in mesh.polygons:p.use_smooth=True
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(island_margin=.02); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',bake_anim=False)
    return obj
v=[];f=[]; n=65
for y in range(n):
    for x in range(n):
        xx=(x/(n-1)-.5)*4200; yy=(y/(n-1)-.5)*3600
        z=-7+3*math.sin(xx/230)*math.cos(yy/180)+1.5*math.sin(xx/67+yy/89)
        v.append((xx,yy,z))
for y in range(n-1):
    for x in range(n-1):
        i=y*n+x; f.append((i,i+1,i+n+1,i+n))
asset('SM_MarshTerrain',v,f)
v=[];f=[]
for k in range(24):
    a=rng.random()*math.tau;r=rng.uniform(0,45);base=(r*math.cos(a),r*math.sin(a)); h=rng.uniform(65,155);bend=rng.uniform(15,45)
    theta=a+rng.uniform(-.5,.5); width=rng.uniform(3,6); start=len(v)
    for j in range(7):
        t=j/6; cx=base[0]+math.cos(theta)*bend*t*t;cy=base[1]+math.sin(theta)*bend*t*t
        w=width*math.sin(math.pi*(.08+.92*t))+.08
        v.extend([(cx-math.sin(theta)*w,cy+math.cos(theta)*w,h*t),(cx,cy,h*t+1.2),(cx+math.sin(theta)*w,cy-math.cos(theta)*w,h*t)])
    for j in range(6):
        i=start+j*3;f.extend([(i,i+3,i+4,i+1),(i+1,i+4,i+5,i+2)])
asset('SM_ReedCluster',v,f)
v=[];f=[]; rings=13; sides=24
for i in range(rings):
    lat=math.pi*(i+.015)/(rings-1+.03)
    for j in range(sides):
        a=j*math.tau/sides;noise=1+.13*math.sin(a*3+lat*8)+.07*math.cos(a*7-lat*4)
        v.append((math.sin(lat)*math.cos(a)*90*noise,math.sin(lat)*math.sin(a)*65*noise,(math.cos(lat)+.6)*55*noise))
for i in range(rings-1):
    for j in range(sides):a=i*sides+j;b=i*sides+(j+1)%sides;f.append((a,b,b+sides,a+sides))
asset('SM_MarshRock',v,f)
v=[];f=[];sides=24
for i in range(7):
    for j in range(sides):
        a=j*math.tau/sides;radius=(32-i*2.4)*(1+.14*math.sin(a*7)+.08*math.cos(a*11));z=i*22+(rng.uniform(-14,14) if i==6 else 0)
        v.append((math.cos(a)*radius,math.sin(a)*radius,z))
for i in range(6):
    for j in range(sides):a=i*sides+j;b=i*sides+(j+1)%sides;f.append((a,b,b+sides,a+sides))
f.append(tuple(range(6*sides,7*sides)))
asset('SM_TrainingSnag',v,f)
asset('SM_WaterSheet',[(-850,-350,0),(850,-350,0),(850,350,0),(-850,350,0)],[(0,1,2,3)])
bpy.ops.wm.save_as_mainfile(filepath=str(R/'SourceAssets'/'MarshHabitat.blend'))
print('HABITAT_READY five original static meshes')
