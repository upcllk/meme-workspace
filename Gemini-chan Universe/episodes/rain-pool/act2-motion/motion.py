"""Run inside Blender 5.3 with the original previs/RainPool.blend loaded."""
import bpy
from pathlib import Path
from math import radians
from mathutils import Vector

out = Path(__file__).resolve().parent
s = bpy.context.scene
obj = bpy.data.objects
seat, body, head = [obj[n] for n in ('大肥鱼', 'Body', 'Head')]
arm, elbow, other, far_elbow, phone = [obj[n] for n in
    ('Wrist', 'Elbow', 'Wrist.001', 'Elbow.002', 'Phone')]
for o in (body, head, arm, elbow, other, far_elbow, phone):
    o.animation_data_clear()
s.timeline_markers.clear()
s.render.use_sequencer = False
s.render.resolution_x, s.render.resolution_y = 640, 360
s.render.resolution_percentage = 100
s.frame_start, s.frame_end = 250, 548
cam = obj['Passenger 249'].copy()
cam.data = cam.data.copy()
cam.animation_data_clear()
cam.data.animation_data_clear()
s.collection.objects.link(cam)
cam.name = 'Phone action • locked shot'
cam.location = seat.location + Vector((.185, -1.63, .733))
target = seat.location + Vector((-.17, -.06, .638))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 35
cam.data.clip_start = .945
s.camera = cam
for n in ['Headrest', 'Headrest.002']:
    obj[n].hide_render = True
other.location = (.205,-.284,.163)
far_elbow.location = (.277,-.065,.173)
phone.parent = seat
phone.scale = (1.19,1,1.39)
for n in ('Blink','Blink.001'):
    eye = obj[n]
    eye.animation_data_clear()
    for f,z in [(250,1),(255,1),(258,.06),(261,1),(505,1),(510,.065),(512,.065),(516,1)]:
        eye.scale.z=z
        eye.keyframe_insert('scale',frame=f)

def k(o, frame, p=None, r=None):
    if p is not None:
        o.location = p
        o.keyframe_insert('location', frame=frame)
    if r is not None:
        o.rotation_euler = [radians(v) for v in r]
        o.keyframe_insert('rotation_euler', frame=frame)

# Off-screen pickup, wrist turn, extension, then a small recoil.
lap = ((-.156,-.32,.152),(-82,0,2))
show = ((-.366,-.481,.635),(-4,-2,23))
for f, (p,r) in [
    (250,lap),(264,lap),(269,((-.208,-.355,.232),(-55,-5,50))),
    (276,((-.326,-.382,.452),(-18,-9,61))),
    (283,((-.38,-.506,.668),(0,-4,20))),(288,show),
    (305,((-.364,-.474,.644),(-3,-1,22))),(493,show),
    (503,show),(509,((-.359,-.409,.542),(-14,1,43))),
    (515,((-.257,-.346,.292),(-51,-5,65))),(520,lap),(548,lap)]:
    k(phone,f,p,r)
rest = (-5,-8,-12)
for f,b,h in [
    (250,(-4,-5,0),rest),(254,(-3,-3,0),(1,-5,-9)),
    (262,(5,1,4),(12,1,2)),(267,(6,2,6),(10,0,4)),
    (275,(0,4,9),(-2,-4,1)),(283,(6,5,12),(3,-7,3)),
    (290,(2,3,9),(1,-5,3)),(305,(1,4,9),(2,-4,3)),
    (493,(1,4,9),(2,-4,3)),(503,(1,4,9),(0,-4,3)),
    (510,(2,2,8),(7,-3,-3)),(517,(3,-1,4),(10,-4,-12)),
    (525,(-1,-3,0),(1,-6,-21)),(534,(-4,-5,0),rest),
    (539,(-4,-6,0),(-5,-9,-19)),(548,(-4,-5,0),rest)]:
    k(body,f,r=b)
    k(head,f,r=h)

# Grip follows the handset during transport. The free hand is keyed only on
# the two sides of that interval, so it never changes hands at contact.
hold = Vector((-.108,.045,-.038))
for f in range(264,521):
    if 305 < f < 493:
        continue
    s.frame_set(f)
    k(arm,f,phone.location + phone.rotation_euler.to_matrix() @ hold)
cheek = (-.249,-.224,.608)
for f,p in [(250,cheek),(253,cheek),(258,(-.272,-.294,.44)),
            (522,(-.24,-.299,.205)),(528,(-.291,-.305,.426)),
            (534,cheek),(548,cheek)]:
    k(arm,f,p)
for f,p in [(250,(-.34,-.155,.279)),(255,(-.34,-.155,.279)),
            (264,(-.318,-.089,.167)),(272,(-.348,-.134,.197)),
            (283,(-.415,-.286,.351)),(290,(-.405,-.26,.33)),
            (305,(-.4,-.26,.33)),(493,(-.4,-.26,.33)),(503,(-.4,-.26,.33)),
            (514,(-.334,-.128,.184)),(521,(-.318,-.089,.167)),
            (529,(-.344,-.159,.219)),(535,(-.34,-.155,.279)),(548,(-.34,-.155,.279))]:
    k(elbow,f,p)
for f,label in [(250,'Raise / 0'),(264,'Grip'),(283,'Extension'),(305,'Raise / 55'),
                (493,'Lower / 0'),(520,'Release'),(534,'Rest'),(548,'Lower / 55')]:
    s.timeline_markers.new(label,frame=f)
s.frame_set(250)
s.render.filepath = '//../work/telaMotion/frames/'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Motion.blend'), relative_remap=False)
