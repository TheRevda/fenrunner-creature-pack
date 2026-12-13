"""Original amphibian anatomy and seamless, authored procedural skin maps.

Executed inside build_creature.py after the deform skeleton is created.
All dimensions are centimetres. No downloaded geometry or textures.
"""
import numpy as np
from mathutils.kdtree import KDTree

TEXTURES=SOURCE/'Textures'; TEXTURES.mkdir(exist_ok=True)
size=2048
yy,xx=np.mgrid[0:size,0:size]/size
rng=np.random.default_rng(74219)
def periodic_noise(octaves):
    value=np.zeros((size,size))
    for frequency,amplitude in octaves:
        for _ in range(5):
            kx=int(rng.integers(1,frequency+1)); ky=int(rng.integers(1,frequency+1))
            value+=np.sin(2*np.pi*(kx*xx+ky*yy)+rng.uniform(0,6.28))*amplitude/5
    return value
macro=periodic_noise([(2,.6),(5,.35),(12,.14)])
pores=periodic_noise([(60,.22),(110,.12),(190,.06)])
spots=np.zeros_like(xx)
for _ in range(95):
    cx,cy=rng.random(2); radius=rng.uniform(.007,.035)
    dx=np.minimum(abs(xx-cx),1-abs(xx-cx)); dy=np.minimum(abs(yy-cy),1-abs(yy-cy))
    spots+=np.exp(-(dx*dx+dy*dy)/(radius*radius))
height=pores*.20+spots*.018+macro*.025
# Central differences with periodic wrapping keep normal-map borders seamless.
dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*18
dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*18
normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=-1)
normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
value=np.clip(.71+macro*.22-spots*.32+pores*.07,.18,.96)
def write_map(name,rgb,colorspace):
    image=bpy.data.images.new(name,width=size,height=size,alpha=True)
    image.colorspace_settings.name=colorspace
    pixels=np.ones((size,size,4),dtype=np.float32); pixels[:,:,:3]=rgb
    image.pixels.foreach_set(pixels.ravel()); image.filepath_raw=str(TEXTURES/(name+'.png'))
    image.file_format='PNG'; image.save(); image.pack(); return image
skin_color=write_map('T_Amphibian_Albedo',np.stack([value*.96,value,value*.91],axis=-1),'sRGB')
skin_normal=write_map('T_Amphibian_Normal',normal*.5+.5,'Non-Color')
rough=np.clip(.39+macro*.10+spots*.09+pores*.08,.24,.62)
skin_rough=write_map('T_Amphibian_Roughness',np.repeat(rough[:,:,None],3,axis=2),'Non-Color')
COLORS={
 'Marsh':[(.17,.23,.12,1),(.43,.40,.23,1),(.065,.09,.055,1),(.21,.25,.13,1),(.45,.32,.095,1),(.006,.008,.004,1),(.45,.42,.31,1)],
 'Sunset':[(.31,.16,.075,1),(.50,.36,.20,1),(.085,.044,.024,1),(.32,.20,.095,1),(.55,.37,.10,1),(.006,.008,.004,1),(.45,.42,.31,1)]}
for palette,mats in palettes.items():
    for slot,mat,color in zip(SLOTS,mats,COLORS[palette]):
        mat.diffuse_color=color; nodes=mat.node_tree.nodes; links=mat.node_tree.links
        shader=nodes['Principled BSDF']; shader.inputs['Base Color'].default_value=color
        shader.inputs['Roughness'].default_value=.18 if slot in ('Eye','Pupil') else .45
        if slot not in ('Eye','Pupil','Claw'):
            tex=nodes.new('ShaderNodeTexImage'); tex.image=skin_color
            uv=nodes.new('ShaderNodeTexCoord'); scale=nodes.new('ShaderNodeVectorMath'); scale.operation='SCALE'; scale.inputs[3].default_value=3
            links.new(uv.outputs['UV'],scale.inputs[0]); links.new(scale.outputs[0],tex.inputs['Vector'])
            mix=nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1; mix.inputs[2].default_value=color
            links.new(tex.outputs['Color'],mix.inputs[1]); links.new(mix.outputs[0],shader.inputs['Base Color'])
            if slot=='Body':
                attr=nodes.new('ShaderNodeAttribute'); attr.attribute_name='BellyMask'
                ventral=nodes.new('ShaderNodeMixRGB');ventral.inputs[1].default_value=color;ventral.inputs[2].default_value=COLORS[palette][1]
                links.new(attr.outputs['Fac'],ventral.inputs[0]);links.new(ventral.outputs[0],mix.inputs[2])
            norm=nodes.new('ShaderNodeTexImage'); norm.image=skin_normal; links.new(scale.outputs[0],norm.inputs['Vector'])
            convert=nodes.new('ShaderNodeNormalMap'); convert.inputs['Strength'].default_value=.4
            links.new(norm.outputs['Color'],convert.inputs['Color']); links.new(convert.outputs[0],shader.inputs['Normal'])
            rt=nodes.new('ShaderNodeTexImage'); rt.image=skin_rough; links.new(scale.outputs[0],rt.inputs['Vector']); links.new(rt.outputs[0],shader.inputs['Roughness'])
            shader.inputs['Subsurface Weight'].default_value=.065
            shader.inputs['Coat Weight'].default_value=.20; shader.inputs['Coat Roughness'].default_value=.22

