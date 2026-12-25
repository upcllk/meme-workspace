"""Blender 5.3. Run with blender -b -t 8 -P layout.py. Coordinates are in metres."""
import bpy as b, random, json, math, sys
from math import sin, cos, pi, radians as R
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
cfg=json.loads((root/'timing.json').read_text('utf8'))
N=cfg['frames']
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
s.render.fps=24
s.frame_end=N
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=14
s.render.use_sequencer=False
s.view_settings.view_transform='Standard'
s.display.render_aa='FXAA'
sh=s.display.shading
sh.light='STUDIO'
sh.studio_light='paint.sl'
s.view_settings.exposure=.18
sh.color_type='OBJECT'
sh.show_specular_highlight=False
sh.show_object_outline=True
sh.object_outline_color=(.012,.009,.038)
s.world=b.data.worlds.new('Blue hour')
s.world.color=(.024,.032,.104)
random.seed(364)
def layer(name):
    global col
    col=b.data.collections.new(name)
    s.collection.children.link(col)
def rgb(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def place(n,data,p,par=None,rot=(0,0,0),color=None):
    o=b.data.objects.new(n,data)
    col.objects.link(o)
    if par:o.parent=par
    o.location=p;o.rotation_euler=[R(i) for i in rot]
    if color:o.color=rgb(color)
    if data is None:o.empty_display_size=.045
    return o
def null(n,p=(0,0,0),par=None):return place(n,None,p,par)
def key(o,f,p=None,r=None,scale=None):
    for k,v in [('location',p),('rotation_euler',[R(t) for t in r] if r else None),('scale',scale)]:
        if v is not None:
            setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def pos(o,*rows):
    for t,p in rows:key(o,t,p=p)
def rot(o,*rows):
    for t,r in rows:key(o,t,r=r)
def mesh(n,vs,fs,smooth=True):
    m=b.data.meshes.new(n);m.from_pydata(vs,[],fs);m.update()
    if smooth:
        for poly in m.polygons:poly.use_smooth=True
    return m
def rings(n,rows,cyclic=False):
    L=len(rows[0]);K=len(rows)
    return mesh(n,sum(rows,[]),[(a*L+j,a*L+(j+1)%L,((a+1)%K)*L+(j+1)%L,((a+1)%K)*L+j) for a in range(K-1+int(cyclic)) for j in range(L)])
sphere=rings('pearl',[[(cos(i*pi/16)*cos(j*pi/12),cos(i*pi/16)*sin(j*pi/12),sin(i*pi/16)) for j in range(24)] for i in range(-8,9)])
def ball(n,c,p,d,par=None,r=(0,0,0)):
    o=place(n,sphere,p,par,r,c);o.scale=d;return o
def cube(n,c,p,d,par=None,r=(0,0,0),bev=.008):
    x,y,z=d
    m=mesh(n,[(i*x,j*y,k*z) for k in (-1,1) for j in (-1,1) for i in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(2,0,4,6)],False)
    o=place(n,m,p,par,r,c)
    if bev:
        md=o.modifiers.new('piping','BEVEL');md.width=bev;md.segments=3
    return o
def tube(n,c,pts,w,par=None,cyc=False):
    m=b.data.curves.new(n,'CURVE');m.dimensions='3D';m.bevel_depth=w;m.bevel_resolution=2;m.resolution_u=6
    a=m.splines.new('BEZIER');a.bezier_points.add(len(pts)-1)
    for pt,q in zip(a.bezier_points,pts):
        pt.co=q[:3];pt.handle_left_type=pt.handle_right_type='AUTO';pt.radius=q[3] if len(q)>3 else 1
    a.use_cyclic_u=cyc
    return place(n,m,(0,0,0),par,color=c)
def hoop(n,c,p,rad,w,par=None,r=(0,0,0)):
    o=tube(n,c,[(rad*cos(i*pi/6),0,rad*sin(i*pi/6)) for i in range(12)],w,par,True)
    o.location=p;o.rotation_euler=[R(v) for v in r];return o
def star(c,p,w,par,points=4):
    vs=[(0,-w*.28,0)]+[(sin(j*pi/points)*w*(.39 if j%2 else 1),0,cos(j*pi/points)*w*(.39 if j%2 else 1)) for j in range(points*2)]
    return place('Star',mesh('Star',vs,[(0,j+1,(j+1)%(2*points)+1) for j in range(2*points)],False),p,par,color=c)
def strand(n,c,par,pts):
    rows=[[(x+a*cos(j*pi/9),y+d*sin(j*pi/9),z) for j in range(18)] for x,y,z,a,d in reversed(pts)]
    return place(n,rings(n,rows),(0,0,0),par,color=c)
def rod(n,c,a,d,w):
    o=ball(n,c,(0,0,0),(w,w,1))
    # A local mesh with its origin at the shoulder or elbow.
    o.data=sphere.copy()
    for v in o.data.vertices:v.co.z=(v.co.z+1)*.5
    con=o.constraints.new('COPY_LOCATION');con.target=a
    con=o.constraints.new('STRETCH_TO')
    # Stretch To works on local Y.
    for v in o.data.vertices:v.co.y,v.co.z=v.co.z,-v.co.y
    o.scale=(w,1,w);con.target=d;con.rest_length=1;con.volume='NO_VOLUME'
    return o
ink='141434';milk='FFFBFF';gold='FFCF69';blush='FF8E98';skin='FFCFB8'
dark='161C38';navy='283556';blue='577AC6';aqua='79EBFF'
layer('01 • Night ride')
cab=null('Taxi')
cube('Carpet',dark,(0,0,.19),(1.19,1.59,.09),cab)
cube('Headliner','293157',(0,0,1.906),(1.21,1.60,.05),cab,bev=.04)
cube('Rear deck',navy,(0,1.42,.83),(1.17,.145,.34),cab)
cube('Bench',navy,(0,.78,.495),(1.1,.43,.116),cab,bev=.085)
cube('Bench back','384368',(0,1.09,.94),(1.108,.119,.388),cab,(-10,0,0),.09)
door=null('Hinged driver door',(1.173,-1.42,0))
rot(door,(1129,(0,0,0)),(1147,(0,0,-65)),(1157,(0,0,-34)),(1164,(0,0,-52)))
for j in (-1,1):
    for y in [-1.48,.02,1.36]:cube('Pillar',dark,(j*1.163,y,1.36),(.055,.06,.52),cab,bev=.035)
    for y in [-.708,.697]:
        par=door if j==1 and y<0 else cab
        x,y=(0,.71) if par==door else (1.16*j,y)
        cube('Door',navy,(x,y,.63),(.062,.691,.355),par,bev=.04)
        cube('Window sill',dark,(x-.024*j,y,.98),(.07,.675,.028),par,bev=.02)
        cube('Indigo trim',blue,(x-.065*j,y,.89),(.012,.64,.009),par)
        cube('Handle','B0C6E3',(x-.09*j,y-.29,.827),(.03,.095,.018),par)
        cube('Armrest',dark,(x-.081*j,y,.70),(.075,.38,.05),par,bev=.04)
    for y in [-.285,1.18]:
        cube('Headrest',navy,(j*.579,y,1.337),(.214,.098,.145),cab,bev=.078)
        for k in (-1,1):cube('Pin','88A6BD',(j*.579+k*.106,y,1.192),(.015,.015,.09),cab)
    cube('Front cushion',navy,(j*.58,-.715,.48),(.39,.38,.127),cab,bev=.1)
    cube('Front seat','354263',(j*.58,-.36,.89),(.357,.086,.34),cab,(-10,0,0),.075)
    cube('Insert','536090',(j*.58,-.284,.923),(.24,.025,.216),cab,(-10,0,0),.024)
    for k in range(4):cube('Stitch',navy,(j*.58-.15+.10*k,-.258,.925),(.004,.003,.17),cab,(-10,0,0),0)
cube('Console',dark,(0,-.53,.52),(.161,.443,.20),cab,bev=.056)
cube('Dashboard',dark,(0,-1.405,.79),(1.11,.16,.204),cab,bev=.047)
cube('Radio',blue,(0,-1.21,.864),(.17,.024,.072),cab)
hoop('Wheel',ink,(.56,-1.105,.947),.217,.024,cab,(-25,0,0))
cube('Horn',navy,(.56,-1.105,.947),(.193,.023,.033),cab)
ball('Logo',gold,(.56,-1.08,.947),(.034,.018,.034),cab)
for j in (-1,1):
    cube('Door frame',dark,(0,.715,1.824),(.046,.708,.04),door)
    cube('Window bar',dark,(0,.72+j*.65,1.4),(.035,.033,.447),door)
layer('02 • Passing lights and rain')
town=null('Night avenue')
cube('Road','232441',(0,0,.01),(25,145,.02))
palette=['F49984','FFCEAD','7ACFFF','FF637A','FFE6BA','899BFA','675E97','68598D']
for j in (-1,1):
    for k in range(27):
        y=-10+k*3.1
        cube('Building',random.choice(['36376B','2A2D54','52507B','252F60']),(j*5,y,2),(1,1.47,random.uniform(2.2,6)),town,bev=0)
        for h in range(8):
            z=.56+(h//3)*1
            cube('Window',random.choice(palette),(3.96*j,y+(h%3-1)*.92,z),(.015,.20,.224),town,bev=0)
        cube('Lamp',dark,(2.97*j,y,1.3),(.033,.03,1.5),town,bev=0)
        ball('Luminaire','FFDF98',(2.91*j,y,2.37),(.14,.14,.18),town)
        for h in range(6):
            size=random.uniform(.023,.090)
            ball('City lights',random.choice(palette),(j*random.uniform(2.08,3.72),y+random.uniform(-1.5,1.5),random.uniform(.65,2.24)),(size,)*3,town)
for k in range(68):
    size=random.uniform(.024,.087)
    ball('Traffic',random.choice(palette),(random.uniform(-3,3),random.uniform(3,5),random.uniform(.7,2.5)),(size,)*3)
for f in range(1,911,60):key(town,f,(0,(f-1)*.06-60,0))
key(town,910,(0,-5.46,0));key(town,952,(0,-4.13,0));key(town,N,(0,-4.13,0))
for j in (-1,1):
    for k in range(94):
        y=random.uniform(-1.38,1.32);z=random.uniform(1.02,1.87)
        dr=ball('Rain',random.choice(['96BDE4','D6E2FF','7093BB']),(j*1.149,y,z),(.0025,.0027,random.uniform(.006,.039)),None,(13,0,0))
        if j==1 and y<0:dr.parent=door;dr.location=(-.021,y+1.42,z)
        p=dr.location.copy()
        period=random.randint(70,210)
        for f in range(-random.randrange(period),N+period,period):
            key(dr,f,p);key(dr,f+period-1,p+Vector((0,.048,-.24)))

def character(fish):
    actor='大肥鱼' if fish else '哈基米'
    layer('03 • DeepSeek' if fish else '04 • Gemini')
    P=null(actor,(-.603,.714,.594) if fish else (.56,-.68,.59))
    B=null('Body',par=P);H=null('Head',(0,-.034,.759),B)
    hair,light,shadow=('294699','719FF9','203575') if fish else ('7954B6','B792FF','523995')
    coat='203661' if fish else '614494'
    ball('Blouse',coat,(0,0,.315),(.252,.164,.306),B)
    ball('Collar',milk,(0,-.049,.499),(.244,.15,.092),B)
    ball('Shirt',milk,(0,-.117,.355),(.154,.072,.172),B)
    ball('Neck',skin,(0,0,.547),(.084,.084,.112),B)
    for j in [-1,1]:
        ball('Knee',coat,(j*.129,-.24,.059),(.128,.318,.119),P)
        ball('Sock',ink,(j*.129,-.5,-.116),(.096,.107,.24),P)
        ball('Shoe',ink,(j*.129,-.56,-.261),(.107,.16,.074),P)
        ball('Bow',hair if fish else 'FF719D',(j*.055,-.196,.462),(.06,.028,.043),B,(0,-20*j,0))
        if fish:
            for k in range(8):ball('Lace',milk,(j*.16,-.132-.024*sin(k*pi/8),.262+k*.035),(.035,.039,.031),B)
        else:
            cube('Reflector','FFDA60',(j*.175,-.128,.315),(.038,.035,.18),B,(0,j*4,0),.02)
            cube('Hi-vis',milk,(j*.175,-.167,.33),(.038,.009,.03),B)
    star(gold,(0,-.232,.463),.037,B)
    ball('Hair cap',hair,(0,.049,.044),(.303,.26,.304),H)
    ball('Face',skin,(0,-.045,-.006),(.268,.241,.27),H)
    ball('Crown',hair,(0,-.022,.194),(.27,.23,.15),H)
    for j in (-1,1):
        strand('Long hair',shadow,H,[(j*.143,.095,.217,.09,.108),(j*.17,.12,.07,.136,.133),(j*.197,.123,-.193,.126,.116),(j*.249,.159,-.437,.122,.079),(j*.34,.183,-.579,.058,.039),(j*.403,.123,-.56,.001,.001)])
        strand('Fringe',hair,H,[(j*.11,-.096,.295,.069,.065),(j*.168,-.151,.196,.097,.089),(j*.223,-.144,.077,.060,.072),(j*.24,-.137,-.104,.049,.047),(j*.21,-.172,-.207,.026,.022),(j*.157,-.202,-.237,.001,.001)])
        tube('Glow',light,[(j*.201,-.222,.182,.05),(j*.246,-.195,.088),(j*.255,-.19,-.008,.03)],.009,H)
        if fish:
            ball('Ribbon',shadow,(j*.255,-.061,.168),(.112,.064,.052),H,(0,-j*26,0))
            for q in range(3):
                ball('Fin',milk if q==2 else light,(j*(.327-.02*q),-.042,.084-.027*q),(.091-.014*q,.032,.024),H,(0,j*(10-10*q),0))
            star('FFF5BD',(j*.269,-.13,.157),.063,H,5)
        else:
            strand('Cat ear',shadow,H,[(j*.27,.012,.434,.002,.003),(j*.235,0,.349,.048,.039),(j*.178,.024,.199,.116,.095)])
            strand('Inner ear','FF9FB8',H,[(j*.259,-.02,.39,.001,.001),(j*.232,-.046,.309,.029,.027),(j*.199,-.058,.242,.059,.043)])
            star(gold,(j*.235,-.169,.184),.073,H)
        ball('Cheek','FFA59F',(j*.154,-.233,-.069),(.048,.009,.018),H,(0,0,32*j))
        for k in range(3):
            ball('Flush','F58585',(j*(.137+k*.013),-.253+k*.008,-.07),(.003,.005,.009),H,(0,18,0))
    if fish:
        for i in range(-6,7):
            a=i*.206
            ball('Maid frill',milk,(.286*sin(a),.015,.038+.317*cos(a)),(.068,.069,.061+.012*(i%2)),H,(0,i*11,0))
        tube('Navy band',shadow,[(.29*sin(i*.23),-.058,.022+.311*cos(i*.23)) for i in range(-5,6)],.018,H)
    else:
        tube('Ahoge',light,[(-.07,0,.306),(-.012,-.02,.444),(.091,0,.445),(.093,0,.398,.1)],.016,H)
    for j in [-1,0,1]:
        x=j*.106
        strand('Bangs',hair,H,[(x*.38,-.067,.318,.023,.035),(x*.81,-.177,.244,.091,.078),(x,-.209,.164,.087,.069),(x*1.18+.023,-.246,.094,.046,.034),(x*1.40+.047,-.276,.027+abs(j)*.024,.001,.002)])
        ball('Hair shine',light,(x*.92,-.266+abs(j)*.01,.189),(.027,.006,.009),H,(0,16,0))
    eyes=[];brows=[];looks=[]
    for j in [-1,1]:
        e=null('Blink',(.098*j,-.260,-.001),H);e.rotation_euler.z=R(j*21);e.scale.y=.58;eyes.append(e)
        ball('Lashes',ink,(0,-.002,.005),(.062,.014,.074),e)
        ball('Sclera',milk,(0,-.009,-.002),(.059,.015,.068),e)
        tube('Liner',ink,[(-j*.054,-.016,.033,.2),(0,-.016,.069),(j*.046,-.016,.057),(j*.081,-.012,.061,.08)],.009,e)
        g=null('Look',(0,-.025,0),e);looks.append(g)
        iris='3563C9' if fish else ('FF9752' if j<0 else 'E0419D')
        ball('Iris',iris,(0,0,0),(.042,.009,.06),g)
        ball('Iris glow',aqua if fish else 'FFE295',(0,-.007,-.029),(.034,.005,.026),g)
        ball('Pupil',ink,(0,-.012,.012),(.027,.006,.042),g)
        ball('Glint',milk,(-.013,-.018,.031),(.015,.006,.017),g)
        ball('Catchlight',milk,(.019,-.02,-.022),(.007,.004,.009),g)
        br=null('Brow',(j*.102,-.269,.088),H);brows.append(br)
        tube('Expression',shadow,[(-j*.053,-.01,-.003,.6),(0,-.004,.005),(j*.053,.019,-.001,.25)],.008,br)
    mouth=ball('Speech','78244A',(0,-.263,-.118),(.036,.009,.005),H)
    for row in cfg['lines']:
        if row['actor']!=actor:continue
        start=row['start']+1
        key(mouth,start-1,scale=(.033,.009,.004))
        for i,env in enumerate(row['mouth']):
            v=env*(.68+.32*math.sin(i*1.46))
            if row['i'] in (5,7,13,20):v*=1.46
            key(mouth,start+i,scale=(.029+.018*v,.013,.004+.030*v))
        key(mouth,row['end']+1,scale=(.034,.01,.004))
    for e in eyes:
        for t in ([63,166,249,425,509,551,650,750,939,1039,1107,1194] if fish else [98,226,369,469,633,802,908,1034,1128,1247]):
            for k,z in [(-3,1),(0,.075),(2,.075),(5,1)]:key(e,t+k,scale=(1,.58,z))
    for j,br in zip([-1,1],brows):
        for t,v in ([(1,.34),(248,.34),(263,-1),(491,-.7),(508,.43),(547,.32),(559,.02),(744,.3),(755,-1),(900,-.64),(954,.31),(987,-.91),(1045,.36),(1198,.33),(1208,-1.2)] if fish else [(1,0),(344,0),(374,-.42),(426,0),(741,.2),(830,.02),(848,-.46),(919,0),(1245,.3)]):
            key(br,t,r=(0,j*24*v,0))
    for g in looks:
        for t,x,z in ([(1,-.014,-.006),(99,-.014,-.006),(119,-.012,.004),(246,-.012,0),(262,.012,.003),(493,.01,0),(514,-.014,-.004),(543,-.014,-.004),(550,.016,0),(676,.014,0),(682,-.015,0),(716,-.011,0),(727,.016,.001),(958,.012,0),(980,-.016,0),(1022,.015,0),(1063,.013,0),(1079,.01,-.013),(1112,.01,-.013),(1129,.015,.001)] if fish else [(1,0,0),(57,0,0),(62,-.014,.009),(76,0,0),(205,0,0),(212,-.015,.008),(244,-.015,.008),(263,0,0),(714,0,0),(729,-.011,.01),(760,0,0),(1031,0,0),(1043,-.015,.004),(1228,0,0),(1243,0,.01),(1252,0,-.002)]):
            key(g,t,p=(x,-.025,z))
    hands=[];elbows=[]
    for j in [-1,1]:
        A=null('Shoulder',(j*.196,-.007,.408),B)
        ball('Puff',coat,(0,0,0),(.101,.103,.117),A)
        E=null('Elbow',(j*.268,-.107,.186),P)
        W=null('Wrist',(j*.19,-.34,.176),P)
        rod('Arm',coat,A,E,.082)
        ball('Elbow',coat,(0,0,0),(.066,)*3,E)
        rod('Sleeve',milk if fish else coat,E,W,.063)
        ball('Hand',skin,(0,0,0),(.064,.066,.071),W)
        ball('Thumb',skin,(-j*.041,-.016,.024),(.032,.038,.043),W)
        hands.append(W);elbows.append(E)
    return P,B,H,hands,elbows
F,B,H,(L,D),(EL,ED)=character(True)
G,T,J,(U,V),(EU,EV)=character(False)

# Character blocking. Positive X is the driver's side. Coordinates are local to each seat.
rot(B,(1,(-4,-5,0)),(243,(-4,-5,0)),(261,(3,4,17)),(279,(-6,6,19)),(330,(-8,10,17)),(355,(-3,9,17)),(431,(-2,6,20)),(444,(-10,9,16)),(491,(-4,5,16)),(520,(-4,-5,0)),(545,(-4,-5,0)),(570,(-4,7,19)),(666,(-9,13,37)),(693,(-14,19,7)),(743,(-14,19,7)),(755,(4,1,11)),(770,(-9,12,28)),(831,(-6,8,28)),(916,(-3,4,15)),(938,(-10,2,12)),(950,(-3,0,8)),(983,(-3,-6,-16)),(1025,(-6,10,22)),(1060,(-5,8,23)),(1078,(-14,22,25)),(1112,(-8,11,22)),(1179,(-5,14,32)),(1201,(-6,14,30)),(1215,(-14,17,36)),(1239,(-10,18,36)))
rest=(-3,-8,-11)
rot(H,(1,rest),(60,(-5,-8,-11)),(116,rest),(158,(-2,-7,-10)),(203,rest),(244,rest),(260,(7,1,18)),(269,(1,2,13)),(292,(-6,-7,-10)),(316,(2,5,21)),(342,(0,3,19)),(394,(-6,-6,12)),(435,(0,0,13)),(445,(-9,-3,7)),(461,(0,2,16)),(489,(0,0,16)),(502,(-7,-6,12)),(523,rest),(544,rest),(556,(6,3,26)),(583,(-3,1,17)),(632,(3,4,28)),(664,(-5,9,34)),(697,(-11,-3,-20)),(719,(-5,0,-17)),(733,(3,3,26)),(748,(3,3,27)),(758,(9,-8,17)),(785,(-5,5,10)),(807,(3,-3,21)),(827,(-4,3,9)),(917,(0,2,14)),(941,(-6,0,12)),(975,(0,-3,-26)),(1000,(2,0,-29)),(1025,(-3,0,16)),(1053,(0,3,19)),(1078,(-16,1,2)),(1106,(-12,2,5)),(1121,(6,5,26)),(1198,(0,5,18)),(1219,(-6,-4,11)),(1240,(2,4,22)))
cheek=(-.213,-.264,.594);lap=(-.202,-.324,.184)
pos(L,(1,cheek),(245,cheek),(266,lap),(491,lap),(522,cheek),(550,cheek),(573,lap),(757,lap),(788,(-.195,-.418,.351)),(829,lap))
pos(EL,(1,(-.361,-.152,.286)),(246,(-.361,-.152,.286)),(265,(-.27,-.106,.202)),(490,(-.27,-.106,.202)),(522,(-.361,-.152,.286)),(551,(-.361,-.152,.286)),(570,(-.27,-.106,.202)))
hold=(.349,-.377,.414);down=(.182,-.341,.181)
pos(D,(1,down),(247,down),(267,hold),(290,hold),(314,(.385,-.36,.452)),(351,hold),(393,(.324,-.383,.36)),(438,(.32,-.37,.33)),(451,hold),(488,hold),(512,down),(1058,down),(1079,(.596,-.556,.472)),(1086,(.596,-.556,.472)),(1110,(.324,-.332,.375)),(1198,(.324,-.332,.375)),(1215,(.435,-.443,.515)),(1241,(.34,-.349,.332)))
pos(ED,(1,(.263,-.13,.204)),(250,(.263,-.13,.204)),(270,(.363,-.112,.268)),(490,(.36,-.116,.28)),(514,(.26,-.131,.16)),(1058,(.26,-.131,.16)),(1078,(.464,-.231,.344)),(1118,(.3,-.15,.253)))
rot(T,(1,(0,0,0)),(918,(0,0,0)),(939,(-6,0,0)),(955,(0,0,0)),(1029,(0,0,0)),(1061,(2,-8,-58)),(1080,(3,-14,-89)),(1101,(1,-10,-64)),(1126,(1,-10,-64)),(1136,(1,-2,0)),(1145,(-8,14,82)),(1162,(-4,18,219)),(N,(-4,18,221)))
rot(J,(1,(0,0,0)),(56,(0,0,0)),(67,(4,0,-8)),(83,(0,0,0)),(205,(0,0,0)),(219,(-2,-4,-9)),(241,(1,3,-6)),(275,(0,0,0)),(360,(0,0,0)),(385,(3,-4,-14)),(410,(-1,5,-7)),(429,(2,0,-12)),(480,(-4,1,-9)),(496,(1,-5,-7)),(510,(0,0,0)),(612,(0,4,-11)),(660,(-3,0,-6)),(709,(0,0,0)),(735,(1,-9,-15)),(761,(0,0,0)),(838,(2,-4,-17)),(889,(-2,5,-8)),(916,(1,0,-5)),(955,(-5,0,0)),(967,(0,0,0)),(1020,(0,0,-9)),(1044,(0,-4,-48)),(1082,(-1,6,-36)),(1112,(3,-4,-32)),(1126,(3,-4,-39)),(1136,(-5,0,0)),(1147,(2,2,32)),(1162,(3,7,53)),(1171,(-2,4,57)),(1203,(1,9,52)),(1238,(2,5,54)),(1246,(7,-6,51)),(1255,(-3,1,55)),(1268,(2,1,55)))
pos(G,(1,(.56,-.68,.59)),(1131,(.56,-.68,.59)),(1147,(1.18,-.655,.673)),(1153,(1.59,-.522,.748)),(1165,(1.364,-.50,.666)),(N,(1.364,-.50,.666)))
wheel=(-.205,-.426,.409)
pos(U,(1,wheel),(717,wheel),(736,(-.095,-.27,.405)),(750,(-.095,-.27,.405)),(769,wheel),(926,wheel),(951,(-.274,.01,.179)),(966,(-.262,-.44,.308)),(1034,(-.262,-.44,.308)),(1062,(-.477,.213,.395)),(1079,(-.545,.778,.488)),(1086,(-.545,.778,.488)),(1108,(-.408,.228,.292)),(1132,(-.175,-.292,.215)),(1158,(-.17,.213,.259)))
pos(EU,(1,(-.283,-.093,.215)),(1037,(-.283,-.093,.215)),(1064,(-.397,.038,.29)),(1079,(-.421,.424,.373)),(1085,(-.421,.424,.373)),(1112,(-.295,.045,.229)),(1159,(-.186,.178,.197)))
pos(V,(1,(.206,-.411,.411)),(951,(.206,-.411,.454)),(973,(.307,-.094,.35)),(1129,(.336,-.19,.268)),(1146,(.438,-.183,.239)),(1162,(-.22,.182,.337)))
pos(EV,(1,(.279,-.096,.215)),(1128,(.279,-.096,.215)),(1162,(.041,.039,.123)))
layer('05 • Fare and keys')
phone=null('Phone')
for f in [1,247,267,290,314,351,393,438,451,488,512]:
    s.frame_set(f)
    key(phone,f,Vector((-.603,.714,.594))+D.location+Vector((.044,-.066,.046)),(83,0,0) if f in (1,247,512) else (-4,6 if f==314 else -7,18))
cube('Case',ink,(0,0,0),(.096,.017,.155),phone,bev=.016)
cube('Map','E6F3FF',(0,-.019,0),(.084,.004,.138),phone,bev=.004)
for j in range(-2,3):
    cube('Street','A1C4DF',(0,-.024,j*.04),(.08,.001,.002),phone,(0,12,0),0)
for j,c in [(-1,'0065F0'),(1,'FF315A')]:
    tube('Opposite directions',c,[(0,-.031,-.079),(0,-.031,-.024),(.058*j,-.031,.013),(.059*j,-.031,.07)],.006,phone)
    ball('Pin',c,(.059*j,-.032,.071),(.015,.006,.016),phone)
ball('Pin',ink,(0,-.033,-.08),(.013,.005,.013),phone)
keys=null('Ignition key')
for f in [1,970,1034,1062,1079,1086,1110,1198,1215,1241]:
    s.frame_set(f)
    pt=G.location+U.location if f<1086 else F.location+D.location
    if f==1:pt=Vector((.46,-1.26,.784))
    key(keys,f,pt+Vector((-.012,-.024,-.071)),(0,13 if f==1062 else -9,-48))
hoop('Keyring',gold,(0,0,0),.046,.009,keys)
cube('Fob',gold,(0,0,-.076),(.039,.016,.047),keys,bev=.012)
star(ink,(0,-.019,-.077),.029,keys)
cube('Key','CBD9EC',(0,0,-.161),(.014,.009,.038),keys)
cube('Tooth','CBD9EC',(.012,0,-.189),(.018,.01,.009),keys)

belt=tube('Seat belt','18213A',[(.316,.108,.589),(.17,-.178,.485),(-.035,-.208,.32),(-.274,-.125,.066)],.028,T)
key(belt,944,scale=(1,)*3);key(belt,949,scale=(.001,)*3)

layer('06 • Coverage')
def shot(name,first,p,t,lens,move=None):
    d=b.data.cameras.new(name);d.lens=lens;d.clip_start=.018
    c=place(name,d,p)
    def aim(f,p,t,l):
        c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        c.keyframe_insert(data_path='location',frame=f);c.keyframe_insert(data_path='rotation_euler',frame=f)
        d.lens=l;d.keyframe_insert(data_path='lens',frame=f)
    aim(first,p,t,lens)
    if move:aim(*move)
    s.timeline_markers.new(name,frame=first).camera=c
    return c
def rainy(f,end):
    return shot('Rain '+str(f),f,(-.472,-.192,1.433),(-.996,.59,1.336),18,(end,(-.493,-.185,1.405),(-.953,.62,1.338),21))
first=rainy(1,203)
def driver(f,lens=29):
    return shot('Driver '+str(f),f,(.203,-1.486,1.455),(.54,-.68,1.368),lens*.64)
def back(f,lens=28):
    return shot('Passenger '+str(f),f,(.068,-.49,1.337),(-.428,.65,1.301),lens*.91)
mirror=shot('Mirror glance',207,(.454,-1.402,1.408),(.547,-.70,1.376),38)
for j in [-1,1]:
    cube('Mirror surround',dark,(0,j*.029,-.093),(.051,.014,.0015),mirror,bev=.001)
    cube('Chrome lip','8BA0C6',(0,j*.016,-.093),(.039,.00045,.0016),mirror,bev=.0003)
    cube('Mirror ends',dark,(j*.044,0,-.093),(.005,.021,.0015),mirror,bev=.001)
    cube('Trim','8BA0C6',(j*.039,0,-.093),(.00045,.016,.0016),mirror,bev=.0003)
for f,q in [(206,.0001),(207,1),(218,1),(219,.0001)]:key(mirror,f,scale=(q,)*3)
driver(219,31)
back(249,28)
shot('Map',288,(-.071,-.208,1.151),(-.18,.263,1.062),30)
back(322,33)
driver(359,29)
back(436,43)
driver(470,35)
rainy(501,551)
back(552,31)
driver(606,27)
shot('Empty seat',668,(.061,-1.33,1.533),(-.48,-.16,1.159),20,(713,(.011,-1.27,1.481),(-.333,.435,1.261),28))
driver(724,25)
back(749,39)
driver(834,29)
shot('Brakes',925,(.02,-1.549,1.484),(.285,-.175,1.194),16)
back(969,30)
shot('My place',1037,(-.045,-1.172,1.384),(.48,-.742,1.334),21)
shot('Keys',1062,(-.196,-.163,1.22),(.009,.144,.99),18)
shot('Shift change',1092,(-.174,-.401,1.352),(.448,-.72,1.277),19)
shot('Door',1128,(-.114,-1.055,1.438),(.836,-.676,1.307),18,(1165,(.073,-.832,1.414),(1.146,-.578,1.342),31))
back(1206,42)
last=shot('Half past',1239,(.216,-.734,1.408),(1.149,-.587,1.384),31)
cut=cube('Cut to black','000000',(0,0,-.04),(.04,.04,.001),last,bev=0)
key(cut,N-2,scale=(.000001,)*3)
key(cut,N-1,scale=(1,)*3)
s.camera=first
s.frame_set(1)
seq=s.sequence_editor_create()
au=seq.strips.new_sound('Dialogue • Rain • Keys',str(root/'Mix.wav'),1,1)
b.ops.file.pack_all()
au.sound.filepath='//Mix.wav'
for screen in b.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
            v.shading.type='SOLID';v.shading.light='STUDIO';v.shading.color_type='OBJECT';v.shading.show_object_outline=True;v.shading.show_specular_highlight=False
s.render.filepath='//../work/frames/'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'RainPool.blend'),relative_remap=False)
if '--' in sys.argv:
    s.render.resolution_percentage=50
    for name in sys.argv[sys.argv.index('--')+1:]:
        s.frame_set(int(name));s.render.filepath=str(root.parent/'work'/(name+'.png'))
        b.ops.render.render(write_still=True)
