"""Six-second authored walk/run review from the real Blender source (24 fps)."""
import bpy,math
from pathlib import Path
from mathutils import Vector
r=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(r/'SourceAssets/Fenrunner.blend'))
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=16
s.world.color=(.2,.2,.2);s.view_settings.view_transform='AgX'
bpy.ops.mesh.primitive_plane_add(size=2000);floor=bpy.context.object
m=bpy.data.materials.new('ReviewFloor');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.065,.07,1);floor.data.materials.append(m)
bpy.ops.object.camera_add(location=(160,-720,235));camera=bpy.context.object;camera.rotation_euler=(Vector((-20,0,53))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=470;s.camera=camera
for location,power,color in [((150,-250,400),1700000,(.8,.9,1)),((-150,180,300),2100000,(1,.75,.5))]:
    bpy.ops.object.light_add(type='AREA',location=location);l=bpy.context.object;l.data.energy=power;l.data.size=350;l.data.color=color;l.rotation_euler=(Vector((0,0,55))-l.location).to_track_quat('-Z','Y').to_euler()
out=r/'Saved/animation-video';out.mkdir(parents=True,exist_ok=True);rig=bpy.data.objects['Fenrunner_Rig']
for frame in range(144):
    clip='Walk' if frame<72 else 'Run';rig.animation_data.action=bpy.data.actions['A_Fenrunner_'+clip]
    s.frame_set(frame%12+1)
    s.render.filepath=str(out/f'frame-{frame:04d}.png');bpy.ops.render.render(write_still=True)
print('ANIMATION_REVIEW_READY 144 frames; first 3 seconds walk, next 3 seconds run')
