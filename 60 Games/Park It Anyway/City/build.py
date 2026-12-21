"""Cross-town. Run with Blender 5.2 --background --factory-startup --python build.py
Blender X, Y, Z = Roblox X, -Z, Y, in studs. Never contacts Studio.
"""
import bpy, os, math, random, json, sys, gzip, base64, struct
from pathlib import Path
from math import sin,cos,pi,atan2,hypot,sqrt
from mathutils import Vector, Matrix
out=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(341)
C=dict(ink='17223b',char='31394b',asphalt='474958',black='151a27',seam='393e49',zebra='eee8dc',white='fff9eb',
       red='f43536',rose='d72848',orange='ff7026',gold='ffb21a',cream='ffe0a1',green='22c88d',lime='afd34a',
       teal='0ebcbb',aqua='5ee1ee',cyan='25bbfd',navy='185091',sky='77bde1',blue='336aea',ocean='165f93',
       glass='254766',light='c0ecfb',concrete='aba8a4',curb='ddd4bf',stone='c8bcac',steel='476783',
       sand='d49c63',peach='ffae6e',wood='954930',brick='bd553c',violet='7651d0',pink='fc4980',
       darkgreen='147462',leaf='349a55',grass='82ba58',moss='448b52',yellow='ffe554',signal='ffde62')
