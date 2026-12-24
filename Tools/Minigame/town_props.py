"""Town: work fence, arrow boards, barricades with blinking lamps at the building sites; rubbish bags and cardboard boxes by the bins and the shop.
Everything carries the label prefix TP_ and is rebuilt on each run. Commandlet; -basesave writes the level."""
import math
import unreal
P = lambda *a: unreal.log_warning(' '.join(map(str, a)))
V, R = unreal.Vector, unreal.Rotator
LES, EA = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem), unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES.load_level('/Game/Maps/Doboroku_Main')
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in EA.get_all_level_actors():
    if a.get_actor_label().startswith('TP_'): EA.destroy_actor(a)
ALL = EA.get_all_level_actors(); BY = {a.get_actor_label(): a for a in ALL}
PR = '/Game/Doboroku/Props/'
FENCE, ARROW, BLINK = PR + 'SM_TownWorkFence', PR + 'SM_TownArrowBoard', PR + 'SM_TownBlinkFence'
BAG = '/Game/ProceduralBuildingGenerator/Meshes/Slum/Trashbag'
BOX = ['/Game/Modular_Rural_Cabin/Meshes/Props/Cardboard_Box_%d' % i for i in (1, 2, 3, 4, 5)]
made = []


def ground(x, y):
    h = unreal.SystemLibrary.line_trace_single(W, V(x, y, 3000), V(x, y, -300), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [m for m, _ in made], unreal.DrawDebugTrace.NONE, True)
    if not h: return None, ''
    t = h.to_tuple(); a = t[9]
    return t[4].z, a.get_actor_label() if a else '?'


def put(mesh, x, y, yaw, sc, tag, folder, tilt=0, z=None):
    g, who = ground(x, y)
    if z is None: z = g if g is not None else 5
    a = EA.spawn_actor_from_object(unreal.load_asset(mesh), V(x, y, z), R(roll=tilt, pitch=0, yaw=yaw)); a.set_actor_scale3d(V(sc, sc, sc)); a.set_actor_label('TP_%s_%02d' % (tag, len(made))); a.set_folder_path(folder)
    c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.STATIC); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    made.append((a, who)); return a


SEW, ROAD = 'Town/ConstructionSites/Sewage', 'Town/ConstructionSites/Road'
sew, road = [], []
for i in range(-3, 4): sew.append(put(FENCE, -34500 + i * 615, -9080, 180, 1.5, 'Fence', SEW, z=2))
for i in range(3): sew.append(put(FENCE, -31950, -9400 - i * 615, 90, 1.5, 'Fence', SEW, z=2))
for y in (-10250, -11950): sew.append(put(BLINK, -37150, y, 90, 2.2, 'Blink', SEW))
sew.append(put(ARROW, -37150, -11100, 90, 2.2, 'Arrow', SEW))
for x, y, yaw, b in ((-36500, -9500, 20, 0), (-36330, -9560, -15, 1), (-36420, -9420, 50, 3)): sew.append(put(BOX[b], x, y, yaw, 2.6, 'Box', SEW))
for x in (22250, 23350): road.append(put(BLINK, x, -9690, 0, 1.8, 'Blink', ROAD, z=6))
road.append(put(ARROW, 22800, -9640, 180, 1.9, 'Arrow', ROAD, z=6))
bins = sorted(k for k in BY if k.startswith(('NYC_Bin', 'NYC_Trash_Bin')))
for n, k in enumerate(bins):
    if n % 2: continue
    a = BY[k]; l, y = a.get_actor_location(), math.radians(a.get_actor_rotation().yaw)
    # the road is in front of a bin (its +X), so the bags stand beside it along the kerb, on the side where nothing else is near
    near = [b.get_actor_location() for q, b in BY.items() if q != k and q.startswith(('NYC_', 'SF_', 'Tree', 'Bench', 'Lamp'))]
    def spot(sd, al, ac): return l.x - math.sin(y) * al * sd - math.cos(y) * ac, l.y + math.cos(y) * al * sd - math.sin(y) * ac
    def room(sd): q = spot(sd, 250, 30); return min([math.hypot(o.x - q[0], o.y - q[1]) for o in near] or [9999])
    sd = max((1, -1), key=room)
    if room(sd) < 230: P('no room', k, round(room(sd))); continue
    for j, (al, ac, s) in enumerate(((175, 25, 1.0), (320, 45, 0.8))):
        x, yy = spot(sd, al, ac)
        if ground(x, yy)[1].startswith(('Cell', 'Route', 'House')): P('skip', k, j); continue
        put(BAG, x, yy, n * 37 + j * 80, s * 2.4, 'Bag', 'Town/StreetFurniture', z=l.z)
for m in [BAG] + BOX:
    s = unreal.load_asset(m); b = s.get_bounding_box(); P(m.split('/')[-1], [round(v) for v in b.min.to_tuple() + b.max.to_tuple()], s.get_num_triangles(0), len(s.get_editor_property('static_materials')))
for sw, lst in (('BuiltSwitch_SewagePlant', sew), ('BuiltSwitch_RoadPaving', road)):
    s = BY[sw]; h = [x for x in s.get_editor_property('HideWhenBuilt') if x]; was = len(h); s.modify(); s.set_editor_property('HideWhenBuilt', h + lst); P(sw, was, '->', len(s.get_editor_property('HideWhenBuilt')), 'site road in list', any(x.get_actor_label().startswith('Site_') for x in h))
P('made', len(made)); P([(a.get_actor_label(), round(a.get_actor_location().z), w) for a, w in made])
if '-basesave' in unreal.SystemLibrary.get_command_line(): P('SAVED level', LES.save_current_level())
