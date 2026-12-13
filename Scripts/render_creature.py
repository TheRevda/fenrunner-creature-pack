"""Render the real source asset for documentation, using Blender's renderer."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'SourceAssets'/'Fenrunner.blend'))
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=24
scene.render.resolution_x=1280; scene.render.resolution_y=800; scene.render.resolution_percentage=100
scene.world.color=(.2,.2,.2)
bpy.ops.mesh.primitive_plane_add(size=2000)
floor=bpy.context.object; floor.name='RenderFloor'
mat=bpy.data.materials.new('StudioFloor'); mat.diffuse_color=(.045,.065,.085,1); mat.use_nodes=True
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.065,.085,1)
mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
floor.data.materials.append(mat)
floor.location.z=0
bpy.ops.object.camera_add(location=(410,-620,300))
camera=bpy.context.object
camera.rotation_euler=(Vector((-20,0,75))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO'; camera.data.ortho_scale=500
scene.camera=camera
for location,energy,size,color in [((150,-250,450),1800000,350,(.80,.91,1)),((-150,200,300),2400000,300,(1,.70,.38)),((300,180,120),800000,250,(.4,1,.8))]:
    bpy.ops.object.light_add(type='AREA',location=location)
    lamp=bpy.context.object; lamp.data.energy=energy; lamp.data.shape='DISK'; lamp.data.size=size; lamp.data.color=color
    lamp.rotation_euler=(Vector((0,0,70))-lamp.location).to_track_quat('-Z','Y').to_euler()
scene.view_settings.view_transform='AgX'
mesh=bpy.data.objects['SK_Fenrunner']
slots=['Body','Belly','Markings','Fins','Eye','Pupil','Claw']
out=root/'docs'/'images'; out.mkdir(parents=True,exist_ok=True)
for palette in ['Marsh','Sunset']:
    for index,slot in enumerate(slots): mesh.data.materials[index]=bpy.data.materials[f'M_{palette}_{slot}']
    scene.render.filepath=str(out/f'fenrunner-{palette.lower()}.png')
    bpy.ops.render.render(write_still=True)
print('FENRUNNER_RENDERS_READY')