parts=[]
def mesh_object(name,vertices,faces,weights,face_slots):
    data=bpy.data.meshes.new(name); data.from_pydata(vertices,[],faces); data.update()
    obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj)
    for mat in palettes['Marsh']: data.materials.append(mat)
    for poly,slot in zip(data.polygons,face_slots): poly.material_index=slot; poly.use_smooth=True
    groups={name:obj.vertex_groups.new(name=name) for name,_,_,_ in bones}
    for i,assignment in enumerate(weights):
        for name,weight in assignment.items():
            if weight>0: groups[name].add([i],weight,'REPLACE')
    parts.append(obj); return obj

def interpolate(records,steps=3):
    result=[]
    for i in range(len(records)-1):
        a=records[max(0,i-1)]; b=records[i]; c=records[i+1]; d=records[min(len(records)-1,i+2)]
        for j in range(steps):
            t=j/steps; numeric=[]
            for k in range(5):
                numeric.append(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t))
            weights={key:b[5].get(key,0)*(1-t)+c[5].get(key,0)*t for key in set(b[5])|set(c[5])}
            result.append((*numeric,weights))
    result.append(records[-1]); return result

def tube(name,records,count=20,steps=3,along_x=True,slot=0):
    records=interpolate(records,steps); vertices=[]; weights=[]; faces=[]; slots=[]
    for i,r in enumerate(records):
        center=Vector(r[:3])
        if along_x: u=Vector((0,1,0)); v=Vector((0,0,1))
        else:
            tangent=Vector(records[min(i+1,len(records)-1)][:3])-Vector(records[max(0,i-1)][:3]); tangent.normalize()
            u=tangent.cross(Vector((0,1,0))).normalized(); v=tangent.cross(u).normalized()
        for j in range(count):
            a=math.tau*j/count
            vertices.append(center+u*(math.cos(a)*max(.1,r[3]))+v*(math.sin(a)*max(.1,r[4])))
            weights.append(r[5])
    faces.append(tuple(reversed(range(count)))); slots.append(slot)
    for i in range(len(records)-1):
        for j in range(count):
            faces.append((i*count+j,i*count+(j+1)%count,(i+1)*count+(j+1)%count,(i+1)*count+j))
            slots.append(1 if along_x and math.sin((j+.5)*math.tau/count)<-.55 and slot==0 else slot)
    faces.append(tuple((len(records)-1)*count+j for j in range(count))); slots.append(slot)
    if 'Muscle' in name: vertices=[(v[0],v[1]*1.45,v[2]) for v in vertices]
    return mesh_object(name,vertices,faces,weights,slots)

