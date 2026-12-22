# Project Joyride - procedural ice cream truck (Blender 5.x, run headless):
#   blender -b --python build_truck.py -- <out_dir>
# Units are Roblox studs. Blender axes: X right, Y forward, Z up, ground at z=0,
# truck centred between the axles. Outputs:
#   joyride_truck.blend, joyride_truck.fbx (objects: Body, Wheel)
#   truck_mesh.json  (Roblox space: x, y=up, z=-forward; per-face colors, corner normals)

import bpy, bmesh, math, json, os, sys, random
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0

COLORS = {
    "Cream": (255, 251, 241), "Blue": (103, 201, 255), "Pink": (255, 89, 166),
    "Ice": (146, 255, 234), "Lemon": (255, 223, 87), "Tile": (87, 143, 169),
    "Wafer": (255, 194, 102), "Toast": (209, 127, 49), "Berry": (241, 57, 141),
    "Rubber": (24, 23, 37), "Ridge": (57, 55, 69),
    "PinkLight": (250, 175, 200), "White": (250, 250, 250), "Glass": (40, 60, 95),
    "Tire": (38, 38, 44), "Dark": (55, 55, 65), "Well": (45, 40, 50),
    "Headlight": (255, 240, 170), "Orange": (255, 150, 40), "Red": (255, 60, 50),
    "Cone": (222, 160, 90), "ConeDark": (190, 125, 65),
    "ScoopCream": (255, 240, 205), "ScoopPink": (244, 120, 160), "ScoopPinkLight": (250, 185, 205),
    "SprBlue": (110, 180, 255), "SprYellow": (255, 205, 70), "SprPurple": (170, 130, 230), "SprGreen": (120, 220, 170),
}
MATS = {}


def mat(name):
    if name not in MATS:
        m = bpy.data.materials.new(name)
        r, g, b = (c / 255 for c in COLORS[name])
        m.diffuse_color = (r, g, b, 1)
        MATS[name] = m
    return MATS[name]


BODY, WHEEL, CUTTERS = [], [], []


def new_obj(name, bm, color, group=BODY):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for c in ([color] if isinstance(color, str) else color):
        me.materials.append(mat(c))
    if group is not None:
        group.append(o)
    return o


def bevel(o, width, segs=3, angle=35):
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    return o


def box(name, color, x0, x1, y0, y1, z0, z1, bev=0.0, segs=3, group=BODY, matrix=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    if matrix is not None:
        bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    o = new_obj(name, bm, color, group)
    if bev > 0:
        bevel(o, min(bev, .075, sx / 2.05, sy / 2.05, sz / 2.05), min(segs, 1))
    return o


def obox(name, color, center, size, rot, bev=0.0, segs=2, group=BODY):
    """Box of `size` centred at origin, rotated by 3x3 `rot`, moved to `center`."""
    m = Matrix.Translation(Vector(center)) @ rot.to_4x4()
    return box(name, color, -size[0] / 2, size[0] / 2, -size[1] / 2, size[1] / 2, -size[2] / 2, size[2] / 2,
               bev, segs, group, matrix=m)


def lathe(name, profile, segs, matrix, group=BODY):
    """Revolve profile [(radius, x, colorName), ...] around local X, then apply `matrix`.
    Faces between point i and i+1 use point i's color."""
    bm = bmesh.new()
    names = []
    for _, _, c in profile:
        if c not in names:
            names.append(c)
    rings = []
    for r, x, _ in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((x, 0, 0))])
        else:
            rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs)))
                          for k in range(segs)])
    for i in range(len(profile) - 1):
        a, b = rings[i], rings[i + 1]
        idx = names.index(profile[i][2])
        for k in range(segs):
            k2 = (k + 1) % segs
            if len(a) == 1:
                vs = (a[0], b[k2], b[k])
            elif len(b) == 1:
                vs = (a[k], a[k2], b[0])
            else:
                vs = (a[k], a[k2], b[k2], b[k])
            try:
                f = bm.faces.new(vs)
                f.material_index = idx
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    return new_obj(name, bm, names, group)


