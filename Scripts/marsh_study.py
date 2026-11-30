"""Open SourceAssets/Fenrunner.blend and run this script to render the marsh walk."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

out = Path(__file__).resolve().parents[1] / "MarshDemoFrames"
out.mkdir(exist_ok=True)
scene = bpy.context.scene
mesh = bpy.data.objects["SK_Fenrunner"]
rig = bpy.data.objects["Fenrunner_Rig"]
rig.animation_data.action = bpy.data.actions["A_Fenrunner_Walk"]
mesh.modifiers.new("Rounded hide", "SUBSURF").render_levels = 2
rng = random.Random(39)


def surface(mat, dark, light, frequency, strength):
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    coords = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = frequency
    noise.inputs["Detail"].default_value = 4
    link(coords.outputs["Generated"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    for stop, color, pos in zip(ramp.color_ramp.elements, [dark, light], [.26, .72]):
        stop.color = (*color, 1)
        stop.position = pos
    link(noise.outputs["Fac"], ramp.inputs[0])
    link(ramp.outputs[0], shader.inputs["Base Color"])
    pores = nodes.new("ShaderNodeTexVoronoi")
    pores.feature = "DISTANCE_TO_EDGE"
    pores.inputs["Scale"].default_value = frequency * 9
    link(coords.outputs["Generated"], pores.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = .8
    link(pores.outputs["Distance"], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])
    return shader


for slot in ("Body", "Markings", "Belly", "Fins"):
    material = bpy.data.materials["M_Marsh_" + slot]
    base = material.diffuse_color[:3]
    surface(material, [v*.2 for v in base], [v*.85 for v in base], 7, .28)

bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, 5))
water = bpy.data.materials.new("Peat water")
shader = surface(water, (.012,.027,.022), (.055,.105,.082), 45, .14)
shader.inputs["Roughness"].default_value = .23
bpy.context.object.data.materials.append(water)

# Tapered, bending sedge blades. Keep the foreground sightline clear.
verts, faces = [], []
for _ in range(240):
    x, y = rng.uniform(-780,780), rng.uniform(-380,600)
    if -235 < y < 62 and abs(x) < 250:
        continue
    for blade in range(8):
        angle = rng.uniform(0, math.tau)
        length = rng.uniform(12, 55)
        bend = rng.uniform(3, 18)
        dx, dy = math.cos(angle), math.sin(angle)
        start = len(verts)
        verts.extend([(x-dy,y+dx,4),(x+dy,y-dx,4),
                      (x+dx*bend*.3+dy,y+dy*bend*.3-dx,length*.65),
                      (x+dx*bend*.3-dy,y+dy*bend*.3+dx,length*.65),
                      (x+dx*bend,y+dy*bend,length)])
        faces.extend([(start,start+1,start+2,start+3),(start+3,start+2,start+4)])
sedge = bpy.data.meshes.new("Sedge blades")
sedge.from_pydata(verts, [], faces)
obj = bpy.data.objects.new("Sedge banks", sedge)
scene.collection.objects.link(obj)
grass = bpy.data.materials.new("Marsh sedge")
grass.diffuse_color = (.18,.22,.065,1)
sedge.materials.append(grass)

def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()

bpy.ops.object.camera_add(location=(210,-460,160))
camera = bpy.context.object
aim(camera, (-10,0,68))
camera.data.lens = 40
camera.data.clip_end = 5000
scene.camera = camera
bpy.ops.object.light_add(type="SUN", location=(-180,160,240))
sun = bpy.context.object
aim(sun,(0,0,0))
sun.data.energy = 3.4
sun.data.color = (1,.78,.52)
sun.data.angle = .12
scene.world.use_nodes = True
world_nodes = scene.world.node_tree.nodes
sky = world_nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation = math.radians(16)
sky.sun_rotation = math.radians(120)
sky.sun_disc = False
background = world_nodes.get("Background")
background.inputs["Strength"].default_value = .24
scene.world.node_tree.links.new(sky.outputs[0], background.inputs["Color"])
bpy.ops.object.light_add(type="AREA", location=(140,-240,260))
fill = bpy.context.object
aim(fill, (25,0,80))
fill.data.energy = 1400000
fill.data.shape = "DISK"
fill.data.size = 240
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 640,360
scene.render.resolution_percentage = 100
scene.render.fps = 12
for frame in range(36):
    scene.frame_set(1 + (2*frame)%24)
    rig.location.x = -65 + 3.6*frame
    camera.location.x = 180 + 2.3*frame
    aim(camera,(rig.location.x-12,0,68))
    scene.render.filepath = str(out / f"{frame:03}.png")
    bpy.ops.render.render(write_still=True)
