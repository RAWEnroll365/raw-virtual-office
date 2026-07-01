#!/usr/bin/env python3
"""Generate a WorkAdventure virtual office island map (.tmj)."""
import json, random, copy, os

random.seed(42)
FLIP_H = 0x80000000

OFFICE = json.load(open('/home/claude/map-starter-kit/office.tmj'))
OW, OH = OFFICE['width'], OFFICE['height']
office_layers = {}
def _walk(ls):
    for l in ls:
        if l['type'] == 'tilelayer':
            office_layers[l['name']] = l['data']
        if l['type'] == 'group':
            _walk(l['layers'])
_walk(OFFICE['layers'])

W, H = 56, 46
LAYER_NAMES = ['start','collisions','floor1','floor2','walls1','walls2',
               'furniture1','furniture2','furniture3','above1','above2']
G = {n: [0]*(W*H) for n in LAYER_NAMES}

def put(layer, x, y, gid):
    if 0 <= x < W and 0 <= y < H:
        G[layer][y*W+x] = gid

def fill(layer, x0, y0, x1, y1, gid):
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            put(layer, x, y, gid)

def stamp(src_x, src_y, w, h, dst_x, dst_y, layers=None):
    """Copy a rectangle from office.tmj across layers (incl. collisions)."""
    layers = layers or LAYER_NAMES
    for name in layers:
        if name not in office_layers:
            continue
        src = office_layers[name]
        for dy in range(h):
            for dx in range(w):
                gid = src[(src_y+dy)*OW + (src_x+dx)]
                if gid:
                    put(name, dst_x+dx, dst_y+dy, gid)

COLLIDE = 3   # WA_Special_Zones collision tile
START = 2     # WA_Special_Zones start tile

def collide(x, y):
    put('collisions', x, y, COLLIDE)

def collide_rect(x0, y0, x1, y1):
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            collide(x, y)

# ---------------------------------------------------------------- terrain
E = 1833  # WA_Exterior firstgid
SEA_DEEP, SEA, SEA_SHALLOW = E+675, E+676, E+678
GRASS_BASE = [E+670, E+674, E+699, E+720, E+721, E+724, E+745, E+749]
GRASS_FLOWER = [E+672, E+673, E+698, E+723]

ISLAND_X0, ISLAND_Y0, ISLAND_X1, ISLAND_Y1 = 3, 3, 52, 42

def is_grass(x, y):
    if not (ISLAND_X0 <= x <= ISLAND_X1 and ISLAND_Y0 <= y <= ISLAND_Y1):
        return False
    for cx, cy in [(ISLAND_X0, ISLAND_Y0), (ISLAND_X1, ISLAND_Y0),
                   (ISLAND_X0, ISLAND_Y1), (ISLAND_X1, ISLAND_Y1)]:
        if abs(x-cx) + abs(y-cy) <= 2:
            return False
    return True

