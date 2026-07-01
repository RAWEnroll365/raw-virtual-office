#!/usr/bin/env python3
"""Generate a premium WorkAdventure virtual office island map (.tmj)."""
import json, random, copy, os

random.seed(42)
FLIP_H = 0x80000000

# Load template map
OFFICE = json.load(open('office.tmj'))
OW, OH = OFFICE['width'], OFFICE['height']

office_layers = {}
def _walk(ls):
    for l in ls:
        if l['type'] == 'tilelayer':
            office_layers[l['name']] = l['data']
        if l['type'] == 'group':
            _walk(l['layers'])
_walk(OFFICE['layers'])

# Dimensions of the new map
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

def is_land(x, y):
    # Main island body
    if 4 <= x <= 47 and 4 <= y <= 35:
        # Round the 4 corners of main island
        if (x < 6 and y < 6) or (x > 45 and y < 6) or (x < 6 and y > 33) or (x > 45 and y > 33):
            return False
        return True
    # Bottom path/bridge extension
    if 14 <= x <= 18 and 36 <= y <= 44:
        return True
    # Islet body
    if 51 <= x <= 54 and 20 <= y <= 30:
        # Round islet corners
        if (x == 51 and y == 20) or (x == 54 and y == 20) or (x == 51 and y == 30) or (x == 54 and y == 30):
            return False
        return True
    # Islet bridge extension
    if 48 <= x <= 50 and 25 <= y <= 27:
        return True
    return False