pal=list(C.values())
def lin(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
meshes={}
nodes=[]
walls=[]
ramps=[]
spawns=[]
bays=[]
origin=(0,0,0,0)
def frame(x=0,y=0,z=0,a=0):
    global origin
    origin=(x,y,z,a)
def tr(x,y,z):
    X,Y,Z,a=origin
    return (X+x*cos(a)-y*sin(a),Y+x*sin(a)+y*cos(a),Z+z)
def part(key):
    global keynow,V,F,P
    keynow=key
    V,F,P=meshes.setdefault(key,([],[],[]))
    frame()
def geo(v,f,c):
    i=len(V)
    V.extend(tr(*p) for p in v)
    F.extend(tuple(i+j for j in face) for face in f)
    P.extend([c]*len(f))
def slab(x,y,z,w,d,h,c,a=0,rise=0):
    u,v=w*.5,d*.5
    pts=[(x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a),z+(j+v)*rise/d) for i,j in [(-u,-v),(u,-v),(u,v),(-u,v)]]
    if keynow in ('Roads','Sidewalks') and h<.1:
        face([(xx,yy,zz+h) for xx,yy,zz in pts],c)
        return
    geo(pts+[(i,j,k+h) for i,j,k in pts],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
b=slab
def face(pts,c):geo(pts,[tuple(range(len(pts)))],c)
def tube(p,q,r,c,n=8,r2=None):
    p,q=Vector(p),Vector(q)
    k=(q-p).normalized()
    u=k.orthogonal().normalized()
    v=k.cross(u)
    coords=[a+t*(cos(i*2*pi/n)*u+sin(i*2*pi/n)*v) for a,t in ((p,r),(q,r if r2 is None else r2)) for i in range(n)]
    geo(coords,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)
def cyl(x,y,z,r,h,c,n=12,r2=None):tube((x,y,z),(x,y,z+h),r,c,n,r2)
def ball(x,y,z,r,c,scale=1):
    pts=[(x,y,z-r*scale),(x,y,z+r*scale)]
    for k in range(2):
        for i in range(6):
            a=(i+k*.5)*pi/3
            pts.append((x+r*cos(a),y+r*sin(a),z+(k-.5)*r*scale))
    fs=[]
    for i in range(6):
        j=(i+1)%6
        fs.extend([(0,2+j,2+i),(1,8+i,8+j),(2+i,2+j,8+i),(8+i,2+j,8+j)])
    geo(pts,fs,c)
def wall(x,y,w,d,base=0,top=400):
    walls.append([x,y,w,d,base,top])
def place(key,x,y,z=0,a=0):
    nodes.append([key,x,y,z,a])
# Geometry for readable dimensional shop and wayfinding signs. Front is local -Y.
def sign(t,x,y,z,size,c):
    cu=bpy.data.curves.new('glyph','FONT')
    cu.body=t
    cu.size=size
    cu.align_x='CENTER'
    cu.align_y='CENTER'
    cu.resolution_u=2
    cu.offset=.012*size
    ob=bpy.data.objects.new('glyph',cu)
    bpy.context.scene.collection.objects.link(ob)
    me=ob.to_mesh()
    me.calc_loop_triangles()
    geo([(x+p.co.x,y,z+p.co.y) for p in me.vertices],[tuple(f.vertices) for f in me.loop_triangles],c)
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(cu)
# Reusable street props. Every movable object has its own ground pivot.
for i,col in enumerate(['gold','red','blue','teal','white','violet']):
    part('car'+str(i))
    b(0,0,.68,5.6,11,1.62,col)
    b(0,0,1.95,5.5,10.7,.52,col)
    b(0,-.18,2.47,5,5.95,1.28,'glass')
    b(0,-.18,3.75,5.12,6.1,.26,col)
    for s in [-1,1]:
        b(s*2.52,-.6,2.45,.14,.28,1.32,col)
        b(s*2.96,2.2,2.35,.65,.52,.38,col)
        b(0,5.51*s,.78,5.3,.18,.34,'char')
        b(0,5.62*s,1.12,1.55,.1,.64,'white')
        for t in [-1,1]:
            b(t*1.91,5.54*s,1.76,1.43,.1,.52,'cream' if s>0 else 'red')
            tube((s*2.38,t*3.64,1),(s*2.94,t*3.64,1),1.02,'black',12)
            tube((s*2.94,t*3.64,1),(s*3,t*3.64,1),.53,'curb',10)
    if i==0:
        b(0,0,4,2.1,.98,.79,'yellow')
        for j in range(9):
            for s in (-1,1):b(2.81*s,j*.72-3,1.55,.05,.7,.38,'ink' if j%2 else 'white')
part('bench')
for i in range(4):b(0,i*.65-1,1.57,8,.59,.25,'sand')
for i in range(3):b(0,1,2.2+i*.66,8,.28,.57,'wood')
for s in (-1,1):
    b(s*3,0,0,.43,1.9,1.64,'ink')
    b(s*3,1.18,1.45,.38,.37,2.56,'ink')
part('lamp')
cyl(0,0,0,.79,2,'ink')
cyl(0,0,2,.37,15,'char',8,.24)
tube((0,0,17),(0,-2,19),.25,'char')
b(0,-3.9,18.8,.56,4,.46,'char')
b(0,-6,18.3,1.85,4,.84,'ink')
b(0,-6,18.1,1.53,3.4,.26,'cream')
part('hydrant')
cyl(0,0,0,.69,2.5,'red')
cyl(0,0,2.4,.85,.25,'rose')
cyl(0,0,2.64,.77,.46,'red',10,.45)
tube((-1,0,1.6),(1,0,1.6),.42,'red')
for i,col in enumerate(['lime','green','orange']):
    part('tree'+str(i))
    cyl(0,0,0,.75,8,'wood',7,.53)
    for s in (-1,1):
        tube((0,0,4),(s*3,0,9),.39,'wood',6)
        ball(s*2.9,0,10,4,'leaf' if not i else ['lime','darkgreen','red'][i],1.12)
    ball(.1,0,13,5.1,col,1.19)
part('news')
b(0,0,0,10,5.4,6.9,'darkgreen')
b(0,0,6.9,11.6,6.6,1.42,'green')
sign('NEWS',0,-3.34,7.58,1.47,'white')
for i in range(5):
    for j in range(3):
        x=(i-2)*1.8
        b(x,-2.81,1.3+j*1.76,1.52,.2,1.59,'white')
        b(x,-2.95,2.42+j*1.76,1.3,.06,.35,['red','ink','blue','ink','orange'][i])
        b(x-.2,-2.95,1.57+j*1.76,.71,.06,.66,'steel')
for j in (1.1,2.86,4.62):b(0,-3,j,10,.9,.19,'ink')
part('crate')
b(0,0,0,3.5,3.5,3.5,'sand')
for h in (.18,2.97):b(0,0,h,3.65,3.65,.33,'wood')
for x in (-1.4,1.4):b(x,0,0,.26,3.76,3.5,'cone' if 'cone' in C else 'wood')
part('cone')
b(0,0,0,2,2,.3,'ink')
cyl(0,0,.3,.85,2.6,'orange',8,.12)
cyl(0,0,1.4,.59,.57,'white',8,.41)
part('dummy')
for s in (-1,1):
    b(.54*s,0,0,.96,1,2,'navy')
    b(1.5*s,0,2,.88,1,1.99,'yellow')
b(0,0,2,2,1,2,'orange')
b(0,0,3.25,2.08,1.08,.26,'lemon' if 'lemon' in C else 'white')
cyl(0,0,4,.8,1.42,'yellow',10)
cyl(0,0,5.18,.98,.25,'gold',10)
cyl(0,0,5.4,.76,.44,'gold',10,.43)
for x in (-.3,.3):b(x,-.76,4.72,.12,.12,.24,'ink')
part('signal')
cyl(0,0,0,.47,20,'ink')
b(0,-7,19.6,.54,15,.53,'char')
tube((0,0,16),(0,-8,19.8),.2,'char')
for q in (-14,-7):
    b(0,q,15.2,1.78,1.74,4.5,'gold')
    for j in range(3):
        tube((-.89,q,18.9-j*1.42),(-1.1,q,18.9-j*1.42),.56,['rose','ink','green'][j],8)
part('parasol')
cyl(0,0,0,.26,8,'ink')
for i in range(10):
    a=i*pi/5
    face([(0,0,9),(5*cos(a),5*sin(a),7),(5*cos(a+pi/5),5*sin(a+pi/5),7)],'cream' if i%2 else 'red')
b(0,0,0,5,3,3,'gold')
b(0,0,3,5.6,3.4,.26,'white')
# Ground, streets and highway markings.
part('Roads')
b(0,0,-1,1280,1280,1,'asphalt')
for axis in (0,1):
    for j in range(-2,3):
        for i in range(-2,2):
            X,Y=(i+.5)*260,j*260
            if axis:X,Y=Y,X
            frame(X,Y,0,pi/2*axis)
            for s in (-1,1):
                b(0,1.1*s,.025,160,.47,.03,'gold')
                b(0,37*s,.022,162,.48,.03,'zebra')
                for k in range(-4,5):b(k*18,18*s,.03,8,.38,.02,'zebra')
                for k in range(-6,7):
                    b(s*88,k*5.8,.032,8,2.05,.04,'zebra')
                b(80*s,-17*s,.024,1.38,33,.035,'white')
                for u in (-1,1):
                    x,y=s*64,u*26
                    b(x,y,.04,7,.8,.04,'white')
                    for v in (-1,1):b(x-s*2,y+v,.04,4,.91,.04,'white',v*s*.64)
            if not (axis and j==0):
                for t in (-1,1):b(0,32*t,.025,72,8,.02,'seam')
# Paving, rounded corners and cross-block routes
def pave(x,y,w,d,col='concrete',z=.33):
    a=min(8,w*.25,d*.25)
    pts=[(x+u*(w/2-i),y+v*(d/2-k),z) for u,v,i,k in [(1,-1,a,0),(1,-1,0,a),(1,1,0,a),(1,1,a,0),(-1,1,a,0),(-1,1,0,a),(-1,-1,0,a),(-1,-1,a,0)]]
    face(pts,col)
    for i in range(8):
        p,q=pts[i-1],pts[i]
        face([(p[0],p[1],0),(q[0],q[1],0),q,p],'curb')
part('Sidewalks')
for x in (-390,-130,130,390):
    for y in (-390,-130,130,390):
        pave(x,y,182,182)
        for axis in range(4):
            frame(x,y,0,axis*pi/2)
            for i in range(-6,7):b(12*i,-84,.335,.12,12,.02,'stone')
            b(0,-90,.34,166,1.6,.055,'curb')
            frame()
# Buildings use wall ribbons and paired facade modules. Keep entrances at street level.
shops=[('PIZZA','red'),('ARCADE','violet'),('MOTORS','blue'),('TACOS','orange'),('DELI','green'),('CAFE','rose'),('HOTEL','navy'),('RECORDS','pink'),('NOODLES','red'),('DINER','aqua'),('MARKET','darkgreen'),('SPORT','navy')]
def block(x,y,w,d,h,style=0,title=None):
    part('Building %d %d'%(x,y))
    wall(x,y,w,d)
    base=R.choice(['peach','brick','wood','stone','sand','rose','cream']) if style==0 else ['steel','light','navy','glass','curb'][style]
    glass=R.choice(['ocean','steel','glass','navy']) if style!=1 else 'glass'
    b(x,y,.2,w,d,h,base)
    b(x,y,h,w+2,d+2,1.8,'curb' if style!=1 else 'ink')
    b(x,y,h+1.8,w-3,d-3,.4,'char')
    b(x,y,h+2,w*.43,d*.33,6,'steel')
    for i in (-1,1):
        b(x+w*.3*i,y,h+2,7,9,4,'concrete')
        cyl(x+w*.3*i,y,h+6,2.8,.44,'char')
    if h>119:
        b(x,y,h+2,w*.66,d*.64,11,glass)
        b(x,y,h+13,w*.7,d*.68,1.8,'light')
        cyl(x,y,h+14,.72,22,'steel')
        cyl(x,y,h+35,.84,2,'red')
    elif R.random()<.38:
        for i in (-4,4):
            b(x+i,y,h+2,.9,10,6,'ink')
        cyl(x,y,h+8,7,10,'wood')
        for z in (8,12,17):cyl(x,y,h+z,7.2,.45,'char')
        cyl(x,y,h+18,8,4,'steel',12,.25)
    for side in range(4):
        a=side*pi/2
        W,D=(w,d) if side%2==0 else (d,w)
        frame(x,y,0,a)
        k=-D*.5
        b(0,k-.27,.5,W-1,1,14.8,'ink')
        b(0,k-.82,1.6,W-4,.2,11.6,glass)
        b(0,k-1.11,.6,8,.35,9.8,'ink')
        for s in (-1,1):
            b(s*1.88,k-1.34,1.2,3.32,.25,8.7,'steel')
            b(s*.55,k-1.61,4.5,.3,.31,2,'cream')
            for j in range(2):
                u=(9.2+j*7)*s
                b(u,k-1.18,4,4.3,.17,4.3,'cream' if j==1 else 'teal')
                b(u,k-1.29,6.84,3.6,.16,.86,'red' if j==1 else 'navy')
                b(u,k-1.3,4.8,2.6,.13,.41,'char')
        for j in range(1,int(W/8)):
            b(-W/2+j*8,k-1,1,.45,.48,12,'steel')
        b(0,k-.88,15.6,W+1.9,2.7,1.7,'curb')
        if style==0:
            for j in range(int((h-18)/10)):
                z=20+j*10
                for t in range(int(W//10)):
                    xx=-W/2+5+(W%10)*.5+t*10
                    face([(xx-2.9,k-.15,z),(xx+2.9,k-.15,z),(xx+2.9,k-.15,z+6.7),(xx-2.9,k-.15,z+6.7)],R.choice(['ink','glass','steel','glass','glass','cream']))
                    b(xx,k-.45,z-.35,6.85,.92,.5,'curb')
                    face([(xx-.17,k-.22,z),(xx+.17,k-.22,z),(xx+.17,k-.22,z+6.7),(xx-.17,k-.22,z+6.7)],'curb')
        else:
            b(0,k-.24,17,W-2,.5,h-17,glass)
            for j in range(18,int(h-4),8):
                b(0,k-.55,j,W-2,.38,1.1 if style!=1 else 2.1,'steel' if style!=2 else 'light')
            for j in range(0,int(W)-4,9):
                xx=-W/2+3+j
                b(xx,k-.66,17,1.45 if style==2 else .6,.93,h-17,base if style!=3 else 'aqua')
                if style!=1:
                    face([(xx+.9,k-.56,18),(xx+2.3,k-.56,18),(xx+2.3,k-.56,h-1),(xx+.9,k-.56,h-1)],'sky' if style==2 else 'steel')
        # frontages along the streets, no shop signs deep inside service alleys
        dist=min(abs((x+sin(a)*D/2+130)%260-130) if side%2 else abs((y-cos(a)*D/2+130)%260-130),130)
        if dist>74:continue
        text,col=title or R.choice(shops)
        b(0,k-1.9,11.4,W-1,2,5.1,col)
        sign(text,0,k-3,14,5.4,'white')
        if style==0:
            for j in range(13):
                b((j-6)*(W-2)/13,k-3.42,10,(W-2)/13,5.85,1.46,col if j%2==0 else 'white')
        else:
            b(0,k-3,10.55,W,6,.76,'ink')
            b(0,k-6.05,10.6,W,.15,.5,'signal')
    frame()
for x in [-390,-130,130,390]:
    for y in [-390,-130,130,390]:
        if (x,y) in [(-130,130),(130,130),(130,-390),(-390,-130),(390,390),(-390,390)]:continue
        for i in [-1,1]:
            for j in [-1,1]:
                X,Y=x+45*i,y+45*j
                style=R.choice([0,0,1,2,3])
                h=R.choice([54,64,74,84]) if style==0 else R.randrange(10,22)*8+4
                if y==-130 and x in [-130,130] and i*x<0:
                    style,h=0,64 if x<0 else 84
                if y==-390:h=min(h,62)
                block(X,Y,59,59,h,style)
# Downtown landmark: fluted step-back tower with gold crown, smaller annexes.
block(130,130,100,100,157,2,('GRAND','navy'))
part('Crown')
for w,z,h in [(81,158,35),(64,193,26),(48,219,19),(32,238,14),(18,252,12)]:
    b(130,130,z,w,w,h,'glass')
    b(130,130,z+h-1,w+2,w+2,1.4,'gold')
    for a in range(4):
        frame(130,130,0,a*pi/2)
        for j in range(-2,3):
            b(j*w*.19,-w/2,z,1.55,2.6,h,'cream')
    frame()
cyl(130,130,264,9,24,'gold',8,1.5)
cyl(130,130,288,.9,21,'cream')
# News market can be crossed diagonally with two parallel stall aisles.
part('Square')
pave(-130,130,160,160,'stone',.39)
for i in range(-6,7):
    b(-130+i*12,130,.4,.25,149,.03,'curb')
    b(-130,130+i*12,.4,149,.25,.035,'curb')
for x,y in [(-179,81),(-81,179)]:
    block(x,y,43,43,33,0,('FRESH','green'))
for j in [-1,1]:
    for i in range(-3,4):
        X=-130+i*13+19*j
        Y=130-i*13+19*j
        place('parasol' if i%2 else 'crate',X,Y,.45,pi/4)
        if i%3==0:place('dummy',X-j*6,Y-j*6,.45,pi/4)
# A circular park with a safe perimeter and open sightlines through the corners.
part('Park')
pave(-390,-130,154,154,'grass',.39)
cyl(-390,-130,.4,50,.1,'sand',32)
cyl(-390,-130,.5,25,2.8,'curb',32)
cyl(-390,-130,3.3,23,.2,'teal',32)
wall(-390,-130,41,41)
for h,r in [(3,4),(11,12),(14,3),(22,7)]:
    cyl(-390,-130,h,r,2 if r>5 else 8,'white',18)
for j in range(12):
    a=j*pi/6
    for r,z,t in [(11,3.6,9),(6,13,10)]:
        cyl(-390+r*cos(a),-130+r*sin(a),z,.62,t,'aqua',6)
    for r in (43,65):
        place('tree0' if r==65 else 'bench',-390+r*cos(a),-130+r*sin(a),.52,a+pi/2)
# Garage roof with two opposing slopes. Low central sides leave crossover beneath.
part('Garage')
for y in (-454,-406,-374,-326):
    for x in (98,162):
        b(x,y,.33,4,4,23.7,'ink')
        wall(x,y,4,4)
b(130,-390,22,70,151,2,'steel')
for k in (-1,1):
    x=130+k*66
    b(x,-390,-.8,46,62,1,'char',pi/2*k,23.8)
    for s in (-1,1):
        b(x,-390+21*s,.21,1,62,.14,'gold',pi/2*k,23.8)
    ramps.append([x,-390,62,46,k,24])
    for j in range(-4,5):
        b(130+k*23,-390+j*16,24.1,20,.56,.16,'white')
for y in (-465,-315):
    b(130,y,24,70,1.7,2,'orange')
# North construction district, launch wedge to clear stacks of barrels.
part('Freight')
for y in (347,434):
    for j in range(-2,3):
        x=390+j*29
        for k in range(R.randint(1,3)):
            col=R.choice(['rose','orange','blue','teal','gold'])
            b(x,y,.4+10*k,27,12,10,col)
            for s in (-1,1):
                for t in range(-5,6):
                    b(x+t*2.32,y+6*s,.9+10*k,.48,.4,9,'ink')
        wall(x,y,27,12)
b(370,390,-.6,31,52,1.1,'char',-pi/2,12)
ramps.append([370,390,52,31,-1,12.5])
for y in (376,404):b(370,y,.54,1.2,52,.1,'yellow',-pi/2,12)
for i in range(-3,4):
    place('crate',400,390+i*4,.38)
# Construction crane silhouette
for x in (424,434):
    for y in (315,325):b(x,y,.3,1.8,1.8,125,'gold')
wall(429,320,12,12)
for i in range(12):
    z=10*i
    for x in (424,434):tube((x,315,z),(x,325,z+10),.76,'gold',4)
    for y in (315,325):tube((424,y,z),(434,y,z+10),.76,'gold',4)
b(395,320,115,145,9,3,'gold')
b(450,320,119,23,10,8,'char')
b(418,320,108,10,9,7,'sky')
tube((327,320,118),(429,320,141),.65,'ink')
tube((466,320,118),(429,320,141),.65,'ink')
b(429,320,124,1,1,17,'gold')
b(348,320,69,.5,.5,46,'ink')
# Car park slalom with shortcuts
part('Slalom')
pave(-390,390,160,160,'char',.41)
for j in (-1,1):
    for i in range(-7,8):
        b(-390+i*10,390+j*43,.43,.48,26,.04,'white',j*.3)
        if i%3:place('car'+str(i%6),-385+i*10,390+j*43,.53,j*.3)
    for i in range(6):place('cone',-445+i*20,390+j*13,.45)
# Steel viaduct with a warm commuter train: a visible landmark from spawn.
part('Viaduct')
for s in (-1,1):
    b(0,12+s*10,30,1210,1.4,3,'navy')
    b(0,12+s*10,32.75,1210,1.94,.65,'aqua')
    b(0,12+s*10,29.6,1210,1.94,.65,'steel')
    b(0,12+s*10,38,1210,.8,.9,'navy')
    for i in range(-60,61):
        x=i*10
        tube((x-5,12+s*10,33),(x+5,12+s*10,38),.63,'steel',4)
        b(x+5,12+s*10,33,.68,.68,5,'navy')
b(0,12,31.1,1210,19,1.9,'char')
for i in range(-2,2):
    for j in (-67,0,67):
        x=i*260+130+j
        for y in (4,20):
            b(x,y,0,2.5,2.5,30,'steel')
            b(x,y,0,3,3,5,'gold')
            b(x,y,2,3.15,3.15,1,'ink')
            wall(x,y,3,3)
            for s in (-1,1):tube((x,y,19),(x+s*12,y,30),1.1,'steel',4)
        b(x,12,28,3.6,23,2,'navy')
part('Metro')
for j in range(-2,3):
    x=10+j*54
    b(x,12,34.2,52,12,11,'orange')
    b(x,12,44.7,51,11.7,1.2,'cream')
    b(x,12,45.9,27,9,1.1,'steel')
    for s in (-1,1):
        b(x,12+6*s,38.8,52,.32,5.06,'ink')
        b(x,12+6*s,37.7,52,.35,.9,'cream')
        for i in range(-3,4):
            b(x+i*7,12+6.17*s,39.1,5.8,.15,4.14,'light' if i%3 else 'sky')
        b(x+26*s,12,39, .44,10.5,4.7,'glass')
# Furniture and flankers. Slots never duplicate a collision prop.
for axis in (0,1):
    for j in (-2,-1,0,1,2):
        for i in range(-2,2):
            a=axis*pi/2
            X,Y=(i+.5)*260,j*260
            if axis:X,Y=Y,X
            if axis==0 and j==0:continue
            for s in (-1,1):
                frame(X,Y,0,a)
                if abs(j*260+s*44)>520:continue
                if (i+j+axis+(s==1))%3==0:
                    anchors=[]
                    for k in (-24,-11.25,11.25,24):
                        x,y,_=tr(k,32*s,0)
                        key='car'+str(R.randrange(6))
                        place(key,x,y,.08,a-pi/2)
                        anchors.append([x,0,-y])
                    x,y,_=tr(0,32*s,0)
                    bays.append([x,0,-y,anchors])
                    b(0,32*s,.068,11.5,8,.032,'teal')
                    for k in (-5.75,5.75):b(k,32*s,.1,.52,8,.04,'white')
                for k,key in [(-74,'signal'),(-54,'tree'+str(R.randrange(3))),(-32,'lamp'),(0,'hydrant'),(19,'bench'),(44,R.choice(['tree0','news','parasol'])),(67,'lamp')]:
                    x,y,_=tr(k,44*s,0)
                    if abs(x-130)<116 and abs(y+390)<29:continue
                    if abs(y-390)<26 and x>270:continue
                    if (x<0 and y>0 and abs(x+y)<23):continue
                    place(key,x,y,.38,a+(pi if s<0 else 0))
                if R.random()<.6:
                    x,y,_=tr(31,47*s,0)
                    place('dummy',x,y,.4,a+(pi if s<0 else 0))
            frame()
# Perimeter service belt. Buildings beyond are silhouettes only.
for i in range(4):
    part('Boundary '+str(i))
    frame(0,0,0,i*pi/2)
    for j in range(-29,30):
        b(20*j,578,0,19.65,4,3.4,'cream' if j%2 else 'red')
    for j in range(-8,9):
        x=75*j
        h=R.randint(5,18)*8
        col=R.choice(['steel','sand','glass','navy','brick'])
        b(x,636,-1,71,77,h,col)
        for k in range(1,h//9):
            b(x,597,k*9,68,1.1,4,'glass' if col!='glass' else 'steel')
        for k in range(-3,4):b(x+k*9.3,596,1,1.15,2,h,'stone')
        b(x,636,h,40,46,10,'char')
        xx=x+R.uniform(-3,3)
        H=R.randint(140,325)
        b(xx,761,0,66,84,H,'steel')
        for z in range(10,H,14):b(xx,718,z,62,2,6,'glass')
        b(xx,761,H,44,57,14,'glass')
frame()
# Modelled rooftop landmarks to navigate by without a HUD.
part('Burger')
for z,r,c,h in [(42,14,'sand',4),(46,15,'lime',1.7),(47.7,14,'wood',4.2),(51.9,15,'yellow',2),(53.9,14,'red',2.4),(56.3,14.8,'gold',3.1)]:
    cyl(-81,179,z,r,h,c,24)
ball(-81,179,58,13.9,'gold',.57)
for i in range(12):
    a=pi*i/6
    ball(-81+10*cos(a),179+10*sin(a),62.7,.65,'cream',.8)
cyl(-81,179,36,3,6,'char')
part('Garage sign')
for i in [-1,1]:
    b(130+14*i,-461,24,.86,1,13,'ink')
b(130,-461,30,43,1,10,'blue')
sign('PARK',130,-461.7,35,9,'white')
# Real truck and tire meshes from Joyride, front faces +Y in this preview.
truck=json.loads((out.parents[1]/'Project Joyride/Blender/truck_mesh.json').read_text())
def truckPart(name,x,y,z,flip=1):
    data=truck[name]
    for u in data['palette']:
        h='%02x%02x%02x'%tuple(u[:3])
        C[h]=h
    geo([(x-u*flip,y+w,z+v) for u,v,w in data['verts']],[], 'ink')
    offset=len(V)-len(data['verts'])
    for f in data['faces']:
        F.append(tuple(offset+j for j in (f[:3] if flip==1 else f[:3][::-1])))
        P.append('%02x%02x%02x'%tuple(data['palette'][f[-1]][:3]))
part('truck')
truckPart('Body',0,0,0)
for i in (-1,1):
    for j in (-1,1):truckPart('Wheel',i*3.25,j*4,1.5,-i)
# Assemble named Blender assets and compact local preview input.
props=set(n[0] for n in nodes)
static=[k for k in meshes if k not in props and k!='truck']
data=dict(nodes=nodes,walls=walls,ramps=ramps,bays=bays,static=static,meshes={})
scene=bpy.context.scene
def layer(name):
    col=bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col
env,scatter,actors=map(layer,['Districts','Breakaway props','Preview only'])
def make(key,where,x=0,y=0,z=0,a=0):
    ob=bpy.data.objects.new(key,bpy.data.meshes[key])
    where.objects.link(ob)
    ob.location=(x,y,z)
    ob.rotation_euler.z=a
    return ob
mat=bpy.data.materials.new('City palette')
mat.use_nodes=True
nt=mat.node_tree
vcol=nt.nodes.new('ShaderNodeVertexColor')
vcol.layer_name='Color'
nt.links.new(vcol.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
nt.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.65
for key,(verts,faces,cols) in meshes.items():
    me=bpy.data.meshes.new(key)
    me.from_pydata(verts,[],faces)
    me.update()
    me.materials.append(mat)
    ca=me.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
    per=[lin(C[c]) for c in cols]
    ca.data.foreach_set('color',[q for i,f in enumerate(faces) for v in f for q in per[i]])
    me.calc_loop_triangles()
    payload=bytearray()
    for t in me.loop_triangles:
        for v in t.vertices:
            payload.extend(struct.pack('<3f',*verts[v]))
        payload.extend(bytes.fromhex(C[cols[t.polygon_index]]))
    data['meshes'][key]=base64.b64encode(payload).decode()
    if key in static:make(key,env)
with gzip.open(out/'scene.gz','wt',compresslevel=7) as fh:json.dump(data,fh,separators=(',',':'))
(out/'placement.json').write_text(json.dumps(dict(props=nodes,parkingRoblox=bays,solids=walls,slopes=ramps),indent=1))
print('WORLD',len(static),'chunks',len(nodes),'props',len(bays),'gaps',flush=True)
for node in nodes:make(node[0],scatter,*node[1:])
# Render staged action in a preview collection only.
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.world=bpy.data.worlds.new('Sky')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.53,.77,1,1)
bg.inputs[1].default_value=1.16
bpy.ops.object.light_add(type='SUN',rotation=(.56,-.38,.2))
sun=bpy.context.object
sun.data.energy=3.9
sun.data.color=(1,.86,.7)
sun.data.angle=.10
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
cam.data.clip_end=3600
def shot(name,p,q,lens,w=1360,h=766):
    cam.location=p
    cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
unit=make('truck',actors,9,-165,0,0)
shot('Approach',(9,-197,13),(8,-72,6),25)
unit.location=(7,-38,.15)
unit.rotation_euler.z=-.81
for name,x,y,z,rx,ry,rz in [('car0',-8,-15,16,.5,-.57,-.8),('car1',21,-12,12,-.3,1.06,1.2),('bench',-2,-25,7,.5,-.45,.54),('cone',16,-29,8,.1,1.6,.3),('hydrant',-9,-28,7,.8,.3,.1),('crate',23,-21,17,1.2,.4,.9)]:
    ob=make(name,actors,x,y,z)
    ob.rotation_euler=(rx,ry,rz)
part('Skids')
for i in (-1,1):
    for j in range(18):
        a=(j-16)*.031
        b(7+39*(1-cos(a))+i*3,-42+39*sin(a),.14,.78,1.48,.048,'black',-a)
for i in range(34):
    x,y,z=R.uniform(-8,19),R.uniform(-34,-15),R.uniform(1,13)
    b(x,y,z,.76,1.21,.1,R.choice(['white','cream','yellow']),R.uniform(-2,2),R.uniform(-.7,.6))
for i in range(35):
    s=R.choice([-1,1])
    x=7+s*R.uniform(3,12)
    y=R.uniform(-38,-28)
    z=R.uniform(1,5)
    tube((x,y,z),(x+s*R.uniform(1,3),y-1,z+1.4),.11,'gold',4,.03)
vs,fs,cs=meshes['Skids']
me=bpy.data.meshes.new('Skids')
me.from_pydata(vs,[],fs)
me.materials.append(mat)
me.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',[u for f,c in zip(fs,cs) for i in f for u in lin(C[c])])
make('Skids',actors)
shot('Impact',(-5,-74,6),(6,-18,13),25,1512,850)
actors.hide_render=True
shot('Skyline',(836,-1140,980),(0,0,40),38,1440,960)
shot('Market',(-17,30,11),(-136,137,13),26)
actors.hide_viewport=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'City.blend'),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in list(env.objects)+list(scatter.objects):ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'City.glb'),use_selection=True,export_format='GLB',export_yup=True)
print('FINISHED')
