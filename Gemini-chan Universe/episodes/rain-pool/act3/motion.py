"""Blender 5.3.1. Load previs/RainPool.blend, then run this file.
Pass -- Ask Driver Seat Retort Home to encode the five 24 fps motion sources via FFmpeg.
"""
from pathlib import Path
import bpy
import sys
import subprocess as sp
from mathutils import Vector
from math import radians

root = Path(__file__).resolve().parent
tmp = root.parent/'work'/'tela3'/'frames'
tmp.mkdir(exist_ok=True, parents=True)
s = bpy.context.scene
obj = bpy.data.objects
s.timeline_markers.clear()
s.render.use_sequencer = False
s.render.resolution_x, s.render.resolution_y = 640, 360
s.render.resolution_percentage = 100
s.frame_start, s.frame_end = 549, 924
s.render.filepath = '//../work/tela3/frames/'
fish, driver = obj['大肥鱼'], obj['哈基米']
for o in [obj['Phone'], *obj['Phone'].children_recursive]:
    o.hide_render = True

def k(o, f, p=None, r=None, size=None):
    for field, value in [('location',p),('rotation_euler', [radians(x) for x in r] if r else None),
                         ('scale',size)]:
        if value is not None:
            setattr(o,field,value)
            o.keyframe_insert(field,frame=f+1)

