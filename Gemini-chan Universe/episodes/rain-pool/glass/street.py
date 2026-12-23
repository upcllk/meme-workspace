"""Blender driving plate for the rear passenger side of the taxi. Units in metres."""
from pathlib import Path
from math import radians, sin, cos, pi
import bpy as b
import random
import sys
root=Path(__file__).resolve().parent
cache=root.parent/'work'/'glass'
cache.mkdir(parents=True, exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.use_denoising=False
s.cycles.max_bounces=1
s.cycles.use_adaptive_sampling=False
s.cycles.use_animated_seed=False
s.render.resolution_x=688
s.render.resolution_y=640
s.render.resolution_percentage=100
s.render.fps=24
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='16'
s.render.image_settings.compression=8
s.view_settings.view_transform='Standard'
s.view_settings.exposure=-6
s.render.film_transparent=False
s.world=b.data.worlds.new('Midnight')
s.world.color=(.023,.028,.081)
s.render.use_persistent_data=True
s.frame_start=500
s.frame_end=833
s.render.filepath='//../work/glass/city-'
rng=random.Random(2312)
r=rng.uniform
pick=rng.choice
mats={}
def material(color, power=1):
    key=color,power
    if key not in mats:
        m=b.data.materials.new(color+' '+str(power))
        m.use_nodes=True
        n=m.node_tree
        e=n.nodes.new('ShaderNodeEmission')
        rgb=[int(color[i:i+2],16)/255 for i in (0,2,4)]
        e.inputs[0].default_value=(*[v**2.2 for v in rgb],1)
        e.inputs[1].default_value=power
        m.diffuse_color=e.inputs[0].default_value
        n.links.new(e.outputs[0],n.nodes.get('Material Output').inputs[0])
        mats[key]=m
    return mats[key]
def travel(o,x,y,z,v):
    for f in (500,833):
        o.location=(x+(f-500)*v/24,y,z)
        o.keyframe_insert(data_path='location',frame=f)
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points:k.interpolation='LINEAR'
def begin():
    global verts,faces,paints,types
    verts,faces,paints,types=[],[],[],[]
def poly(v,fac,m):
    if m not in paints:paints.append(m)
    i=len(verts)
    verts.extend(v)
    faces.extend(tuple(i+j for j in f) for f in fac)
    types.extend([paints.index(m)]*len(fac))
def box(x,y,z,w,d,h,c,p=1):
    poly([(x+i*w/2,y+j*d/2,z+k*h/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material(c,p))
def finish(name):
    data=b.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in paints:data.materials.append(m)
    data.polygons.foreach_set('material_index',types)
    data.update()
    ob=b.data.objects.new(name,data)
    s.collection.objects.link(ob)
    return ob
cam=b.data.cameras.new('Passenger lens')
cam.lens=37
cam.sensor_width=36
camera=b.data.objects.new('Taxi dolly',cam)
s.collection.objects.link(camera)
camera.rotation_euler=(radians(87.4),0,radians(48))
travel(camera,0,0,1.53,-3.45)
s.camera=camera
begin()
dark='111326'
ink='191D39'
lit=['FFAD68','FFD7B7','B8D3FF','DAB5DB','F7B1AD','869FEF']
signs=['FF3159','86B4FF','FFF7EF','FFB355','FFA589','FF1130','99CEFF']
for y in [37,18.5]:
    x=-150
    while x<25:
        w=r(4,10)
        h=r(9,32)
        box(x+w/2,y+2,h/2,w-.08,4,h,pick([ink,'2C2C48','383554',dark,'232946']))
        for j in range(int(w)):
            for k in range(4,15,2):
                if rng.random()<.44:
                    box(x+j+.5,y-.07,k,.54,.08,r(.3,1.1),pick(lit),pick([.3,.5,1,3]))
        if y<20:
            for j in range(0, int(w*2)):
                box(x+.25+j/2,y-.12,1.4,.45,.09,2.25,pick(lit),pick([.12,.4,1.2,2]))
            elev=3.25+1.35*sin(x*1.4)**2
            box(x+w/2,y-.3,elev,w*.76,.32,.68,pick(signs),pick([1.4,2.5,4]))
            for j in range(int(w*2)):
                if rng.random()<.65:box(x+.25+j/2,y-.52,elev,r(.1,.34),.05,.43,pick(lit),12)
            if rng.random()<.63:
                box(x+w-.5,y-.5,5.45,.74,.63,3.7,pick(signs),3)
                for k in range(5):box(x+w-.5,y-.85,4.12+.64*k,.46,.1,.33,pick(lit),5)
        x+=w
for i in range(29):
    x=10-i*6.5
    box(x,15.3,2.8,.09,.1,5.6,dark)
    box(x,15.22,5.53,.42,.36,.28,'FFC383',25)
    box(x-2.33,15.22,6.82,.315,.31,.24,'BCD9FF',16)
    if i%2:box(x,15.1,3.78,.155,.17,2.98,'FF9963',4)
    for k in range(3):
        box(x-1.5*k,15,.25,.16,.14,.12,pick(lit),8)
box(-65,16,.12,174,2,.23,'252744')
for i in range(38):
    box(10-i*4.2,5.15,.008,1.85,.093,.01,'F0DEDB',.48)
    box(10-i*4.2,10.72,.008,2.4,.095,.01,'FFE1B0',.42)
finish('Boulevard • shopfronts and lamps')
# The asphalt reflects emissive geometry, including the moving headlights.
begin()
box(-50,7,-.09,220,36,.18,ink)
road=finish('Wet asphalt')
m=b.data.materials.new('Water film')
m.use_nodes=True
n=m.node_tree
shader=n.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=(.37,.36,.46,1)
shader.inputs['Metallic'].default_value=1
shader.inputs['Roughness'].default_value=.066
road.data.materials[0]=m
def wheel(x,y):
    for radius,offset,col in [(.322,0,'0B0B19'),(.186,.01,'424467'),(.077,.014,'20203A')]:
        z=.33
        v=[(x+radius*cos(2*pi*k/20),y-offset,z+radius*sin(2*pi*k/20)) for k in range(20)]
        poly(v,[tuple(range(20))],material(col))
def coupe(i,x,y,speed,sign):
    begin()
    paint=pick(['434E79','69434D','343651','536699','68697B','585686','363956'])
    def shell(rings,col):
        v=[]
        for h,front,back,radius in rings:
            a=radius
            v.extend([(X*sign,Y,h) for X,Y in [(front,-a*.73),(front,a*.73),(front-.23,a),(back+.16,a),(back,a*.78),(back,-a*.78),(back+.16,-a),(front-.23,-a)]])
        f=[(0,1,2,3,4,5,6,7)]
        for j in range(0,len(v)-8,8):
            for k in range(8):
                l=(k+1)%8
                f.append((j+k,j+l,j+l+8,j+k+8))
        f.append(tuple(range(len(v)-8,len(v))))
        poly(v,f,material(col))
    shell([(.22,2.08,-2.14,.84),(.55,2.24,-2.24,.94),(.84,2.13,-2.2,.91),(.97,1.14,-1.94,.88)],paint)
    shell([(.95,1.22,-1.95,.876),(1.43,.41,-1.34,.71)],'14192F')
    shell([(1.41,.46,-1.38,.73),(1.49,.32,-1.21,.68)],paint)
    box(-.31*sign,-.80,1.17,.075,.09,.48,paint)
    box(.73*sign,-.97,.97,.21,.21,.14,paint)
    box(0,-.933,.6,3.85,.012,.055,'A994BB')
    box(1.4*sign,-.905,.849,.36,.05,.087,'ABD6FF',3)
    box(-1.32*sign,-.91,.865,.18,.09,.095,'FC9689',2.2)
    box(-.12,-.93,.8,1.38,.018,.024,'F5CBE1')
    for j in [-1,1]:
        wheel(j*1.39,-.952)
        box(2.255*sign,.625*j,.675,.097,.37,.151,'FFC892',38)
        box(2.21*sign,.702*j,.74,.13,.34,.046,'FFEACE',58)
        box(2.18*sign,.793*j,.655,.17,.1,.092,'FFAF52',22)
        box(-2.235*sign,.65*j,.737,.117,.422,.154,'FF1439',9)
        box(-2.12*sign,.86*j,.744,.28,.09,.113,'FF1743',5)
    box(2.26*sign,0,.544,.07,.74,.246,'11121C')
    box(2.31*sign,0,.444,.02,.39,.109,'7597E8',2.5)
    ob=finish('Lane %s • sedan %02d'%(y,i))
    travel(ob,x,y,0,speed)
for lane,spacing,shift,velocity,sign in [(7.25,10.8,-12.6,1.45,1),(10.1,8.7,-18,.73,1),(13.1,8.15,-15,-1.55,-1)]:
    for i in range(-10,4):
        coupe(i,shift+i*spacing+r(-.72,.72),lane,velocity,sign)
for f,name in [(500,'Lower'),(548,'Ask cut'),(748,'Mirror'),(759,'Reaction'),(833,'End')]:
    s.timeline_markers.new(name,frame=f)
s.frame_set(514)
b.context.preferences.filepaths.save_version=0
# A second lens for the narrow rear windshield above the headrests.
rear=camera.copy()
rear.data=cam.copy()
rear.name='Rear window'
s.collection.objects.link(rear)
rear.animation_data_clear()
rear.rotation_euler=(radians(90),0,radians(-78))
travel(rear,.8,3.2,1.42,-3.45)
rear.data.lens=27
city=b.data.objects['Boulevard • shopfronts and lamps']
other=city.copy()
other.name='Other side of the road'
other.rotation_euler.z=pi
other.location=(-98,7,0)
s.collection.objects.link(other)
for i in range(7):
    coupe(i,11+8.65*i,3.72,-3.31,-1)
    coupe(i,19+9.7*i,.5,-2.87,-1)
begin()
for i in range(15):
    for y in (-2.5,6.15):
        x=-39+i*7.5
        box(x,y,6,.25,.28,.22,pick(lit),24)
        box(x,y,5.56,.225,.25,.22,'FF5F2D',19)
for i in range(130):
    box(r(17,32),r(-7,7),r(.5,6.5),.32,.24,.21,pick(signs),pick([9,16,29,45]))
finish('Rear crossroads')
b.ops.wm.save_as_mainfile(filepath=str(root/'Boulevard.blend'))
if '--rear' in sys.argv:
    s.camera=rear
    s.render.resolution_x=384
    s.render.resolution_y=280
    s.render.filepath='//../work/glass/rear-'