# Generate terrain tiles
for y in range(H):
    for x in range(W):
        if is_land(x, y):
            r = random.random()
            if r < 0.06:
                put('floor1', x, y, random.choice(GRASS_FLOWER))
            else:
                put('floor1', x, y, random.choice(GRASS_BASE))
        else:
            shallow = any(is_land(x+dx, y+dy)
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

# Building coordinates: x=8..48, y=6..32
BX0, BY0, BX1, BY1 = 8, 6, 48, 32

WOOD, CARPET = B+350, B+360
KITCHEN_FLOOR = B+358

# Fill floors
fill('floor1', BX0, BY0, BX1, BY1+2, WOOD)
fill('floor1', 9, 9, 20, 18, CARPET)            # meeting room carpet
fill('floor1', 22, 22, 47, 31, KITCHEN_FLOOR)   # kitchen tiles
fill('floor1', 9, 21, 20, 24, CARPET)           # waiting lounge A rug
fill('floor1', 9, 26, 20, 31, CARPET)           # waiting lounge B rug

# --- Top wall (y6 cap, faces y7-8)
put('walls1', BX0, 6, TL); put('walls1', BX1, 6, TR)
for x in range(BX0+1, BX1):
    put('walls1', x, 6, T_DOWN if x == 21 else HCAP)
for y in (7, 8):
    put('walls1', BX0, y, VWALL); put('walls1', BX1, y, VWALL)
    put('walls1', 21, y, VWALL)
    for x in range(BX0+1, BX1):
        if x != 21:
            put('walls1', x, y, FACE_N1 if y == 7 else FACE_N2)

# --- Side walls
for y in range(9, BY1):
    # Left wall
    put('walls1', BX0, y, VWALL)
    # Right wall (backdoor at y=25..27 is left open)
    if not (25 <= y <= 27):
        put('walls1', BX1, y, VWALL)

# --- Bottom wall (y32 cap, faces y33-34)
# Main entrance gap at x=14..18 is left open
put('walls1', BX0, 32, BL); put('walls1', BX1, 32, BR)
for x in range(BX0+1, BX1):
    if 14 <= x <= 18:
        continue
    if x == 13: g = DOOR_L
    elif x == 19: g = DOOR_R
    elif x == 21: g = T_UP
    else: g = HCAP
    put('walls1', x, 32, g)
for y in (33, 34):
    for x in range(BX0, BX1+1):
        if 14 <= x <= 18:
            continue
        put('walls1', x, y, FACE_S)

# --- Divider y18 (meeting room south), span x8..21, gap x13..15
for x in range(BX0+1, 21):
    if 13 <= x <= 15:
        continue
    g = DOOR_L if x == 12 else DOOR_R if x == 16 else HCAP
    put('walls1', x, 18, g)
put('walls1', 21, 18, T_WEST)
for y in (19, 20):
    for x in range(9, 21):
        if 13 <= x <= 15:
            continue
        put('walls1', x, y, FACE_N1 if y == 19 else FACE_N2)

# --- Divider y21 (desk room south), span x21..48, gap x33..35
put('walls1', 21, 21, T_EAST)
for x in range(22, BX1):
    if 33 <= x <= 35:
        continue
    g = DOOR_L if x == 32 else DOOR_R if x == 36 else HCAP
    put('walls1', x, 21, g)
for y in (22, 23):
    for x in range(22, BX1):
        if 33 <= x <= 35:
            continue
        put('walls1', x, y, FACE_N1 if y == 22 else FACE_N2)

# --- Interior vertical partition x21: gaps at y=11..13 (meeting/desks) and y=25..27 (waiting/kitchen)
seg = [(7, VWALL), (8, VWALL), (9, VEND_CAP), (10, VEND_F1), (11, VEND_F2),
       (14, VSTART), (15, VWALL), (16, VWALL), (17, VWALL),
       (19, VWALL), (20, VWALL),
       (22, VEND_CAP), (23, VEND_F1), (24, VEND_F2),
       (28, VSTART), (29, VWALL), (30, VWALL), (31, VWALL)]
for y, g in seg:
    put('walls1', 21, y, g)

# Compute wall collisions automatically
for i, gid in enumerate(G['walls1']):
    if gid:
        G['collisions'][i] = COLLIDE

# ================================================================ interior
# --- Meeting room (x9..20, y9..18)
stamp(24, 1, 3, 3, 13, 7)          # whiteboard on wall
stamp(11, 1, 2, 2, 10, 7)          # window
stamp(11, 1, 2, 2, 17, 7)          # window
put('above2', 12, 7, 183)          # wall clock
stamp(25, 8, 4, 5, 12, 11)         # long meeting table + 8 chairs
put('furniture1', 9, 9, E+506)     # fern
put('furniture1', 20, 9, E+506)
put('furniture2', 9, 17, 91); put('furniture2', 9, 18, 103)
put('furniture2', 20, 17, 91); put('furniture2', 20, 18, 103)
collide(9, 18); collide(20, 18); collide(9, 9); collide(20, 9)
collide_rect(13, 9, 15, 9)         # under whiteboard

# --- Desk room (x22..47, y9..21): 8 quad pods = 32 desks
for x in (25, 31, 37, 43):
    stamp(11, 1, 2, 2, x, 7)       # windows
for px in (23, 29, 35, 41):
    stamp(10, 3, 4, 5, px, 8)      # row 1 desk pods (y=8..12)
    stamp(10, 3, 4, 5, px, 15)     # row 2 desk pods (y=15..19)
stamp(19, 12, 3, 2, 45, 19)        # printer/copier corner
put('furniture1', 22, 9, E+506)
put('furniture2', 22, 19, 91); put('furniture2', 22, 20, 103)
put('furniture2', 47, 9, 91); put('furniture2', 47, 10, 103)
collide(22, 20); collide(47, 10); collide(22, 9)

# --- Lounge / Reception (x9..20, y19..31)
stamp(1, 2, 5, 4, 9, 21)           # lounge set A (couch, table, rug)
stamp(1, 2, 5, 4, 15, 26)          # lounge set B
stamp(6, 6, 2, 2, 19, 21)          # bookshelf
put('furniture2', 9, 29, 91); put('furniture2', 9, 30, 103)
collide(9, 30)
# Reception Desk near the entrance
put('furniture2', 11, 30, B+109)   # table
put('furniture2', 12, 30, B+109)
put('furniture2', 11, 31, 1421)    # chair facing up
collide(11, 30); collide(12, 30)

# --- Kitchen / Cafe (x22..47, y22..31)
T = 1557  # WA_Tables firstgid
east_counter = [
    (46, 23, T+78), (47, 23, T+79),
    (46, 24, T+88), (47, 24, T+89),
    (47, 25, T+99),
    (46, 28, T+108), (47, 28, T+109),
    (46, 29, T+118), (47, 29, T+119),
]
for x, y, g in east_counter:
    put('furniture2', x, y, g); collide(x, y)
collide(46, 25)
put('furniture3', 46, 23, 167)     # appliances
put('furniture3', 47, 23, 155)
put('furniture3', 47, 24, 165)
put('furniture3', 47, 28, 213)
put('furniture2', 45, 29, 169)     # trash bin
collide(45, 29)

S = 1375  # WA_Seats firstgid
cafe_tables = [(24, 24), (28, 24), (32, 24), (36, 24), (40, 24)]
for x, y in cafe_tables:
    put('furniture2', x, y,   S+46)     # chair facing down
    put('furniture2', x, y+1, T+130)    # table
    put('furniture2', x, y+2, S+47)     # chair facing up
    collide(x, y+1)
put('furniture1', 22, 31, E+506)
put('furniture1', 26, 30, E+579)
put('furniture1', 38, 30, E+584)

# ================================================================ exterior
# Cobblestone path
COBBLE = E+650
fill('floor1', 15, 33, 17, 39, COBBLE)

# Draw wide 3-tile vertical entrance bridge
def draw_bridge_v(x, y0, y1):
    for y in range(y0, y1+1):
        put('floor2', x-1, y, E+807) # Left edge
        put('floor2', x,   y, E+808) # Middle deck
        put('floor2', x+1, y, E+809) # Right edge
        for dx in (-1, 0, 1):
            G['collisions'][y*W + (x+dx)] = 0

draw_bridge_v(16, 40, 44)

# Bridge posts at y=45
put('floor2', 15, 45, E+832)
put('floor2', 16, 45, E+833)
put('floor2', 17, 45, E+834)
for dx in (-1, 0, 1):
    G['collisions'][45*W + (16+dx)] = 0

# Draw horizontal bridge to islet (width 2, x=48..50, y=25..26)
def draw_bridge_h(x0, x1, y):
    for x in range(x0, x1+1):
        # top deck/rail
        if x == x0:
            put('floor2', x, y, E+800)
        elif x == x1:
            put('floor2', x, y, E+802)
        else:
            put('floor2', x, y, E+801)
        # bottom deck/rail
        if x == x0:
            put('floor2', x, y+1, E+825)
        elif x == x1:
            put('floor2', x, y+1, E+827)
        else:
            put('floor2', x, y+1, E+826)
        
        # clear collisions for the bridge tiles
        G['collisions'][y*W + x] = 0
        G['collisions'][(y+1)*W + x] = 0

draw_bridge_h(48, 50, 25)

# Islet decorations
put('furniture1', 52, 23, E+818); put('furniture1', 53, 23, E+819) # Bench
collide(52, 23); collide(53, 23)
put('furniture2', 52, 27, S+46)     # Chair facing down
put('furniture2', 52, 28, T+130)    # Table
put('furniture2', 52, 29, S+47)     # Chair facing up
collide(52, 28)

# Forest / flora details
for x, y in [(12, 44), (25, 44), (40, 44), (5, 1), (50, 44)]:
    put('furniture1', x, y, E+659)          # ducks
for x, y in [(9, 44), (30, 45), (44, 43), (2, 20), (53, 33), (28, 1)]:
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

TALL = [0, 3, 6, 9, 12]
SHORT = [75, 78, 81, 84, 87]
PINES = [275, 278, 281]

# Trees on the north shore
tops = [(4, 'p'), (9, 't'), (14, 's'), (19, 'p'), (24, 't'),
        (29, 's'), (34, 'p'), (39, 't'), (44, 's'), (49, 'p')]
for x, kind in tops:
    if kind == 't': tall_tree(x, 3, random.choice(TALL))
    elif kind == 's': short_tree(x, 3, random.choice(SHORT))
    else: tall_tree(x, 3, random.choice(PINES))

# Trees on the side shores
for y in (9, 15, 21, 27):
    tall_tree(4, y, random.choice(PINES))
tall_tree(4, 33, random.choice(TALL))

# Garden trees
garden = [(7, 34, 's'), (11, 37, 'p'), (20, 34, 't'), (25, 38, 's'),
          (31, 34, 'p'), (36, 37, 't'), (42, 34, 's'), (48, 37, 'p'),
          (22, 39, 'p'), (45, 39, 't')]
for x, y, kind in garden:
    if kind == 't': tall_tree(x, y, random.choice(TALL))
    elif kind == 's': short_tree(x, y, random.choice(SHORT))
    else: tall_tree(x, y, random.choice(PINES))

# Spawn points inside the lounge
for x in (15, 16, 17):
    put('start', x, 28, START)

BUSH_PAIRS = [(E+450, E+451), (E+452, E+453)]
BUSH_SINGLE = E+455
ROCK = [E+476, E+479, E+480]
FLOWERS = [E+525, E+526, E+529, E+531, E+533, E+575, E+577, E+581,
           E+600, E+601, E+603, E+606, E+608]

def cell_free(x, y):
    if not is_land(x, y):
        return False
    if BX0-1 <= x <= BX1+1 and BY0-1 <= y <= 33:
        return False
    if 14 <= x <= 18 and y >= 32:
        return False
    # Avoid islet bridge and table
    if 48 <= x <= 50 and 24 <= y <= 27:
        return False
    if 51 <= x <= 54 and 20 <= y <= 30:
        # Avoid islet structures
        if y == 23 or y == 28:
            return False
    i = y*W+x
    return (G['furniture1'][i] == 0 and G['above1'][i] == 0
            and G['collisions'][i] == 0 and G['floor2'][i] == 0)

placed, attempts = 0, 0
while placed < 35 and attempts < 4000:
    attempts += 1
    x = random.randint(3, 53)
    y = random.choice(list(range(3, 6)) + list(range(33, 43)) + list(range(20, 31)))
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

# ================================================================ objects
def area(oid, name, tx, ty, tw, th, props):
    return {"class": "area", "id": oid, "name": name,
            "x": tx*32, "y": ty*32, "width": tw*32, "height": th*32,
            "rotation": 0, "visible": True, "properties": props}

def p(name, ptype, value):
    return {"name": name, "type": ptype, "value": value}

objects = [
    area(1, "silentDeskRoom", 22, 7, 26, 15, [
        p("silent", "bool", True),
    ]),
]
oid = 2
for i, (x, y) in enumerate(cafe_tables, 1):
    objects.append(area(oid, f"cafeTable{i}", x, y, 1, 3, [
        p("jitsiRoom", "string", f"CafeTable-{i}"),
        p("jitsiTrigger", "string", "onaction"),
        p("jitsiTriggerMessage", "string",
          "Press SPACE to join the 1:1 conversation"),
        p("focusable", "bool", True),
        p("zoom_margin", "float", 0.5),
    ]))
    oid += 1

# Add private islet Jitsi 1:1 area
objects.append(area(oid, "isletCafeTable", 52, 27, 1, 3, [
    p("jitsiRoom", "string", "IsletCafeTable"),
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
        p("mapName", "string", "Premium Island Virtual Office"),
        p("mapDescription", "string",
          "A cozy premium island office: meeting room, 32 desks, kitchen with 1:1 tables, waiting lounge, islet garden and the sea."),
        p("mapCopyright", "string",
          "Tilesets: WorkAdventure (https://workadventu.re) - CC-BY-SA 3.0"),
    ],
    "tilesets": copy.deepcopy(OFFICE['tilesets']),
    "layers": layers,
}

with open('map.tmj', 'w') as f:
    json.dump(tmj, f)
print("map.tmj written:", W, "x", H)
