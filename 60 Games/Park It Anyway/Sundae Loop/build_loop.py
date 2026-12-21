"""Sundae Loop. Blender background script, 1 unit = 1 stud. +Y = Roblox -Z."""
import bpy, math, os, random, sys
from math import pi, sin, cos, radians, sqrt
from mathutils import Vector
from pathlib import Path
out=Path(__file__).resolve().parent
random.seed(77)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.max_bounces=3
scene.cycles.use_denoising=True
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Coastal sky')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.60,.81,1,1)
bg.inputs[1].default_value=1.05
bpy.ops.object.light_add(type='SUN',rotation=(.53,-.42,-.42))
sun=bpy.context.object
sun.data.energy=3.0
sun.data.angle=.15
colors=dict(road='414964',dark='202841',paint='fff5df',butter='ffc044',lemon='ffe97a',pink='ff4880',rose='cd205d',peach='ff9966',red='f43d41',mint='27e5bf',aqua='00a7b5',blue='3268db',lime='b6ef54',grass='65d892',leaf='1bb67d',pine='137c71',sand='ffe6af',cement='b6c9d4',glass='265077',sky='75cff4',cone='d77839',purple='9356d8',water='2ccce3',white='ffffff')
def rgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
mats={}
for name,h in colors.items():
    m=bpy.data.materials.new(name)
    m.diffuse_color=rgb(h)
    m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
    mats[name]=m
groups={}
def group(name):
    global g
    g=name
    if name not in groups:
        groups[name]=bpy.data.collections.new(name)
        scene.collection.children.link(groups[name])
def mesh(name,vs,fs,c):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs)
    me.materials.append(mats[c])
    ob=bpy.data.objects.new(name,me)
    groups[g].objects.link(ob)
    return ob