# Continuous tail, muscular trunk, neck and broad low skull.
body=tube('Amphibian_ContinuousBody',[
 (-214,0,80,.4,.5,{'tail_03':1}),(-192,0,77,3,5,{'tail_03':1}),(-165,0,72,7,10,{'tail_02':.8,'tail_03':.2}),
 (-132,0,70,12,15,{'tail_01':.4,'tail_02':.6}),(-100,0,76,20,23,{'tail_01':.65,'pelvis':.35}),
 (-75,0,81,30,29,{'pelvis':1}),(-43,0,84,35,29,{'pelvis':.7,'spine':.3}),(-10,0,86,34,28,{'spine':1}),
 (25,0,88,35,30,{'spine':.5,'chest':.5}),(53,0,91,33,30,{'chest':1}),
 (77,0,97,24,23,{'chest':.5,'neck':.5}),(94,0,104,26,20,{'neck':.55,'head':.45}),
 (113,0,110,32,17,{'head':1}),(134,0,107,33,13,{'head':1}),(153,0,102,27,8,{'head':1}),(165,0,100,12,4,{'head':1}),
 (167,0,100,1,1,{'head':1})],32,4)
for side,sgn in [('L',1),('R',-1)]:
    for limb,x,elbow in [('front',50,65),('hind',-62,-85)]:
        upper=f'{limb}_upper_{side}'; lower=f'{limb}_lower_{side}'; foot=f'{limb}_foot_{side}'
        tube(f'{limb}_{side}_Muscle',[
            (x,sgn*17,89,16,18,{upper:.6,('chest' if limb=='front' else 'pelvis'):.4}),
            (x-6,sgn*30,71,16,17,{upper:1}), (elbow,sgn*34,47,11,12,{upper:.5,lower:.5}),
            (elbow+3,sgn*35,31,9,10,{lower:1}), ((64 if limb=='front' else -62),sgn*34,13,6,7,{lower:.6,foot:.4}),
            ((77 if limb=='front' else -49),sgn*35,8,11,5,{foot:1}),((87 if limb=='front' else -38),sgn*35,6,6,3,{foot:1})],20,4,False)

# Fuse skin islands into one continuous surface, then transfer the authored weights.
bpy.ops.object.select_all(action='DESELECT')
for obj in parts: obj.select_set(True)
bpy.context.view_layer.objects.active=body; bpy.ops.object.join(); parts=[body]
source_vertices=[v.co.copy() for v in body.data.vertices]
source_weights=[{body.vertex_groups[g.group].name:g.weight for g in v.groups} for v in body.data.vertices]
tree=KDTree(len(source_vertices))
for i,co in enumerate(source_vertices): tree.insert(co,i)
tree.balance()
remesh=body.modifiers.new('Connected_Organic_Skin','REMESH'); remesh.mode='VOXEL'; remesh.voxel_size=1.35; remesh.use_smooth_shade=True
bpy.ops.object.modifier_apply(modifier=remesh.name)
smooth=body.modifiers.new('Anatomical_SurfaceRelax','SMOOTH'); smooth.factor=1.1; smooth.iterations=5; bpy.ops.object.modifier_apply(modifier=smooth.name)
decimate=body.modifiers.new('Game_SurfaceBudget','DECIMATE'); decimate.ratio=min(1,22000/max(1,len(body.data.polygons)*2)); bpy.ops.object.modifier_apply(modifier=decimate.name)
for vertex in body.data.vertices:
    accum={}; total=0
    for _,i,distance in tree.find_n(vertex.co,6):
        influence=1/(distance+.35)**3; total+=influence
        for name,weight in source_weights[i].items(): accum[name]=accum.get(name,0)+weight*influence
    for name,weight in accum.items(): body.vertex_groups[name].add([vertex.index],weight/total,'REPLACE')
for face in body.data.polygons:
    # Ventral coloration follows actual anatomy, rather than arbitrary face stripes.
    face.material_index=0
    face.use_smooth=True

# A continuous vertex mask softens ventral color instead of hard limb cuffs.
mask=body.data.color_attributes.new(name='BellyMask',type='FLOAT_COLOR',domain='POINT')
for v in body.data.vertices:
    facing=max(0,min(1,(.25-v.normal.z)/.95)); height=max(0,min(1,(88-v.co.z)/25))
    value=(facing*facing*(3-2*facing))*(height*height*(3-2*height))
    mask.data[v.index].color=(value,value,value,1)
body.data.color_attributes.active_color=mask