def axis_matrix(origin, direction):
    """4x4 mapping local +X to `direction`, placed at `origin`."""
    d = Vector(direction).normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((0, 1, 0))
    y = up.cross(d).normalized()
    z = d.cross(y).normalized()
    m = Matrix((d, y, z)).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


def sphere(name, color, center, radius, squash=1.0, group=BODY):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=radius)
    bmesh.ops.scale(bm, vec=(1, 1, squash), verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    return new_obj(name, bm, color, group)


def split_faces(bm, split_z):
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, split_z), plane_no=(0, 0, 1))
    for f in bm.faces:
        f.material_index = 0 if f.calc_center_median().z < split_z else 1


def prism_x(name, pts_yz, x0, x1, split_z):
    """Extrude a YZ polygon along X; faces below split_z are Blue, above Cream."""
    bm = bmesh.new()
    vs = [bm.verts.new((x0, y, z)) for y, z in pts_yz]
    f = bm.faces.new(vs)
    res = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(x1 - x0, 0, 0), verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    split_faces(bm, split_z)
    return new_obj(name, bm, ["Blue", "Cream"])


def fender(side, cy):
    """Continuous returned flange. The back edge is buried inside the shell."""
    bm = bmesh.new()
    rings = []
    # Lateral position, radial distance, material on outgoing strip.
    section = [(3.04,2.10,0), (3.52,2.10,0), (3.59,2.135,1),
               (3.77,2.12,1), (3.91,2.035,1), (3.96,1.91,1),
               (3.91,1.83,0), (3.76,1.81,0), (3.04,1.83,0)]
    ring, segs = len(section), 16
    for i in range(segs + 1):
        a = math.radians(-10 + 200 * i / segs)
        rings.append([bm.verts.new((side*x, cy + math.cos(a)*r, WR + math.sin(a)*r))
                      for x,r,_ in section])
    for i in range(segs):
        for k in range(ring):
            k2 = (k + 1) % ring
            face = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            face.material_index = section[k][2]
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj("RolledArch", bm, ["Well","Pink"])


def cutter_cylinder(y, z, r):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r, depth=9)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, y, z), verts=bm.verts)
    o = new_obj("Cutter", bm, "Well", group=CUTTERS)
    o.hide_render = True
    return o


# Dimensions (match Config.Vehicle.Dimensions) -------------------------------------------
W = 3.5                  # half width
WR, WB = 1.5, 4.0        # wheel radius, half wheelbase
ARCH_R = 1.9
SPLIT = 2.35             # blue / cream line
ROOF = 7.65

# Shell -----------------------------------------------------------------------------------
cab_profile = [(-6.45, 0.95), (-6.45, 3.55), (-6.2, 3.85), (-4.55, 3.98), (-3.7, 5.85), (-1.75, 5.98), (-1.75, 0.95)]
cab = prism_x("Cab", cab_profile, -3.45, 3.45, SPLIT)
bevel(cab, 0.065, 1, 30)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1)
bmesh.ops.scale(bm, vec=(2 * W, 8.3, ROOF - 0.95), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 2.25, (ROOF + 0.95) / 2), verts=bm.verts)
split_faces(bm, SPLIT)
rear = new_obj("RearBox", bm, ["Blue", "Cream"])
bevel(rear, 0.075, 1, 30)

# Wheel arches: boolean cut; the well walls take the dark cutter material.
for shell in (cab, rear):
    shell.data.materials.append(mat("Well"))