def move(x,y,u,v,a):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)
def prism(name,pts,z,h,c):
    n=len(pts)
    return mesh(name,[(x,y,k) for k in (z,z+h) for x,y in pts],[list(range(n))[::-1],list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)
def box(x,y,z,w,d,h,c,a=0,name='Trim'):
    return prism(name,[move(x,y,u*w/2,v*d/2,a) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],z,h,c)
def tube(p,q,r,s,c,n=12,name='Post'):
    p,q=Vector(p),Vector(q)
    axis=(q-p).normalized()
    u=axis.orthogonal().normalized()
    v=axis.cross(u)
    vs=[tuple(center+rad*(u*cos(t*2*pi/n)+v*sin(t*2*pi/n))) for center,rad in [(p,r),(q,s)] for t in range(n)]
    return mesh(name,vs,[list(range(n))[::-1],list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)
def disc(x,y,z,r,h,c,n=24,s=None):
    return tube((x,y,z),(x,y,z+h),r,s if s!=None else r,c,n)
def ball(x,y,z,r,c,scale=1,n=12):
    rings=6
    vs=[(x,y,z-r*scale)]
    for j in range(1,rings):
        a=pi*j/rings
        vs.extend((x+r*sin(a)*cos(i*2*pi/n),y+r*sin(a)*sin(i*2*pi/n),z-r*scale*cos(a)) for i in range(n))
    top=len(vs)
    vs.append((x,y,z+r*scale))
    fs=[]
    for i in range(n):
        k=(i+1)%n
        fs.extend([(0,k+1,i+1),(top,top-n+i,top-n+k)])
        for j in range(rings-2):
            l=1+j*n
            fs.append((l+i,l+k,l+k+n,l+i+n))
    mesh('Scoop',vs,fs,c)
def capsule(L,R):
    return [(L*side+R*cos(a),R*sin(a)) for side in [1,-1] for a in [(-pi/2 if side==1 else pi/2)+i*pi/48 for i in range(49)]]
def letters(t,x,y,z,size,c,ground=False,a=0):
    data=bpy.data.curves.new(t,'FONT')
    data.body=t
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.size=size
    data.extrude=.035 if ground else .19
    data.offset=size*.016
    data.resolution_u=4
    data.materials.append(mats[c])
    ob=bpy.data.objects.new(t,data)
    groups[g].objects.link(ob)
    ob.location=(x,y,z)
    ob.rotation_euler=(0 if ground else pi/2,0,a)
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    ob.select_set(False)
group('01 Asphalt')
prism('Loop deck',capsule(185,204),-1,1,'road')
group('02 Infield')
for r,z,c in [(65,.04,'white'),(63,.08,'pink'),(59,.11,'cement'),(54,.16,'grass')]:
    prism('Infield',capsule(185,r),0,z,c)
group('03 Lane paint')
def line(r,z,w,c):
    pts=capsule(185,r)
    for p,q in zip(pts,pts[1:]+pts[:1]):
        dx,dy=q[0]-p[0],q[1]-p[1]
        box((p[0]+q[0])/2,(p[1]+q[1])/2,z,sqrt(dx*dx+dy*dy)+.1,w,.025,c,math.atan2(dy,dx))
for r,w,c in [(146,1,'paint'),(201,3,'mint'),(70,1,'paint')]:
    line(r,.025,w,c)
def arrow(x,y,a,c='paint',k=1):
    prism('Arrow',[move(x,y,u*k,v*k,a) for u,v in [(-6,-4),(1,0),(-6,4),(-2,4),(5,0),(-2,-4)]][::-1],.07,.035,c)
for i in range(20):
    x=-175+i*18
    for side in (-1,1):
        box(x,side*108,.045,9,.55,.025,'cement')
for side in (-1,1):
    for i in range(24):
        a=(i+.5)*pi/24-pi/2
        box(side*(185+108*cos(a)),108*sin(a),.045,7,.6,.025,'cement',side*(a+pi/2))
    for i in range(5):
        a=-pi/2+(i+.5)*pi/5
        arrow(side*(185+92*cos(a)),92*sin(a),side*(a+pi/2),'paint',1.3)
for x in [-152,-129,-106,10,33,56,161]:
    arrow(x,-90,0,'paint')
for x in [-157,-134,-26,-49,159,136]:
    arrow(x,90,pi,'paint')
# Each bay gets a clear apron and a painted park position. Display cars are optional.
def previewCar(x,y,a,c):
    def local(u,v,z,w,d,h,col):
        box(*move(x,y,u,v,a),z,w,d,h,col,a)
    local(0,0,.8,11,5.6,1.85,c)
    local(-.3,0,2.65,6.3,5,1.23,'glass')
    local(-.3,0,3.88,5.6,4.95,.24,c)
    for sign in (-1,1):
        local(5.51,sign*1.8,1.5,.1,1.4,.6,'lemon')
        for u in (-3.45,3.45):
            tube((*move(x,y,u,sign*2.5,a),1),(*move(x,y,u,sign*3,a),1),1,1,'dark',10)
bays=[(-44,-157,0,'mint','01'),(185+157*cos(.56),157*sin(.56),pi/2+.56,'butter','02'),(-185-157*cos(.48),157*sin(.48),pi*1.5-.48,'pink','03')]
for x,y,a,c,num in bays:
    group('04 Bay '+num)
    def lm(u,v):return move(x,y,u,v,a)
    box(x,y,.055,86,26,.06,'dark',a)
    box(x,y,.12,16,17,.025,c,a)
    letters('P',x,y,.19,12,'dark',True,a)
    for k in [-1,1]:
        box(*lm(k*8,0),.15,.7,18,.04,'white',a)
        box(*lm(k*30,-12),.13,22,1,.04,c,a)
    for j in range(3):
        arrow(*lm(-52-j*11,5+j*4),a-.32,c,.85)
    letters(num,*lm(0,-21),.11,11,c,True,a)
    box(*lm(0,-29),0,1.1,1.1,12,'dark',a)
    box(*lm(0,-29),11,19,1.2,10,'dark',a)
    box(*lm(0,-28.3),11.6,17.8,.34,8.8,c,a)
    letters('P '+num,*lm(0,-28),16,6.4,'dark',False,a+pi)
    group('90 Preview only')
    for i,col in zip([-2,-1,1,2],['red','sky','butter','purple']):
        previewCar(*lm((1 if i>0 else -1)*(11.25+(abs(i)-1)*12),0),a,col)
group('05 Crossing')
for i in range(9):
    box(64,113+i*4,.08,29,2,.04,'butter')
for x in [45,83]:
    box(x,129,.075,1.3,37,.04,'lemon')
for x in [103,85,67,49,31]:
    arrow(x,88,pi,'mint')
group('06 Start')
for i in range(16):
    for j in range(2):
        box(-192+4*j,-138+i*4,.09,4,4,.03,'white' if (i+j)%2 else 'dark')
letters('START',-204,-107,.13,11,'white',True,pi/2)
# Signature drive-in and skyline.
group('07 Sundae stand')
X,Y=-93,178
box(X,Y,.1,117,44,.5,'cement')
box(X,Y,.6,94,31,17,'aqua')
box(X,Y,1.2,96,33,4,'pink')
box(X,Y-15.9,6,90,1,10,'glass')
for i in range(11):
    box(X+(i-5)*9,Y-16.6,6,.8,.6,10,'mint')
for i in range(23):
    box(X+(i-11)*4.2,Y-19,14,4.21,9,2.5,'pink' if i%2 else 'paint')
box(X,Y,17,102,39,3,'rose')
box(X,Y,20,102,39,2,'paint')
box(X,Y,22,97,35,1,'pink')
box(X,Y-18,21,75,3,12,'dark')
letters('SUNDAE   LOOP',X,Y-19.65,26.8,8.1,'paint')
for sign in (-1,1):
    for j in range(3):
        ball(X+sign*(32+2*j),Y-19.6,26.8,.65,'butter')
# Cone with contrasting bands, tilted scoops and cherry.
disc(X,Y,23,4,23,'cone',16,15)
for i in range(1,7):
    r=4+i*1.57
    disc(X,Y,23+i*3.3,r+.65,.86,'butter',16,r+1)
disc(X,Y,45,16,3,'butter',24)
for i in range(9):
    ang=i*2*pi/9
    ball(X+13*cos(ang),Y+13*sin(ang),49,4.7,'pink',1.1)
ball(X,Y,53,17,'pink',.85,20)
ball(X+1,Y,64,13.2,'paint',.88,20)
ball(X+3,Y,75,5,'red',1,16)
tube((X+3,Y,77),(X+8,Y,85),.75,.38,'pine')
for i in range(24):
    a=2*pi*i/24
    x,y=X+13.25*cos(a),Y+13.25*sin(a)
    z=64+sin(a*4)*2
    tube((x,y,z),(x-sin(a)*2,y+cos(a)*2,z+1),.42,.42,['mint','pink','cone','butter'][i%4],6)
# Mid-century poles and segmented boundary cushions.
group('08 Edge')
for side in (-1,1):
    for i in range(34):
        x=-181+i*11
        if side>0 and (-155<x<-30 or 27<x<105):continue
        box(x,side*198,.1,10.6,3,3.1,'pink' if i%2 else 'white')
    for i in range(56):
        a=(i+.5)*pi/56-pi/2
        box(side*(185+198*cos(a)),198*sin(a),.1,10.7,3,3.1,'aqua' if i%2 else 'white',side*(a+pi/2))
group('09 Palm grove')
def palm(x,y,h):
    dx=random.uniform(-4,4)
    tube((x,y,0),(x+dx,y,h),1.5,.85,'cone',8)
    x+=dx
    for i in range(8):
        a=2*pi*i/8+dx
        length=h*random.uniform(.35,.62)
        def v(f,w,k):
            return (*move(x,y,length*f,w,a),h+length*k)
        vs=[v(0,0,0),v(.42,0,.32),v(1,0,-.13),v(.52,.20*length,.12),v(.52,-.20*length,.12),v(.5,0,.02)]
        mesh('Frond',vs,[(0,1,3),(1,2,3),(0,4,1),(4,2,1),(0,3,5),(3,2,5),(2,4,5),(4,0,5)],['lime','leaf','pine','grass'][i%4])
    for a in [0,2,4]:
        ball(x+cos(a)*1.4,y+sin(a)*1.4,h-1,1.3,'butter',1,8)
for x,y in [(-166,181),(-23,176),(130,187),(-258,162),(250,162),(363,-32),(-365,-27),(-263,-161),(-119,-183),(53,-187),(211,-176)]:
    palm(x,y,random.randint(23,35))
    palm(x+13,y+4,random.randint(16,23))
for side in (-1,1):
    for x in [-159,-60,40,142]:
        for j in range(5):
            ball(x+7*j,side*46+random.uniform(-3,3),.4,random.uniform(4,7),['leaf','lime','pine'][j%3],.56,8)
group('10 Infield markings')
letters('SUNDAE LOOP',0,5,.26,43,'paint',True)
for i in range(3):
    for sign in [-1,1]:
        arrow(sign*(184+i*16),0,0 if sign>0 else pi,'paint',1.5)
for i,c in enumerate(['pink','paint','butter']):
    box(0,-17-i*3,.24,284-i*17,2,.04,c)
group('11 Island')
prism('Shore',capsule(185,218),-6,5.92,'sand')
# Dummy backdrop stays out of the export.
group('90 Preview only')
box(0,0,-12,3600,3600,6,'water')
for i in range(120):
    x,y=random.uniform(-600,600),random.uniform(-440,440)
    if math.hypot(max(0,abs(x)-185),y)>229:
        box(x,y,-6,random.uniform(4,30),random.uniform(.4,1.6),.14,'sky')
# Append a preview copy of the original Joyride truck without changing its source.
with bpy.data.libraries.load(str(out.parents[1]/'Project Joyride/Blender/joyride_truck.blend')) as (src,dst):
    dst.objects=['Body','Wheel']
body,wheel=dst.objects
for m in set(list(body.data.materials)+list(wheel.data.materials)):
    rgba=tuple(m.diffuse_color)
    m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgba
theta=pi/2-.43
for ob,u,v,z,turn in [(body,0,0,0,0)]+[(wheel.copy(),u,v,1.5,pi if u<0 else 0) for u in (-3.25,3.25) for v in (-4,4)]:
    groups[g].objects.link(ob)
    ob.location=(*move(-103,-124,u,v,theta),z+.1)
    ob.rotation_euler=(0,0,theta+turn)
# Preserve editable mesh components in the source. Batch exported meshes per material per zone.
bpy.ops.object.select_all(action='DESELECT')
for name,col in groups.items():
    if name.startswith('90'):continue
    for ob in col.objects:ob.select_set(True)
scene.render.image_settings.file_format='PNG'
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
def shot(name,p,target,width,res,orth=True):
    cam.location=p
    cam.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if orth else 'PERSP'
    cam.data.ortho_scale=width
    cam.data.lens=width if not orth else 43
    cam.data.clip_end=3500
    scene.render.resolution_x,scene.render.resolution_y=res
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
shot('Overview',(172,-720,773),(0,0,0),865,(1440,860))
shot('Bay',(-136,-111,16),(-54,-150,-3),30,(1240,630),False)
shot('Stand',(3,40,37),(-88,175,37),31,(1080,620),False)
cam.location=(172,-720,773)
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=900
scene.render.resolution_x,scene.render.resolution_y=1440,860
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Sundae Loop.blend'),compress=True)
bpy.ops.object.select_all(action='DESELECT')
export=[]
for name,col in groups.items():
    if name.startswith('90'):continue
    objs=list(col.objects)
    for ob in objs:ob.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=name
    export.append(obj)
    bpy.ops.object.select_all(action='DESELECT')
for ob in export:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Sundae Loop.glb'),use_selection=True,export_format='GLB',export_yup=True)
print('EXPORTED',len(export),sum(len(f.vertices)-2 for ob in export for f in ob.data.polygons),'triangles')
# Ground anchors in Roblox local studs. For a rotated map, transform points and vectors by the same pivot.
import json
def point(x,y):return [round(x,4),0,round(-y,4)]
markers={'start':point(-190,-124),'forward':point(1,0),'crossing':point(64,129),'bypass':point(64,88),'bays':[]}
for x,y,a,c,num in bays:
    slots=[point(*move(x,y,u,0,a)) for u in (-23.25,-11.25,11.25,23.25)]
    markers['bays'].append(dict(number=num,center=point(x,y),forward=point(cos(a),sin(a)),slots=slots))
    assert abs(math.dist(slots[1],slots[2])-11-11.5)<.001
    assert abs(math.dist(slots[0],slots[1])-12)<.001
assert 115/1.75 < 92
assert 88+math.hypot(6.6,12.6)/2 < 111
(out/'anchors.json').write_text(json.dumps(markers,indent=2)+'\n')