# Articulated lower jaw, mouth cavity and gums follow the jaw bone.
tube('Mandible',[(105,0,94,20,5,{'jaw':1}),(124,0,91,28,5,{'jaw':1}),(147,0,92,26,4,{'jaw':1}),(165,0,95,11,2,{'jaw':1})],28,4,True,1)
tube('Mouth_Interior',[(108,0,97,19,2,{'jaw':1}),(135,0,96,26,2,{'jaw':1}),(162,0,96,12,1,{'jaw':1})],24,3,True,2)
def oval(name,center,radii,bone,slot,rings=10,segments=20):
    # Analytic surface patch for glands, eyes and pads, not a stock primitive.
    vertices=[]; faces=[]
    for i in range(rings+1):
        lat=math.pi*(i+.01)/(rings+.02)
        for j in range(segments):
            a=j*math.tau/segments
            vertices.append((center[0]+radii[0]*math.sin(lat)*math.cos(a),center[1]+radii[1]*math.sin(lat)*math.sin(a),center[2]+radii[2]*math.cos(lat)))
    for i in range(rings):
        for j in range(segments): faces.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
    return mesh_object(name,vertices,faces,[{bone:1}]*len(vertices),[slot]*len(faces))
for side,sgn in [('L',1),('R',-1)]:
    oval('RaisedOrbitalRidge_'+side,(116,sgn*27,119),(12,8,7),'head',0)
    oval('Iris_'+side,(119,sgn*32,121),(4.7,3.2,3.6),'head',4)
    oval('HorizontalPupil_'+side,(120,sgn*34.7,121),(2.9,.55,1.15),'head',5)
    oval('NasalPit_'+side,(153,sgn*18,108),(3,1.6,.8),'head',2,6,12)
    oval('ParotoidGland_'+side,(91,sgn*22,114),(13,7,5),'neck',3)
    # Smaller uneven dorsal glands create an amphibian silhouette without fantasy spikes.
    for i in range(14):
        x=-84+i*12+float(rng.uniform(-2.5,2.5)); z=(107 if x<30 else 113)+float(rng.uniform(-.8,.8))
        bone='pelvis' if x<-45 else 'spine' if x<30 else 'chest'
        oval(f'DermalGland_{side}_{i}',(x,sgn*(21+3*math.sin(i)),z),(3.3,2.6,1.7),bone,3,5,10)
    for limb,x in [('front',80),('hind',-45)]:
        foot=f'{limb}_foot_{side}'
        for digit,offset in enumerate([-9,-3,3,9]):
            # Long, splayed amphibian digits with rounded gripping tips.
            end=x+18-abs(offset)*.4; y=sgn*34+offset
            tube(f'Digit_{limb}_{side}_{digit}',[(x-5,y,7,3.3,3.1,{foot:1}),(x+6,y+offset*.35,5.5,2.8,2.2,{foot:1}),(end,y+offset*.55,4.5,2.1,1.4,{foot:1})],10,3,False,0)
            oval(f'Pad_{limb}_{side}_{digit}',(end,y+offset*.55,4.3),(3,2.8,1.2),foot,3,5,10)
        web=[]; faces=[]
        for i,offset in enumerate([-9,-3,3,9]):
            for j in range(4):
                t=j/3;web.append((x-2+t*(14-abs(offset)*.3),sgn*34+offset*(1+t*.4),6-t*1.5))
        for i in range(3):
            for j in range(3):
                k=i*4+j;faces.append((k,k+4,k+5,k+1))
        mesh_object(f'Digit_Web_{limb}_{side}',web,faces,[{foot:1}]*len(web),[0]*len(faces))
    # Fine recurved teeth belong to upper skull / lower jaw separately.
    for row,bone,z,direction in [('upper','head',98,-1),('lower','jaw',95,1)]:
        for i in range(10):
            x=115+i*4.5; y=sgn*(25-((x-133)/35)**2*10)
            tube(f'Tooth_{row}_{side}_{i}',[(x,y,z,1.1,1.1,{bone:1}),(x-.4,y,z+direction*1.5,.5,.5,{bone:1}),(x-1,y,z+direction*2.2,.12,.12,{bone:1})],7,1,False,6)

# Splayed limbs and a lower, heavier amphibian stance.
for obj in parts:
    for vertex in obj.data.vertices:
        vertex.co.z*=.82
        if any(word in obj.name for word in ('Muscle','Digit_','Pad_')): vertex.co.y*=1.45
print('AMPHIBIAN_ANATOMY_READY connected body, muscular limbs, splayed digits, glands and textured skin')