for wy in (WB, -WB):
    c = cutter_cylinder(wy, WR, ARCH_R)
    for shell in (cab, rear):
        mod = shell.modifiers.new("Arch", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = c
        mod.material_mode = "TRANSFER"

# A single hollow galley above the wheel housings. Opaque EditableMesh
# colors cannot simulate transparency, so all three apertures are real.
def opening(name, bounds):
    tool = box(name, "Tile", *bounds, group=CUTTERS)
    mod = rear.modifiers.new(name, "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.material_mode = "TRANSFER"
    mod.object = tool

opening("Galley", (-3.29, 3.29, -.22, 6.21, 3.53, ROOF-.24))
opening("Hatch", (-3.81, -3.1, .24, 3.82, 3.91, 5.94))
for sign in (-1,1):
    center = sign * 1.32
    opening("RearGlass", (center-.95,center+.95,6.05,6.72,4.47,6.18))

def frame(name, color, bounds, thickness, axis):
    # Trim on the outer wall only, with clear space through the middle.
    x0,x1,y0,y1,z0,z1 = bounds
    t = thickness
    for z in (z0-t,z1):
        box(name,color,x0-(axis=='Y')*t,x1+(axis=='Y')*t,
            y0-(axis=='X')*t,y1+(axis=='X')*t,z,z+t)
    if axis=='Y':
        for x in (x0-t,x1):
            box(name,color,x,x+t,y0,y1,z0,z1)
    else:
        for y in (y0-t,y1):
            box(name,color,x0,x1,y,y+t,z0,z1)

# Checker floor, under-counter freezer, cold case and flavors. Keep the aisle open.
for row in range(8):
    for col in range(8):
        if (row+col)%2==0:
            x, y = -3.28+col*.82, -.205+row*.8
            box("FloorTile","Ice",x,x+.818,y,y+.798,3.52,3.55)
box("ColdCase","Blue",-3.3,-2.18,.12,4.02,3.54,3.89)
box("CaseLip","White",-3.31,-2.1,.08,4.06,3.88,3.98)
box("WallBand","Ice",-3.28,3.28,-.23,-.17,5.91,6.42)
box("CeilingLight","White",-1.92,1.92,1.3,1.65,ROOF-.31,ROOF-.23)
box("PrepBench","Pink",2.03,3.31,.12,5.96,3.54,4.30)
box("Worktop","White",1.94,3.3,.08,6.0,4.29,4.4)
for i in range(4):
    y=.22+i*1.4
    box("Drawer","PinkLight",1.98,2.04,y,y+1.26,3.66,4.21)
    box("Pull","Dark",1.92,2.0,y+.4,y+.86,4.01,4.09)
for z in (4.42,5.39):
    box("Shelf","Cream",2.24,3.32,.18,4.32,z,z+.085)
    for i,color in enumerate(("Pink","Lemon","Ice","SprPurple","Blue")):
        y=.67+.76*i
        lathe("Tub",[(0,0,color),(.25,0,color),(.305,.51,"White"),(.32,.51,"White"),
                    (.32,.6,"White"),(0,.6,"White")],10,axis_matrix((2.71,y,z+.085),(0,0,1)))
        box("TubLabel","White",2.415,2.49,y-.125,y+.125,z+.26,z+.44)

# A two-flavor soft serve dispenser, visible through the rear doors.
machine_start = len(BODY)
box("Machine","White",-.98,.98,-.23,.83,3.54,6.24,.06)
box("Recess","Glass",-.87,.87,.82,.87,4.04,5.54)
box("Tray","Pink",-.92,.92,.78,1.42,4.02,4.13)
for s,color in ((-1,"Pink"),(1,"Blue")):
    x=s*.41
    box("Flavor",color,x-.38,x+.38,.8,.91,5.65,6.08)
    box("Tap","White",x-.17,x+.17,.85,1.21,5.06,5.5)
    box("Nozzle","Well",x-.09,x+.09,.98,1.16,4.9,5.08)
    box("Lever",color,x-.08,x+.08,1.18,1.27,5.26,5.67)
for part in BODY[machine_start:]:
    part.location.x -= 1.07
for s,color in ((-1,"Pink"),(1,"Blue")):
    # Tall syrup bottles at the back of the worktop.
    lathe("Syrup",[(0,0,color),(.19,0,color),(.19,.48,"Cream"),(.105,.58,"Dark"),
                   (.1,.74,"Dark"),(0,.74,"Dark")],10,axis_matrix((2.51,5.12+s*.3,4.4),(0,0,1)))

# Narrow rear work surface with nesting striped cups, visible from the chase camera.
box("CornerUnit","Blue",.67,2.04,4.63,5.91,3.54,4.31)
box("CornerTop","White",.62,1.95,4.58,5.96,4.3,4.4)
for x,count,color in ((.99,4,"Pink"),(1.59,2,"Lemon")):
    for i in range(count):
        lathe("Cup",[(0,0,"White"),(.16,0,color),(.216,.27,"White"),
                     (.22,.34,"White"),(.198,.34,"Tile"),(.17,.24,"Tile"),(0,.24,"Tile")],
              12,axis_matrix((x,5.32,4.40+i*.145),(0,0,1)))

# Recessed wheel housings hide the opposite tire and the underside of the cab.
for wy in (-WB, WB):
    box("InnerHousing", "Well", -1.78, 1.78, wy-1.94, wy+1.94, 1.01, 3.45, 0.06, 1)
for s in (-1, 1):
    for wy in (WB, -WB):
        fender(s, wy)
    # Rocker moulding seats both arch tips against the sill.
    box("Sill", "Blue", s*3.56-.17, s*3.56+.17, -1.99,1.99,1.13,1.45,.07,2)
    box("SillLip", "Pink", s*3.64-.10, s*3.64+.10, -2.0,2.0,1.31,1.46,.04,1)

# Glass and lights --------------------------------------------------------------------------
A, B = Vector((-4.55, 3.98)), Vector((-3.7, 5.85))
d = (B - A).normalized()
nrm = Vector((-d.y, d.x))
mid = (A + B) / 2 + nrm * 0.05
ang = math.atan2(d.y, d.x)
obox("Windshield", "Glass", (0, mid.x, mid.y), (5.9, (B - A).length * 0.82, 0.08), Matrix.Rotation(ang, 3, "X"), 0.03)
obox("WindshieldPillar", "Cream", (0, mid.x + nrm.x * 0.02, mid.y + nrm.y * 0.02), (0.28, (B - A).length * 0.82, 0.1),
     Matrix.Rotation(ang, 3, "X"), 0.03)
for s in (-1, 1):
    box("CabWindow", "Glass", s * 3.44 - 0.04, s * 3.44 + 0.04, -3.9, -2.2, 4.1, 5.45, 0.03, 2)
    box("DoorWindow", "Glass", s * W - 0.04, s * W + 0.04, -1.6, -0.5, 4.4, 5.9, 0.03, 2)
    box("DoorHandle", "Dark", s * (W + 0.05) - 0.06, s * (W + 0.05) + 0.06, -1.3, -0.85, 3.6, 3.78, 0.04, 2)
    box("MirrorArm", "Dark", min(s * 3.45, s * 4.05), max(s * 3.45, s * 4.05), -4.15, -4.0, 4.45, 4.58, 0.03, 2)
    box("Mirror", "Dark", s * 4.05 - 0.18, s * 4.05 + 0.18, -4.25, -3.75, 4.2, 5.2, 0.12, 2)
    lathe("Headlight", [(0.68, 0.0, "PinkLight"), (0.68, 0.12, "PinkLight"), (0.55, 0.16, "Headlight"),
                        (0.35, 0.2, "Headlight"), (0.0, 0.22, "Headlight")], 20, axis_matrix((s * 2.4, -6.45, 3.0), (0, -1, 0)))
    box("Indicator", "Orange", s * 2.4 - 0.35, s * 2.4 + 0.35, -6.55, -6.4, 2.1, 2.42, 0.05, 2)
    box("TailLight", "Red", s * 2.9 - 0.3, s * 2.9 + 0.3, 6.38, 6.5, 3.1, 3.95, 0.08, 2)
    box("TailIndicator", "Orange", s * 2.9 - 0.3, s * 2.9 + 0.3, 6.38, 6.5, 2.55, 3.0, 0.06, 2)
    x = s*1.32
    frame("Gasket","Glass",(x-.94,x+.94,6.38,6.49,4.48,6.17),.095,'Y')
    box("LightBezel", "Dark", s*2.9-.36,s*2.9+.36,6.32,6.435,2.46,4.04,.05,2)
    box("Reverse", "White", s*2.9-.21,s*2.9+.21,6.49,6.525,3.22,3.34)
    for height in (4.24,5.98):
        box("Hinge", "Dark", s*2.76-.25,s*2.76+.25,6.36,6.51,height-.09,height+.09,.04,1)
    box("HandleCup","Dark",s*.36-.16,s*.36+.16,6.37,6.47,3.02,3.73,.04,1)
    box("Handle","White",s*.36-.07,s*.36+.07,6.44,6.59,3.10,3.65,.03,1)
    box("BumperCap", "White", s * 2.4 - 0.35, s * 2.4 + 0.35, -7.05, -6.35, 0.95, 2.05, 0.12, 2)
    box("RearBumperCap", "White", s * 2.4 - 0.35, s * 2.4 + 0.35, 6.35, 7.0, 0.95, 1.95, 0.12, 2)
    lathe("RoofRail", [(0.0, 0.0, "Pink"), (0.16, 0.0, "Pink"), (0.16, 7.6, "Pink"), (0.0, 7.6, "Pink")], 10,
          axis_matrix((s * 3.0, -1.6, ROOF + 0.35), (0, 1, 0)))
    for ly in (-1.3, 2.4, 5.7):
        box("RailLeg", "Pink", s * 3.0 - 0.1, s * 3.0 + 0.1, ly - 0.1, ly + 0.1, ROOF - 0.05, ROOF + 0.35, 0.03, 1)
    box("Marker", "Orange", s * 2.95 - 0.22, s * 2.95 + 0.22, -1.75, -1.5, ROOF - 0.05, ROOF + 0.15, 0.05, 2)
    box("MarkerRear", "Orange", s * 2.95 - 0.22, s * 2.95 + 0.22, 6.0, 6.25, ROOF - 0.05, ROOF + 0.15, 0.05, 2)
    box("CabMarker", "Orange", s * 2.6 - 0.2, s * 2.6 + 0.2, -3.9, -3.65, 5.9, 6.1, 0.05, 2)

for by in (-0.9, 2.4, 5.4):
    lathe("RoofBar", [(0.0, 0.0, "Pink"), (0.13, 0.0, "Pink"), (0.13, 6.0, "Pink"), (0.0, 6.0, "Pink")], 8,
          axis_matrix((-3.0, by, ROOF + 0.35), (1, 0, 0)))

box("RearDoorSeam", "Dark", -0.05, 0.05, 6.4, 6.47, 2.4, 7.06, 0, 1)
box("BrakeHousing","Dark",-.91,.91,6.36,6.67,7.03,7.31,.04,1)
box("RoofLip","White",-3.57,3.57,-1.94,6.45,ROOF-.14,ROOF+.02,.04)
box("Belt","Pink",-3.52,3.52,-1.84,6.42,2.28,2.4)
box("PlateFrame","Well",-1.04,1.04,6.90,7.01,1.01,1.77,.045,1)
box("Plate","SprYellow",-.94,.94,7.0,7.035,1.10,1.68,.015,1)
for x in (-.78,.78):
    box("Bolt","Dark",x-.04,x+.04,7.03,7.045,1.36,1.44)
# Three raised ice pop badges across the rear door and the plain passenger panel.
for i,color in enumerate(("SprGreen","Pink","SprYellow")):
    x=1.02+.46*i
    z=3.12+(.21 if i==1 else 0)
    box("Stick","ConeDark",x-.06,x+.06,6.38,6.48,z-.22,z+.10)
    box("Pop",color,x-.19,x+.19,6.37,6.57,z,z+.7,.09,2)
    box("Shine","White",x+.04,x+.10,6.565,6.59,z+.35,z+.56)
    y=1.2+.88*i
    z=4.13+(.30 if i==1 else 0)
    box("Stick","ConeDark",3.46,3.57,y-.09,y+.09,z-.36,z+.15)
    box("Pop",color,3.44,3.79,y-.36,y+.36,z,z+1.31,.16,3)
    box("Shine","White",3.78,3.81,y-.18,y-.08,z+.54,z+1.04)
box("Grille", "PinkLight", -1.75, 1.75, -6.6, -6.38, 2.4, 3.55, 0.12, 2)
for gz in (2.62, 2.97, 3.32):
    box("GrilleSlat", "Dark", -1.5, 1.5, -6.66, -6.55, gz - 0.09, gz + 0.09, 0.04, 1)
box("FrontBumper", "Pink", -3.75, 3.75, -7.0, -6.3, 0.9, 2.0, 0.32, 3)
box("RearBumper", "Pink", -3.7, 3.7, 6.3, 6.95, 0.9, 1.9, 0.3, 3)
box("SideStep", "White", -3.95, -3.45, -0.9, 0.9, 0.95, 1.15, 0.06, 2)

# Serving window (left / -X side) ----------------------------------------------------------
wx = -W
frame("HatchFrame","Glass",(wx-.11,wx+.02,.25,3.81,3.96,5.93),.095,'X')
box("Counter", "Pink", wx - 0.9, wx + 0.02, -0.05, 4.05, 3.68, 3.92, 0.08, 2)
stripes = 7
for i in range(stripes):
    yc = .04 + (i+.5)*.56
    col = "Pink" if i % 2 == 0 else "White"
    obox("Awning", col, (wx - .7, yc, 6.55), (1.6, .56, .12),
         Matrix.Rotation(math.radians(-24), 3, "Y"), 0.02, 1)
    # One closed D-shaped panel per stripe.
    bm = bmesh.new()
    outline = [(yc-.28,6.25),(yc+.28,6.25)]
    for k in range(13):
        angle = math.pi*k/12
        outline.append((yc+.28*math.cos(angle),5.76-.28*math.sin(angle)))
    face = bm.faces.new([bm.verts.new((wx-1.47,y,z)) for y,z in outline])
    res = bmesh.ops.extrude_face_region(bm,geom=[face])
    bmesh.ops.translate(bm,vec=(.135,0,0),verts=[v for v in res["geom"] if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    new_obj("Valance",bm,col)
for i, sc in enumerate(("ScoopCream", "ScoopPink")):
    y = 1.3 + i * 0.75
    lathe("Stand",[(0,0,"White"),(.17,0,"White"),(.135,.17,"Ice"),(.07,.17,"Ice")],
          12,axis_matrix((wx-.42,y,3.915),(0,0,1)))
    lathe("MiniCone", [(0.0, 0.0, "Cone"), (0.24, 0.55, "Cone"), (0.0, 0.56, "Cone")], 10,
          axis_matrix((wx - 0.42, y, 3.92), (0, 0, 1)))
    sphere("MiniScoop", sc, (wx - 0.42, y, 4.62), 0.3)
box("MenuBorder", "Pink", wx - 0.06, wx + 0.02, 4.15, 5.65, 3.7, 6.0, 0.05, 2)
box("MenuSign", "White", wx - 0.1, wx - 0.04, 4.25, 5.55, 3.8, 5.9, 0.03, 1)
lathe("MenuCone", [(0.0, 0.0, "Cone"), (0.22, 0.75, "Cone"), (0.0, 0.76, "Cone")], 8,
      axis_matrix((wx - 0.12, 4.9, 4.0), (0, 0, 1)))
sphere("MenuScoop", "ScoopPink", (wx - 0.12, 4.9, 4.95), 0.32, 0.9)
sphere("MenuScoop2", "Blue", (wx - 0.12, 4.9, 5.42), 0.27, 0.9)

# Keep confetti on painted panels, never over the wheel openings.
rnd = random.Random(7)
spr = ["SprBlue", "SprYellow", "SprPurple", "Pink", "SprGreen"]
for s in (-1, 1):
    for i in range(6):
        y = -1.36 + .54*(i%3)
        obox("Sprinkle", spr[i % 5], (s * (W + 0.04), y, 2.72+.53*(i//3)), (0.1, 0.43, 0.14),
             Matrix.Rotation(rnd.uniform(-1.0, 1.0), 3, "X"), 0.04, 1)

# Giant roof cone + scoops ----------------------------------------------------------------
mouth = Vector((.22, 1.58, ROOF + 2.19))
cone_dir = Vector((1.0, -.56, .23)).normalized()
cone_frame = axis_matrix(mouth,cone_dir)
# Revolve a single terraced profile. Each wafer has a rim, a vertical
# shoulder and a real step down to the next tier, with no coincident disks.
prof = [(0,0,"Wafer")]
for i,r in enumerate((1.68,1.44,1.21,.98,.75,.52,.285)):
    along = i*.55
    color = "Wafer" if i%2==0 else "Cone"
    prof += [(r-.045,along,color),(r,along+.05,color),(r-.045,along+.5,"Toast"),
             (r-.09,along+.55,"Toast")]
prof.append((0,3.85,"Toast"))
lathe("StackedWafer",prof,20,cone_frame)
box("ConeMount","Pink",-1.34,1.12,.34,2.34,ROOF-.04,ROOF+.56,.06)
box("Cradle","Berry",-.68,.63,.71,2.15,ROOF+.53,ROOF+.79,.04)
# Work in the cone's own coordinates. Only the caps inside the first
# wafer can overlap the cone. Keep all sprinkles behind the mouth.
for off,r,col in [((-.98,-.71,-.33),1.16,"ScoopCream"),
                  ((-.98,.73,-.26),1.16,"White"),
                  ((-.98,.00,.78),1.16,"ScoopPink")]:
    along,u,v=off
    assert along+r<.5 and math.hypot(u,v)+math.sqrt(r*r-along*along)<1.46
    c=cone_frame @ Vector(off)
    sphere("Scoop",col,c,r)
    for k in range(5):
        phi=k*2.4+u
        normal=Vector((-.45,math.cos(phi),math.sin(phi))).normalized()
        if normal.y*u+normal.z*v < -.12:
            continue
        dvec=cone_frame.to_3x3() @ normal
        rot=dvec.to_track_quat("Z","Y").to_matrix() @ Matrix.Rotation(phi,3,"Z")
        obox("ScoopSprinkle",spr[k%5],c+dvec*r*.98,(.10,.32,.10),rot,.03,1)

# Wheel (one object, axle along X, outer face +X, centred at origin) -----------------------
tire_prof = [(0.98, -0.66, "Tire"), (1.25, -0.66, "Tire"), (1.42, -0.6, "Tire"), (1.5, -0.42, "Tire"),
             (1.5, 0.42, "Tire"), (1.42, 0.6, "Tire"), (1.25, 0.66, "Tire"), (0.98, 0.66, "Tire")]
lathe("Tire", tire_prof, 28, Matrix.Identity(4), group=WHEEL)
rim_prof = [(0.0, 0.7, "Dark"), (0.24, 0.7, "Dark"), (0.26, 0.66, "White"), (0.62, 0.62, "White"),
            (0.66, 0.6, "Pink"), (0.98, 0.56, "Pink"), (1.0, 0.5, "Pink"), (1.0, -0.5, "Pink"),
            (0.98, -0.56, "Pink"), (0.0, -0.58, "Pink")]
lathe("Rim", rim_prof, 24, Matrix.Identity(4), group=WHEEL)
lathe("Whitewall",[(.93,.53,"White"),(.94,.674,"White"),(1.069,.674,"Tire"),(1.08,.60,"Tire")],
      32, Matrix.Identity(4), group=WHEEL)
lathe("SideBead",[(1.16,.65,"Ridge"),(1.17,.675,"Ridge"),(1.20,.675,"Ridge"),(1.21,.65,"Ridge")],
      32, Matrix.Identity(4), group=WHEEL)
for k in range(6):
    a = 2 * math.pi * k / 6
    for name,color,x,r,sz in (("Vent","Berry",.62,.79,(.09,.14,.32)),
                              ("Lug","White",.65,.43,(.10,.14,.15))):
        obox(name,color,(x,math.cos(a)*r,math.sin(a)*r),sz,Matrix.Rotation(a,3,"X"),group=WHEEL)
for k in range(24):
    a = 2 * math.pi * k / 24
    obox("Tread","Rubber",(0,math.cos(a)*1.483,math.sin(a)*1.483),(.84,.028,.085),
         Matrix.Rotation(a,3,"X") @ Matrix.Rotation(.17,3,"Y"),group=WHEEL)

# Bake: evaluate modifiers, merge per group, export ------------------------------------------
dg = bpy.context.evaluated_depsgraph_get()


def bake(objs, name):
    bm = bmesh.new()
    mats = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        remap = []
        for m in me.materials:
            names = [x.name for x in mats]
            if m.name not in names:
                mats.append(m)
            remap.append([x.name for x in mats].index(m.name))
        for p in me.polygons:
            p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(38))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


body = bake(BODY, "Body")
wheel = bake(WHEEL, "Wheel")
for o in BODY + WHEEL + CUTTERS:
    bpy.data.objects.remove(o)


def export_json(o):
    me = o.data
    me.calc_loop_triangles()
    cn = me.corner_normals
    verts = [[round(v.co.x, 3), round(v.co.z, 3), round(-v.co.y, 3)] for v in me.vertices]
    normals, nindex = [], {}

    def nid(vec):
        key = (round(vec.x, 2), round(vec.z, 2), round(-vec.y, 2))
        if key not in nindex:
            nindex[key] = len(normals)
            normals.append(list(key))
        return nindex[key]

    palette = [list(COLORS[m.name]) for m in me.materials]
    faces = [list(t.vertices) + [nid(cn[li].vector) for li in t.loops] + [t.material_index] for t in me.loop_triangles]
    return {"verts": verts, "normals": normals, "palette": palette, "faces": faces}


data = {"Body": export_json(body), "Wheel": export_json(wheel)}
# VehicleAnimationController rotates the mesh by pi. Counter its lateral
# flip so the service window registers with the runtime glass on the left.
for field in ("verts","normals"):
    for v in data["Body"][field]:
        v[0] = -v[0]
for f in data["Body"]["faces"]:
    f[1],f[2],f[4],f[5] = f[2],f[1],f[5],f[4]
with open(os.path.join(OUT, "truck_mesh.json"), "w") as f:
    json.dump(data, f, separators=(",", ":"))
print("TRIS body", len(data["Body"]["faces"]), "wheel", len(data["Wheel"]["faces"]),
      "verts", len(data["Body"]["verts"]), "normals", len(data["Body"]["normals"]))

wheel.location = (3.25, -4.0, 1.5)  # preview placement only; JSON is exported centred
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "joyride_truck.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "joyride_truck.fbx"), use_selection=False,
                         apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y")
print("DONE")