def cam(name, anchor, rel, aim, lens, clip=.02):
    c = bpy.data.cameras.new(name)
    o = obj.new(name,c)
    s.collection.objects.link(o)
    c.lens, c.clip_start = lens,clip
    o.location = anchor.location + Vector(rel)
    o.rotation_euler = (anchor.location+Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    return o

s.frame_set(549)
ask = cam('Ask',fish,(.185,-1.63,.733),(-.17,-.06,.638),35,.945)
road = cam('Road',driver,(0,-1.22,.72),(0,-.05,.717),24.5,.3)
empty = cam('Empty',fish,(.54,-1.975,.852),(.075,-.125,.62),28)
retort = cam('Retort',fish,(.49,-1.55,.685),(.06,-.1,.70),34,.92)
home = cam('Home',driver,(-.21,-1.2,.75),(0,-.06,.702),23,.3)
for n in ['Body','Head','Wrist','Elbow','Wrist.001','Elbow.002','Body.001','Head.001',
          'Wrist.002','Elbow.004','Wrist.003','Elbow.006']:
    obj[n].animation_data_clear()

# The same hand returns to the lap. Keep it below frame for the rest of the scene.
for f,p in [(544,(-.249,-.224,.608)),(552,(-.249,-.224,.608)),
            (559,(-.281,-.30,.411)),(567,(-.23,-.314,.193)),(831,(-.23,-.314,.193))]:
    k(obj['Wrist'],f,p)
for f,p in [(544,(-.34,-.155,.279)),(552,(-.34,-.155,.279)),(566,(-.31,-.11,.175))]:
    k(obj['Elbow'],f,p)
obj['Wrist.001'].location = (.196,-.29,.185)
obj['Elbow.002'].location = (.282,-.12,.17)
# Head leads the torso. Look across the bench, then peer around the empty headrest.
for f,torso,neck in [
    (544,(-4,-5,0),(-5,-8,-12)), (551,(-4,-5,0),(-5,-8,-12)),
    (558,(0,1,4),(-1,3,12)), (566,(2,3,9),(4,0,16)),
    (582,(1,4,11),(-1,-3,18)),(597,(3,6,14),(-6,1,21)),
    (609,(2,5,14),(-3,1,17)),(660,(1,6,15),(-3,1,22)),
    (668,(1,6,14),(1,0,26)),(677,(2,10,16),(7,0,50)),
    (683,(3,11,17),(8,-1,47)),(690,(7,16,12),(0,-4,4)),
    (700,(10,19,7),(-4,-8,-22)),(710,(11,18,8),(-7,-8,-22)),
    (719,(10,16,8),(-3,-6,-1)),(731,(5,12,9),(-3,-2,19)),
    (747,(4,10,10),(-2,-1,16)),(753,(-5,5,9),(-8,3,15)),
    (763,(-4,4,9),(-6,2,18)),(772,(9,8,12),(3,-2,23)),
    (781,(5,6,14),(1,-4,19)),(796,(7,7,13),(3,3,23)),
    (808,(4,6,12),(-4,1,19)),(822,(10,7,13),(4,-4,23)),
    (830,(7,7,12),(1,-3,24)),(835,(6,6,12),(0,-3,20))]:
    k(obj['Body'],f,r=torso)
    k(obj['Head'],f,r=neck)
for f,x,y in [(665,0,0),(682,.021,0),(698,.164,-.166),(712,.172,-.175),(724,.118,-.135),(745,0,0)]:
    k(obj['Body'],f,(x,y,0))
for n in ['Look','Look.001']:
    obj[n].animation_data_clear()
    for f,x,z in [(544,-.013,-.004),(548,-.013,-.004),(552,.016,.002),(668,.016,.002),
                  (675,.018,-.016),(681,.018,-.016),(688,-.019,.003),(709,-.018,.003),
                  (716,.017,.005),(744,.014,.003),(750,.009,.007),(772,.017,.001)]:
        k(obj[n],f,(x,-.025,z))

# Driver. The screen-right hand leaves the rim, one index points to the vest.
for f,r in [(604,(0,0,0)),(622,(1,-2,-3)),(639,(2,-1,-7)),(655,(1,0,-4)),
            (675,(0,0,0)),(714,(0,0,0)),(723,(0,-1,-4)),(733,(-4,5,-8)),
            (740,(-2,3,-6)),(748,(-1,0,-2)),(775,(0,0,0)),(833,(0,0,0)),
            (850,(3,0,-4)),(864,(-3,0,-9)),(878,(1,0,-3)),
            (893,(0,-4,-6)),(911,(-4,-1,-8)),(923,(1,0,-1))]:
    k(obj['Head.001'],f,r=r)
for n in ['Look.002','Look.003']:
    obj[n].animation_data_clear()
    for f,x in [(604,0),(611,-.012),(621,0),(715,0),(725,-.017),(745,-.016),
                (751,0),(833,0),(857,-.015),(863,0),(899,0),(908,-.014),(920,0)]:
        k(obj[n],f,(x,-.025,.006 if x else 0))
for n in ('Wheel','Horn','Logo'):
    obj[n].location.z -= .064
rim=(.205,-.426,.36)
obj['Wrist.002'].location=(-.205,-.426,.36)
obj['Elbow.004'].location=(-.284,-.105,.222)
hand=obj['Wrist.003']
for f,p in [(604,rim),(719,rim),(723,(.248,-.39,.431)),(728,(.239,-.363,.501)),
            (733,(.162,-.352,.565)),(740,(.161,-.348,.566)),(745,(.18,-.37,.521)),
            (754,rim),(921,rim)]:
    k(hand,f,p)
for f,p in [(604,(.272,-.095,.224)),(718,(.272,-.095,.224)),
            (729,(.33,-.172,.319)),(741,(.32,-.177,.314)),(755,(.272,-.095,.224))]:
    k(obj['Elbow.006'],f,p)
idx=obj['Thumb.003'].copy()
s.collection.objects.link(idx)
idx.name='Index • self'
idx.rotation_euler.y=radians(-65)
for f,a in [(719,0),(725,.45),(730,1),(745,1),(751,0)]:
    k(idx,f,(-.085*a,-.027,.018*a),size=(.019*a,.022*a,.082*a))
for first,c,title in [(548,ask,'Where is she'),(605,road,'Already here'),(667,empty,'Empty seat'),
                      (723,road,'Me'),(748,retort,'You are driving'),(834,home,'Going home')]:
    s.timeline_markers.new(title,frame=first+1).camera=c
s.camera=ask
s.frame_set(549)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Act3.blend'),relative_remap=False)

# Ranges are zero-based, out point excluded. Hold each camera past the edit.
shots={'Ask':(ask,[(544,617)]),'Driver':(road,[(604,676),(714,749)]),
       'Seat':(empty,[(667,723)]),'Retort':(retort,[(746,836)]),'Home':(home,[(834,924)])}
if '--' in sys.argv:
    s.timeline_markers.clear()
    for name in sys.argv[sys.argv.index('--')+1:]:
        c,spans=shots[name]
        s.camera=c
        base=tmp
        base.mkdir(exist_ok=True)
        for a,b in spans:
            s.frame_start=a+1
            s.frame_end=b
            s.render.filepath=str(base)+'/'+name
            bpy.ops.render.render(animation=True)
        sp.run(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate','24','-i','pipe:0',
                '-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-an','-movflags','+faststart',
                str(root/'input'/(name+'.mp4'))],input=b''.join((base/f'{name}{f+1:04d}.png').read_bytes()
                for a,b in spans for f in range(a,b)),check=True)