for y in range(H):
    for x in range(W):
        if is_grass(x, y):
            r = random.random()
            if r < 0.06:
                put('floor1', x, y, random.choice(GRASS_FLOWER))
            else:
                put('floor1', x, y, random.choice(GRASS_BASE))
        else:
            shallow = any(is_grass(x+dx, y+dy)
                          for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if shallow:
                put('floor1', x, y, SEA_SHALLOW)
            elif x <= 1 or y <= 1 or x >= W-2 or y >= H-2:
                put('floor1', x, y, SEA_DEEP)
            else:
                put('floor1', x, y, SEA)
            collide(x, y)

# ---------------------------------------------------------------- building
B = 375  # WA_Room_Builder firstgid
TL, TR, BL, BR = B+28, B+29, B+53, B+54
HCAP, VWALL = B+104, B+102
FACE_N1, FACE_N2 = B+203, B+228     # light faces of the top wall
FACE_S = B+310                       # dark face below south-facing caps
T_DOWN, T_UP = B+160, B+110
T_EAST = B+108
T_WEST = B+108 | FLIP_H
VEND_CAP, VEND_F1, VEND_F2 = B+56, B+280, B+305   # vertical wall lower end
VSTART = B+31                                     # vertical wall upper start
DOOR_L, DOOR_R = B+63, B+65

BX0, BY0, BX1, BY1 = 8, 6, 47, 30    # cap rectangle (faces extend to y32)

WOOD, CARPET = B+350, B+360
KITCHEN_FLOOR = B+358

fill('floor1', BX0, BY0, BX1, BY1+2, WOOD)
fill('floor1', 9, 9, 23, 16, CARPET)            # meeting room carpet
fill('floor1', 25, 24, 46, 29, KITCHEN_FLOOR)   # kitchen tiles
fill('floor1', 9, 20, 15, 24, CARPET)           # waiting lounge A rug
fill('floor1', 17, 24, 23, 29, CARPET)          # waiting lounge B rug

# --- top wall (y6 cap, faces y7-8)
put('walls1', BX0, 6, TL); put('walls1', BX1, 6, TR)
for x in range(BX0+1, BX1):
    put('walls1', x, 6, T_DOWN if x == 24 else HCAP)
for y in (7, 8):
    put('walls1', BX0, y, VWALL); put('walls1', BX1, y, VWALL)
    put('walls1', 24, y, VWALL)
    for x in range(BX0+1, BX1):
        if x != 24:
            put('walls1', x, y, FACE_N1 if y == 7 else FACE_N2)

# --- side walls
for y in range(9, BY1):
    put('walls1', BX0, y, T_EAST if y == 17 else VWALL)
    put('walls1', BX1, y, T_WEST if y == 21 else VWALL)

# --- bottom wall (y30 cap, faces y31-32), entrance gap x15..17
put('walls1', BX0, 30, BL); put('walls1', BX1, 30, BR)
for x in range(BX0+1, BX1):
    if 15 <= x <= 17:
        continue
    if x == 14: g = DOOR_L
    elif x == 18: g = DOOR_R
    elif x == 24: g = T_UP
    else: g = HCAP
    put('walls1', x, 30, g)
for y in (31, 32):
    for x in range(BX0, BX1+1):
        if 15 <= x <= 17:
            continue
        put('walls1', x, y, FACE_S)

# --- divider y17 (meeting room south), span x8..24, door x12..13
for x in range(BX0+1, 24):
    if 12 <= x <= 13:
        continue
    g = DOOR_L if x == 11 else DOOR_R if x == 14 else HCAP
    put('walls1', x, 17, g)
put('walls1', 24, 17, T_WEST)
for y in (18, 19):
    for x in range(9, 24):
        if 12 <= x <= 13:
            continue
        put('walls1', x, y, FACE_N1 if y == 18 else FACE_N2)

# --- divider y21 (desk room south), span x24..47, door x35..36
put('walls1', 24, 21, T_EAST)
for x in range(25, BX1):
    if 35 <= x <= 36:
        continue
    g = DOOR_L if x == 34 else DOOR_R if x == 37 else HCAP
    put('walls1', x, 21, g)
for y in (22, 23):
    for x in range(25, BX1):
        if 35 <= x <= 36:
            continue
        put('walls1', x, y, FACE_N1 if y == 22 else FACE_N2)

# --- interior vertical x24: passages y12-13 (meeting<->desks) and
#     y25-26 (waiting<->kitchen)
seg = [(7, VWALL), (8, VWALL), (9, VEND_CAP), (10, VEND_F1), (11, VEND_F2),
       (14, VSTART), (15, VWALL), (16, VWALL),
       (18, VWALL), (19, VWALL), (20, VWALL),
       (22, VEND_CAP), (23, VEND_F1), (24, VEND_F2),
       (27, VSTART), (28, VWALL), (29, VWALL)]
for y, g in seg:
    put('walls1', 24, y, g)

for i, gid in enumerate(G['walls1']):
    if gid:
        G['collisions'][i] = COLLIDE

# ================================================================ interior
# --- Meeting room (x9..23, y9..16)
stamp(24, 1, 3, 3, 10, 7)          # whiteboard on wall
stamp(11, 1, 2, 2, 15, 7)          # window
stamp(11, 1, 2, 2, 19, 7)          # window
put('above2', 13, 7, 183)          # wall clock
stamp(25, 8, 4, 5, 15, 10)         # long meeting table + 8 chairs
put('furniture1', 9, 9, E+506)     # fern
put('furniture1', 23, 9, E+506)
put('furniture2', 9, 15, 91); put('furniture2', 9, 16, 103)
put('furniture2', 23, 15, 91); put('furniture2', 23, 16, 103)
collide(9, 16); collide(23, 16); collide(9, 9); collide(23, 9)
collide_rect(10, 9, 12, 9)         # under whiteboard

# --- Desk room (x25..46, y9..20): 5 quad pods = 20 desks
for x in (27, 31, 35, 39, 43):
    stamp(11, 1, 2, 2, x, 7)       # windows
for px in (27, 34, 41):
    stamp(10, 3, 4, 5, px, 9)      # top row pods
for px in (30, 38):
    stamp(10, 3, 4, 5, px, 15)     # bottom row pods
stamp(19, 12, 3, 2, 44, 18)        # printer/copier corner
put('furniture1', 25, 9, E+506)
put('furniture2', 25, 19, 91); put('furniture2', 25, 20, 103)
put('furniture2', 46, 9, 91); put('furniture2', 46, 10, 103)
collide(25, 20); collide(46, 10); collide(25, 9)

# --- Kitchen (x25..46, y24..29)
T = 1557  # WA_Tables firstgid
east_counter = [
    (45, 24, T+78), (46, 24, T+79),
    (45, 25, T+88), (46, 25, T+89),
    (46, 26, T+99),
    (45, 27, T+108), (46, 27, T+109),
    (45, 28, T+118), (46, 28, T+119),
]
for x, y, g in east_counter:
    put('furniture2', x, y, g); collide(x, y)
collide(45, 26)
put('furniture3', 45, 24, 167)     # appliances on countertop
put('furniture3', 46, 24, 155)
put('furniture3', 46, 25, 165)
put('furniture3', 46, 27, 213)
put('furniture2', 44, 28, 169)     # trash bin
collide(44, 28)

S = 1375  # WA_Seats firstgid
cafe_tables = [(28, 25), (31, 25), (34, 25), (38, 25), (41, 25)]
for x, y in cafe_tables:
    put('furniture2', x, y,   S+46)     # chair facing down
    put('furniture2', x, y+1, T+130)    # round table
    put('furniture2', x, y+2, S+47)     # chair facing up
    collide(x, y+1)
put('furniture1', 25, 29, E+506)
put('furniture1', 30, 28, E+579)
put('furniture1', 40, 28, E+584)

# --- Waiting room (x9..23, y20..29)
stamp(1, 2, 5, 4, 10, 20)          # lounge set A
stamp(1, 2, 5, 4, 18, 25)          # lounge set B
stamp(6, 6, 2, 2, 21, 20)          # bookshelf
put('furniture2', 9, 20, 91); put('furniture2', 9, 21, 103)
put('furniture2', 9, 28, 91); put('furniture2', 9, 29, 103)
collide(9, 21); collide(9, 29)
put('furniture1', 13, 28, E+506)
put('furniture1', 19, 20, E+578)

for x in (15, 16, 17):             # spawn just inside the entrance
    put('start', x, 27, START)

# ================================================================ exterior
COBBLE = E+650
fill('floor1', 15, 33, 17, 42, COBBLE)
for y in (43, 44):                 # pier
    put('floor2', 16, y, E+808)
    G['collisions'][y*W+16] = 0
put('floor2', 16, 45, E+833)
G['collisions'][45*W+16] = 0
put('furniture1', 19, 43, E+818); put('furniture1', 20, 43, E+819)
put('furniture1', 19, 44, E+843); put('furniture1', 20, 44, E+844)
for x, y in [(12, 44), (25, 44), (40, 44), (5, 1), (50, 44)]:
    put('furniture1', x, y, E+659)          # ducks
for x, y in [(9, 44), (30, 45), (44, 43), (2, 20), (53, 25), (28, 1)]:
    put('furniture1', x, y, E+656 if (x+y) % 2 else E+681)   # lilies

def tall_tree(x, y, base):
    put('above1', x, y,   E+base);    put('above1', x+1, y,   E+base+1)
    put('above1', x, y+1, E+base+25); put('above1', x+1, y+1, E+base+26)
    put('furniture1', x, y+2, E+base+50); put('furniture1', x+1, y+2, E+base+51)
    collide(x, y+2); collide(x+1, y+2)

def short_tree(x, y, base):
    for i in range(3):
        put('above1', x+i, y,   E+base+i)
        put('above1', x+i, y+1, E+base+25+i)
        put('furniture1', x+i, y+2, E+base+50+i)
    collide(x+1, y+2)

pine = tall_tree
TALL = [0, 3, 6, 9, 12]
SHORT = [75, 78, 81, 84, 87]
PINES = [275, 278, 281]

tops = [(4, 'p'), (9, 't'), (14, 's'), (19, 'p'), (24, 't'),
        (29, 's'), (34, 'p'), (39, 't'), (44, 's'), (49, 'p')]
for x, kind in tops:
    if kind == 't': tall_tree(x, 3, random.choice(TALL))
    elif kind == 's': short_tree(x, 3, random.choice(SHORT))
    else: pine(x, 3, random.choice(PINES))

for y in (9, 15, 21, 27):
    pine(4, y, random.choice(PINES))
    tall_tree(49, y+2, random.choice(TALL))
tall_tree(4, 33, random.choice(TALL))

garden = [(7, 34, 's'), (11, 37, 'p'), (20, 34, 't'), (25, 38, 's'),
          (31, 34, 'p'), (36, 37, 't'), (42, 34, 's'), (48, 37, 'p'),
          (22, 39, 'p'), (45, 39, 't')]
for x, y, kind in garden:
    if kind == 't': tall_tree(x, y, random.choice(TALL))
    elif kind == 's': short_tree(x, y, random.choice(SHORT))
    else: pine(x, y, random.choice(PINES))

BUSH_PAIRS = [(E+450, E+451), (E+452, E+453)]
BUSH_SINGLE = E+455
ROCK = [E+476, E+479, E+480]
FLOWERS = [E+525, E+526, E+529, E+531, E+533, E+575, E+577, E+581,
           E+600, E+601, E+603, E+606, E+608]

def cell_free(x, y):
    if not is_grass(x, y):
        return False
    if BX0-1 <= x <= BX1+1 and BY0-1 <= y <= 33:
        return False
    if 14 <= x <= 18 and y >= 32:
        return False
    i = y*W+x
    return (G['furniture1'][i] == 0 and G['above1'][i] == 0
            and G['collisions'][i] == 0 and G['floor2'][i] == 0)

placed, attempts = 0, 0
while placed < 26 and attempts < 3000:
    attempts += 1
    x = random.randint(3, 52)
    y = random.choice(list(range(3, 6)) + list(range(33, 43)))
    if not cell_free(x, y):
        continue
    r = random.random()
    if r < 0.18:
        if x < 52 and cell_free(x+1, y) and random.random() < 0.5:
            a, b = random.choice(BUSH_PAIRS)
            put('furniture1', x, y, a); put('furniture1', x+1, y, b)
            collide(x, y); collide(x+1, y)
        else:
            put('furniture1', x, y, BUSH_SINGLE); collide(x, y)
    elif r < 0.32:
        put('furniture1', x, y, random.choice(ROCK)); collide(x, y)
    else:
        put('floor2', x, y, random.choice(FLOWERS))
    placed += 1
for _ in range(14):
    x = random.choice([3, 4, 5, 6, 7, 48, 49, 50, 51, 52])
    y = random.randint(6, 32)
    if cell_free(x, y):
        put('floor2', x, y, random.choice(FLOWERS))

# ================================================================ objects
def area(oid, name, tx, ty, tw, th, props):
    return {"class": "area", "id": oid, "name": name,
            "x": tx*32, "y": ty*32, "width": tw*32, "height": th*32,
            "rotation": 0, "visible": True, "properties": props}

def p(name, ptype, value):
    return {"name": name, "type": ptype, "value": value}

objects = [
    area(1, "jitsiMeetingRoom", 9, 9, 15, 8, [
        p("jitsiRoom", "string", "Meeting Room"),
        p("focusable", "bool", True),
        p("zoom_margin", "float", 1.0),
    ]),
    area(2, "silentDeskRoom", 25, 9, 22, 12, [
        p("silent", "bool", True),
    ]),
]
oid = 3
for i, (x, y) in enumerate(cafe_tables, 1):
    objects.append(area(oid, f"cafeTable{i}", x, y, 1, 3, [
        p("jitsiRoom", "string", f"Cafe-{i}"),
        p("jitsiTrigger", "string", "onaction"),
        p("jitsiTriggerMessage", "string",
          "Press SPACE to join the 1:1 conversation"),
        p("focusable", "bool", True),
        p("zoom_margin", "float", 0.5),
    ]))
    oid += 1

# ================================================================ assemble
def tilelayer(lid, name, data):
    return {"id": lid, "name": name, "type": "tilelayer", "visible": True,
            "opacity": 1, "x": 0, "y": 0, "width": W, "height": H,
            "data": data}

layers, lid = [], 1
for name in ['start', 'collisions', 'floor1', 'floor2', 'walls1', 'walls2',
             'furniture1', 'furniture2', 'furniture3']:
    layers.append(tilelayer(lid, name, G[name])); lid += 1
layers.append({"id": lid, "name": "floorLayer", "type": "objectgroup",
               "visible": True, "opacity": 1, "x": 0, "y": 0,
               "draworder": "topdown", "objects": objects}); lid += 1
for name in ['above1', 'above2']:
    layers.append(tilelayer(lid, name, G[name])); lid += 1

tmj = {
    "compressionlevel": -1,
    "height": H, "width": W,
    "infinite": False,
    "orientation": "orthogonal",
    "renderorder": "right-down",
    "tiledversion": "1.10.2",
    "tileheight": 32, "tilewidth": 32,
    "type": "map", "version": "1.10",
    "nextlayerid": lid,
    "nextobjectid": oid,
    "properties": [
        p("mapName", "string", "Island Virtual Office"),
        p("mapDescription", "string",
          "A cozy island office: meeting room, 20 desks, kitchen with 1:1 tables, waiting lounge, gardens and the sea."),
        p("mapCopyright", "string",
          "Tilesets: WorkAdventure (https://workadventu.re) - CC-BY-SA 3.0"),
    ],
    "tilesets": copy.deepcopy(OFFICE['tilesets']),
    "layers": layers,
}

os.makedirs('/home/claude/virtual-office/tilesets', exist_ok=True)
with open('/home/claude/virtual-office/map.tmj', 'w') as f:
    json.dump(tmj, f)
print("map.tmj written:", W, "x", H)
