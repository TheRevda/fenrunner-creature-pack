"""Render a genuine Blender turntable of the editable 0.2 source, 24 fps.

This is an asset-review render, not gameplay. Encode with encode_videos.py.
"""
import bpy,math,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'SourceAssets/Fenrunner.blend'))
scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE_NEXT';scene.cycles.samples=8;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=6;scene.render.use_persistent_data=True
scene.render.resolution_x=1280;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.world.color=(.2,.2,.2);
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
scene.view_settings.view_transform='AgX'
bpy.data.objects['Fenrunner_Rig'].animation_data.action=None
for bone in bpy.data.objects['Fenrunner_Rig'].pose.bones:bone.location=(0,0,0);bone.rotation_quaternion=(1,0,0,0)
bpy.ops.mesh.primitive_plane_add(size=2400);floor=bpy.context.object
mat=bpy.data.materials.new('StudioFloor');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.065,.07,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;floor.data.materials.append(mat)
bpy.ops.object.camera_add();camera=bpy.context.object;scene.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=475
for location,energy,size,color in [((150,-250,450),1800000,350,(.8,.91,1)),((-150,200,300),2400000,300,(1,.75,.5)),((300,180,120),800000,250,(.6,1,.8))]:
    bpy.ops.object.light_add(type='AREA',location=location);lamp=bpy.context.object;lamp.data.energy=energy;lamp.data.shape='DISK';lamp.data.size=size;lamp.data.color=color;lamp.rotation_euler=(Vector((0,0,65))-lamp.location).to_track_quat('-Z','Y').to_euler()
out=root/'Saved/model-video';out.mkdir(parents=True,exist_ok=True)
end=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 240
for frame in range(end):
    a=-1.0+frame/240*math.tau
    camera.location=(-20+math.cos(a)*720,math.sin(a)*720,215)
    camera.rotation_euler=(Vector((-20,0,58))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/f'frame-{frame:04d}.png');bpy.ops.render.render(write_still=True)
print(f'MODEL_VIDEO_FRAMES_READY {end}')
