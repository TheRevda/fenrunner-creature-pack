"""Baked two-bone planar foot placement with stance/swing timing.

This is authored animation, not runtime terrain IK. Feet travel backward at the
nominal movement speed during stance; the swing uses a smooth arc and toe lift.
"""
from mathutils import Matrix
gait_samples=[]
def smoothstep(t): return t*t*(3-2*t)

def solve_leg(limb,side,target,toe_lift):
    upper=rig.pose.bones[f'{limb}_upper_{side}']; lower=rig.pose.bones[f'{limb}_lower_{side}']; foot=rig.pose.bones[f'{limb}_foot_{side}']
    a=upper.head.copy(); rest_a=upper.bone.head_local; rest_b=lower.bone.head_local; rest_c=foot.bone.head_local
    l1=(rest_b-rest_a).length; l2=(rest_c-rest_b).length
    direction=target-a; distance=min(direction.length,l1+l2-.05); direction.normalize()
    target=a+direction*distance
    rest_axis=(rest_c-rest_a).normalized()
    bend=(rest_b-rest_a)-rest_axis*(rest_b-rest_a).dot(rest_axis)
    bend-=direction*bend.dot(direction)
    if bend.length<.001: bend=Vector((-1,0,0))
    bend.normalize()
    projection=(l1*l1-l2*l2+distance*distance)/(2*distance)
    knee=a+direction*projection+bend*math.sqrt(max(0,l1*l1-projection*projection))
    for bone,start,end in [(upper,a,knee),(lower,knee,target)]:
        rest_dir=bone.bone.tail_local-bone.bone.head_local
        orientation=rest_dir.rotation_difference(end-start) @ bone.bone.matrix_local.to_quaternion()
        bone.matrix=Matrix.LocRotScale(start,orientation,Vector((1,1,1)))
        bpy.context.view_layer.update()
    orientation=Quaternion(Vector((0,1,0)),math.radians(-toe_lift)) @ foot.bone.matrix_local.to_quaternion()
    foot.matrix=Matrix.LocRotScale(target,orientation,Vector((1,1,1)))
    bpy.context.view_layer.update()
    return foot.head.copy()

def locomotion_pose(clip,frame,duration):
    speed=160 if clip=='Walk' else 360
    stance=.62 if clip=='Walk' else .42
    phase=(frame-1)/duration
    cycle_seconds=duration/24
    stride=speed*cycle_seconds*stance
    lower=-4 if clip=='Walk' else -14
    bob=math.sin(phase*math.tau*2)*(.7 if clip=='Walk' else 1.4)
    rig.pose.bones['root'].location=rig.data.bones['root'].matrix_local.to_3x3().inverted() @ Vector((0,0,lower+bob))
    rotate('spine',(0,0,1),math.sin(phase*math.tau)*2.2)
    rotate('chest',(0,0,1),-math.sin(phase*math.tau)*1.8)
    rotate('head',(0,0,1),math.sin(phase*math.tau)*1.2)
    bpy.context.view_layer.update()
    offsets=[('front','L',0),('hind','R',.08),('front','R',.5),('hind','L',.58)]
    for limb,side,offset in offsets:
        p=(phase+offset)%1
        rest=rig.data.bones[f'{limb}_foot_{side}'].head_local.copy()
        if p<stance:
            dx=stride*(.5-p/stance); lift=0; toe=0
        else:
            t=(p-stance)/(1-stance); dx=stride*(smoothstep(t)-.5)
            lift=math.sin(math.pi*t)**2*(11 if clip=='Walk' else 18); toe=math.sin(math.pi*t)*16
        target=rest+Vector((dx,0,lift))
        target.x=rig.data.bones[f'{limb}_upper_{side}'].head_local.x+dx
        actual=solve_leg(limb,side,target,toe)
        if p<stance:
            gait_samples.append({'clip':clip,'frame':frame,'limb':limb+'_'+side,'phase':round(p,5),'height_error':abs(actual.z-rest.z),'target_error':(actual-target).length})
