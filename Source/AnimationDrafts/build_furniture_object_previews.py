"""Add synchronized object motion to the local furniture animation review scenes."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_furniture_previews as actors


R = actors.rig_tools
UP, X, Y = actors.UP, actors.RGT, actors.FWD
OUTPUT = actors.OUTPUT.parent / "furniture-object-review"
SOURCE_COPIER = R.RESEARCH / "copier-animation-preview" / "Compact Walk-Up Copier Preview.blend"


def sample(keys, f):
    return R.sample(keys, f)


def path(keys, f):
    for (a, start), (b, finish) in zip(keys, keys[1:]):
        if f <= b:
            return Vector(start).lerp(Vector(finish), max(0., (f - a) / (b - a)))
    return Vector(keys[-1][1])


def pulse(frame, beats, rise=2, release=3):
    return max((max(0, 1 - abs(frame - beat) / (rise if frame <= beat else release)) for beat in beats), default=0)


def keys_linear(action):
    if action:
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"


def key_transform(obj, f, location=None, rotation=None):
    if location is not None:
        obj.location = location
        obj.keyframe_insert(data_path="location", frame=f)
    if rotation is not None:
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = rotation.to_quaternion()
        obj.keyframe_insert(data_path="rotation_quaternion", frame=f)


def emissive(obj, color):
    material = obj.data.materials[0].copy()
    obj.data.materials[0] = material
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Emission Color"].default_value = (*color, 1)
    return shader.inputs["Emission Strength"]


def light_key(strength, f, value):
    strength.default_value = value
    strength.keyframe_insert("default_value", frame=f)


def box(collection, name, center, size, mat):
    verts = [tuple(center[i] + bits[i] * size[i] * .5 for i in range(3))
             for bits in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    return R.mesh_object(collection, name, verts, [(3,2,1,0),(4,5,6,7),(0,1,5,4),
                                                  (1,2,6,5),(2,3,7,6),(3,0,4,7)], mat)


def sphere(collection, name, radius, color):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=radius)
    obj = bpy.context.object
    obj.name = name
    for previous in list(obj.users_collection):
        previous.objects.unlink(obj)
    collection.objects.link(obj)
    obj.data.materials.append(R.material(name, color))
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


class Shot:
    def __init__(self, index, title):
        self.title = title
        filename = (SOURCE_COPIER if index == 0 else
                    actors.OUTPUT / f"{index:02d} {title}" / (title + " Preview.blend"))
        bpy.ops.wm.open_mainfile(filepath=str(filename))
        self.scene = bpy.context.scene
        self.open_frame = self.scene.frame_current
        self.end = self.scene.frame_end
        self.scene.frame_set(1)
        self.folder = OUTPUT / f"{index:02d} {title}"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.fixture = next(c for c in self.scene.collection.children
                            if c.name.endswith(("stationary furniture", "• fixed")))
        self.objects = {o.name: o for o in self.scene.objects}
        self.moving = actors.collection("Animated furniture parts and feedback")
        self.changed = set()
        self.curves = []
        self.samples = []
        self.hand_cues = []

    def obj(self, name):
        return self.objects[name]

    def actor(self, prefix):
        return next(o for o in self.scene.objects if o.type == "ARMATURE" and o.name.lower().startswith(prefix.lower()))

    def parts(self, stem):
        return sorted((o for o in self.fixture.objects if o.name == stem or o.name.startswith(stem + ".")),
                      key=lambda o: (o.location.x, o.location.y, o.name))

    def use(self, obj):
        self.changed.add(obj.name)
        return obj

    def pivot(self, name, location, children):
        pivot = bpy.data.objects.new(name, None)
        self.moving.objects.link(pivot)
        pivot.location = location
        pivot.empty_display_size = .015
        bpy.context.view_layer.update()
        for child in children:
            self.use(child)
            transform = child.matrix_world.copy()
            child.parent = pivot
            child.matrix_world = transform
        return pivot

    def mark(self, f, name):
        self.scene.timeline_markers.new(name, frame=f)

    def check_motion(self, obj, f0, f1, minimum=.001):
        self.samples.append((obj, f0, f1, minimum))

    def save(self):
        for obj in (*self.scene.objects, *self.curves):
            if obj.animation_data:
                keys_linear(obj.animation_data.action)
        self.scene.frame_set(1)
        still = [(obj, obj.matrix_world.copy()) for obj in self.fixture.objects if obj.name not in self.changed]
        for f in range(1, self.end+1):
            self.scene.frame_set(f)
            assert all((obj.matrix_world == base) for obj, base in still), (self.title, f, "stationary furniture")
        for obj, f0, f1, minimum in self.samples:
            self.scene.frame_set(f0)
            start = obj.matrix_world.copy()
            self.scene.frame_set(f1)
            end = obj.matrix_world
            shift = (start.translation-end.translation).length
            angle = start.to_quaternion().rotation_difference(end.to_quaternion()).angle
            assert max(shift, angle) >= minimum, (self.title, obj.name, shift, angle)
        for f, rig, side, local, expected in self.hand_cues:
            self.scene.frame_set(f)
            palm = rig.pose.bones[actors.HAND_PREFIXES[side] + "Palm"]
            error = ((rig.matrix_world @ palm.matrix @ local) - expected()).length
            assert error < .008, (self.title, f, side, round(error*1000,2))
        print(f"{self.title}: {len(still)} static fixture parts, {len(self.samples)} motion checks, "
              f"{len(self.hand_cues)} hand contacts")
        self.scene.frame_set(self.open_frame)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / f"{self.title} Object Preview.blend"), compress=True)


def correct_hand(shot, rig, side, f, delta):
    if delta.length_squared < 1e-12:
        return
    prefix = actors.HAND_PREFIXES[side]
    upper, lower, palm = [rig.pose.bones[prefix + part] for part in ("Upperarm", "Forearm", "Palm")]
    joint = lambda bone: rig.matrix_world @ bone.head
    rotations = [(rig.matrix_world @ b.matrix).to_quaternion() for b in (upper, lower, palm)]
    shoulder, elbow, wrist = R.limb_joints(rig, upper.name, lower.name, palm.name, joint(palm)+delta, joint(lower))
    for bone, base, direction in ((upper, rotations[0], elbow-shoulder), (lower, rotations[1], wrist-elbow)):
        rotation = (base @ Y).rotation_difference(direction) @ base
        R.aim(rig, bone.name, rotation)
    R.aim(rig, palm.name, rotations[2])
    for bone in (upper, lower, palm):
        action = rig.animation_data.action
        curves = [action.fcurves.find(bone.path_from_id("rotation_quaternion"), index=i) for i in range(4)]
        current = bone.rotation_quaternion
        if all(curves) and sum(curve.evaluate(f)*current[i] for i,curve in enumerate(curves)) < 0:
            current.negate()
        bone.keyframe_insert("rotation_quaternion", frame=f, group=bone.name)


def detail_camera(shot, name, f0, f1, position, aim, scale):
    wide = shot.scene.camera
    camera = wide.copy()
    camera.data = wide.data.copy()
    camera.name = name
    shot.moving.objects.link(camera)
    camera.location = position
    camera.rotation_euler = (Vector(aim)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale = scale
    for frame, label, source in ((1,"Wide review",wide),(f0,name,camera),(f1,"Return to wide",wide)):
        shot.scene.timeline_markers.new(label, frame=frame).camera=source


def copier(shot):
    panel = shot.obj("On-screen control.001")
    strength = emissive(panel, (.27,.88,.51))
    shot.curves.append(panel.data.materials[0].node_tree)
    paper = shot.obj("Paper • removable preview prop")
    paper_material = paper.data.materials[0]
    width_min = min(v.co.x for v in paper.data.vertices)
    width_max = max(v.co.x for v in paper.data.vertices)
    back = max(v.co.y for v in paper.data.vertices)
    front = min(v.co.y for v in paper.data.vertices)
    z = max(v.co.z for v in paper.data.vertices)
    rest = paper.matrix_world.copy()
    strip_count = 16
    quads = [(j,j+2,j+3,j+1) for j in range(0,strip_count*2,2)]
    feed = R.mesh_object(shot.moving, "Sheet emerging from output slot", [(0,0,0)]*34, quads, paper_material)
    feed.shape_key_add(name="Basis")
    for f in range(39,61):
        fraction = sample([(39,0),(59,1)],f)
        deformation = feed.shape_key_add(name=f"Feed frame {f}")
        for j in range(strip_count+1):
            step = j/strip_count
            for k,x in enumerate((width_min,width_max)):
                point = rest @ Vector((x,back+(front-back)*step*fraction,z))
                point.y += .014*(1-fraction)
                point.z += .048*(1-fraction)*(1-.65*step)
                deformation.data[j*2+k].co = point
        for cue,value in ((f-1,0),(f,1),(f+1,0)):
            deformation.value=value
            deformation.keyframe_insert("value",frame=cue)
    shot.curves.append(feed.data.shape_keys)
    for f in range(1,shot.end+1):
        light_key(strength,f,.08 + .65*pulse(f,(22,),1,5) +
                  .35*sample([(1,0),(23,0),(26,1),(59,1),(65,0)],f))
        feed.hide_render = feed.hide_viewport = not 40<=f<=58
        paper.hide_render = paper.hide_viewport = f<59
        for obj in (feed,paper):
            obj.keyframe_insert("hide_render",frame=f)
            obj.keyframe_insert("hide_viewport",frame=f)
    shot.mark(40,"Feed paper")
    shot.mark(59,"Output ready")
    detail_camera(shot,"Output tray detail",39,62,(-1.06,-1.70,.84),(-.035,-.12,.675),.49)
    rig=shot.actor("Software Inc")
    shot.hand_cues.append((22,rig,"R",R.INDEX,lambda:shot.obj("Start • index pad").location))
    shot.hand_cues.append((66,rig,"R",R.PINCH,lambda:shot.obj("Paper • right front edge").location))
    shot.check_motion(paper,66,80,.18)


def arcade(shot):
    rig = shot.actor("Arcade")
    knob = shot.obj("Red joystick ball")
    anchor = shot.obj("Joystick grip")
    pivot = shot.pivot("ArcadeJoystick • deck pivot", shot.obj("Joystick collar").location.copy(),
                       [shot.obj("Joystick shaft"),knob])
    # Move the hand target with the top of the short stick.
    base_point = pivot.matrix_world.inverted() @ anchor.location
    buttons = [shot.use(button) for button in shot.parts("Action button")]
    buttons.sort(key=lambda o:o.location.x)
    starts = [o.location.copy() for o in buttons]
    hits = ((34,53),(42,72,78),(63,86))
    screen = shot.obj("Curved CRT glass")
    strength = emissive(screen,(.035,.25,.24))
    shot.curves.append(screen.data.materials[0].node_tree)
    tint = R.material("Arcade sprite",(.12,.69,.56))
    spark = R.material("Arcade shot",(.80,.52,.14))
    for mat in (tint,spark):
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Emission Color"].default_value = mat.diffuse_color
        shader.inputs["Emission Strength"].default_value = .70
    # Place sprites against the curved glass rather than a plane in front of the bezel.
    globe = BVHTree.FromPolygons([screen.matrix_world @ v.co for v in screen.data.vertices],
                                 [p.vertices[:] for p in screen.data.polygons])

    def sprite_depth(x,z):
        pos,_,_,_ = globe.ray_cast(Vector((x,-.55,z)),Y)
        assert pos is not None
        return pos.y-.0025

    player = box(shot.moving,"CRT • player ship",(0,0,0),(.048,.002,.018),tint)
    for row in range(2):
        for i in range(7):
            x,z=(i-3)*.047,1.355+row*.035
            box(shot.moving,f"CRT • target {row+1}.{i+1}",(x,sprite_depth(x,z),z),(.022,.002,.013),tint)
    bolt = box(shot.moving,"CRT • pulse",(0,0,0),(.008,.002,.030),spark)
    all_hits = sorted(n for group in hits for n in group)
    for f in range(1,shot.end+1):
        shot.scene.frame_set(f)
        live=sample([(1,0),(8,0),(23,1),(89,1),(100,0)],f)
        steered=sample([(1,0),(31,-17),(43,19),(52,-16),(61,13),(77,-19),(88,0)],f)
        angle=math.radians(steered*.49*live)
        key_transform(pivot,f,rotation=Matrix.Rotation(angle,3,"Y"))
        bpy.context.view_layer.update()
        moved=pivot.matrix_world @ base_point
        correct_hand(shot,rig,"L",f,(moved-anchor.location)*live)
        for i,obj in enumerate(buttons):
            down=-UP*.0040*pulse(f,hits[i],2,2)
            key_transform(obj,f,starts[i]+down)
            if f in hits[i]:
                correct_hand(shot,rig,"R",f,down)
                reference=shot.obj(f"Button {i+1}").location.copy()+down
                shot.hand_cues.append((f,rig,"R",R.INDEX,lambda point=reference:point))
        light_key(strength,f,.10+.43*live+.13*pulse(f,all_hits,1,2))
        px=sample([(1,0),(23,0),(31,-.14),(43,.135),(52,-.105),(61,.148),(77,-.149),(95,0)],f)
        player.location=(px,sprite_depth(px,1.194),1.194)
        player.keyframe_insert("location",frame=f)
        last=max((n for n in all_hits if n<=f),default=-100)
        bolt.hide_render = bolt.hide_viewport = f-last>6
        if f-last<=6:
            z=1.22+(f-last)*.022
            bolt.location=(px,sprite_depth(px,z),z)
            bolt.keyframe_insert("location",frame=f)
        bolt.keyframe_insert("hide_render",frame=f)
        bolt.keyframe_insert("hide_viewport",frame=f)
    for f in (31,43,63,77):
        shot.hand_cues.append((f,rig,"L",actors.GRIP,lambda:pivot.matrix_world@base_point))
    shot.mark(34,"CRT response")
    shot.check_motion(knob,1,43)
    shot.check_motion(buttons[0],26,34)


SEGMENTS = ((0,1,False),(1,.5,True),(1,-.5,True),(0,-1,False),
            (-1,-.5,True),(-1,.5,True),(0,0,False))
DIGITS = ("012345","12","01346","01236","1256","02356","023456","012","0123456","012356")


def digit_display(shot,name,origin,size,face):
    """A small seven-segment display, with local x common to both layouts."""
    amber=R.material(name+" • segments",(.027,.012,.005))
    result=[]
    for i,(x,y,vertical) in enumerate(SEGMENTS):
        u,v=(.13,.48) if vertical else (.73,.14)
        if face=="up":
            point=origin+Vector((x*size*.42,y*size*.51,0))
            dimensions=(size*u,size*v,.0015)
        else:
            point=origin+Vector((x*size*.42,0,y*size*.51))
            dimensions=(size*u,.0015,size*v)
        obj=box(shot.moving,f"{name} segment {i+1}",point,dimensions,amber)
        strength=emissive(obj,(1,.33,.048))
        shot.curves.append(obj.data.materials[0].node_tree)
        result.append(strength)
    return result


def score_at(display,f,value):
    for i,segment in enumerate(display):
        light_key(segment,f,1.2 if str(i) in DIGITS[value] else .018)


def pinball(shot):
    rig=shot.actor("Pinball")
    knob=shot.obj("Plunger knob")
    shaft_start=knob.location.copy()
    shot.use(knob)
    metal=R.material("Plunger rod • chrome",(.48,.52,.57))
    lever=box(shot.moving,"Exposed plunger shaft",(0,0,0),(.014,1,.014),metal)
    buttons=shot.parts("Side flipper button")
    flips=shot.parts("Flipper")
    beats=((51,62,75,86,99),(56,68,81,91,100))
    pivots, bases=[],[]
    for obj,btn in zip(flips,buttons):
        sign=math.copysign(1,obj.location.x)
        axis=obj.location+Vector((sign*.041,.015,0))
        pivots.append(shot.pivot("Pinball flipper pivot",axis,[obj]))
        bases.append(shot.use(btn).location.copy())
    playfield=shot.obj("Printed pinball playfield")
    playfield_bvh=BVHTree.FromPolygons([playfield.matrix_world @ v.co for v in playfield.data.vertices],
                                        [p.vertices[:] for p in playfield.data.polygons])
    ball=sphere(shot.moving,"Steel pinball",.013,(.55,.62,.67))
    ball.data.materials[0].node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value=.71
    trajectory=[(1,(.255,-.549,0)),(34,(.255,-.549,0)),(42,(.263,.472,0)),
                (46,(.245,.501,0)),(49,(.221,.385,0)),(53,(.072,.343,0)),
                (55,(-.168,.310,0)),(59,(-.232,.262,0)),(64,(-.211,-.105,0)),
                (75,(-.105,-.397,0)),(81,(-.194,.232,0)),(83,(-.245,.397,0)),
                (89,(.061,.417,0)),(92,(.222,.329,0)),(95,(.207,.196,0)),
                (100,(.115,-.405,0)),(109,(.255,.398,0)),(112,(.235,.259,0)),
                (115,(.168,.245,0)),(118,(.105,.108,0)),(119,(.128,-.008,0)),
                (123,(.015,-.557,0)),(125,(0,-.60,0))]
    lamps=shot.parts("Pop bumper lens")
    strengths=[emissive(o,(1,.48,.14)) for o in lamps]
    shot.curves.extend(o.data.materials[0].node_tree for o in lamps)
    digits=[digit_display(shot,f"Pinball score {i+1}",Vector((x,.362,1.206)),.033,"front")
            for i,x in enumerate((-.070,-.023,.024,.071))]
    for old in shot.parts("Score standby segments"):
        old.hide_render=old.hide_viewport=True
    for f in range(1,shot.end+1):
        shot.scene.frame_set(f)
        held=sample([(1,0),(24,0),(33,1),(34,1),(36,0)],f)
        travel=-.073*held
        key_transform(knob,f,shaft_start+Y*travel)
        front=shaft_start.y+travel+.006
        rear=-.688
        key_transform(lever,f,(shaft_start.x,(front+rear)/2,shaft_start.z))
        lever.scale.y=rear-front
        lever.keyframe_insert("scale",frame=f)
        if 24<=f<=33:
            actor_pull=sample([(24,0),(33,1)],f)
            correct_hand(shot,rig,"R",f,Vector((-.010, .006, -.037))*actor_pull)
            if f in (24,33):
                point=shaft_start+Vector((0,travel-.013,.018))
                shot.hand_cues.append((f,rig,"R",actors.GRIP,lambda point=point:point))
        for i,(pivot,button,base) in enumerate(zip(pivots,buttons,bases)):
            sign=-1 if i==0 else 1
            p=pulse(f,beats[i],1,4)
            shift=X*(-sign*.0035*p)
            key_transform(button,f,base+shift)
            key_transform(pivot,f,rotation=Matrix.Rotation(math.radians(-sign*31*p),3,"Z"))
            if f in beats[i]:
                side="L" if i==0 else "R"
                correct_hand(shot,rig,side,f,shift)
                point=base+X*(sign*.011)+shift
                shot.hand_cues.append((f,rig,side,R.INDEX,lambda point=point:point))
        target=path(trajectory,f)
        contact,_,_,_=playfield_bvh.ray_cast(Vector((target.x,target.y,2)), -UP)
        assert contact is not None, ("pinball outside deck", f)
        assert all((target.xy-lamp.location.xy).length >= .050 for lamp in lamps), ("pinball through bumper", f)
        key_transform(ball,f,contact+UP*.013)
        ball.hide_render=ball.hide_viewport=f>=125
        ball.keyframe_insert("hide_render",frame=f)
        ball.keyframe_insert("hide_viewport",frame=f)
        for lamp,inputs in zip(strengths,((55,81),(115,),(118,))):
            light_key(lamp,f,.15+1.45*pulse(f,inputs,2,7))
        score=sum(points for cue,points in ((55,100),(75,250),(81,100),(100,250),(115,100),(118,100)) if f>=cue)
        for display,char in zip(digits,f"{score:04d}"):
            score_at(display,f,int(char))
    shot.mark(35,"Plunger spring")
    shot.mark(55,"First bumper")
    shot.mark(125,"Ball drains")
    shot.check_motion(knob,24,33,.06)
    shot.check_motion(knob,33,37,.06)
    for pivot in pivots:
        shot.check_motion(pivot,46,beats[pivots.index(pivot)][0],.3)


def foosball(shot):
    grips=shot.parts("Ribbed grip")
    rods=shot.parts("Chromed steel rod")
    prefixes=("Chromed steel rod","Ribbed grip","Rod stop","Grip ring","Player head","Player shirt","Player foot")
    all_parts=[p for stem in prefixes for p in shot.parts(stem)]
    shafts=[]
    for i,rod in enumerate(rods):
        group=[p for p in all_parts if abs(p.location.x-rod.location.x)<.012]
        shafts.append((rod.location.x,shot.pivot(f"FoosballRod{i+1:02} • axle",rod.location.copy(),group)))
    ordered={sign:sorted([g for g in grips if g.matrix_world.translation.y*sign>0],key=lambda g:g.matrix_world.translation.x)
             for sign in (-1,1)}
    users=[(shot.actor("Foosball near"),-1,54,(1,2,0)),(shot.actor("Foosball far"),1,99,(2,1,3))]
    for f in range(1,shot.end+1):
        shot.scene.frame_set(f)
        for rig,side,hit,codes in users:
            active=sample([(1,0),(6,0),(24,1),(117,1),(136,0)],f)
            swap=sample([(1,0),(65,0),(82,1)],f)
            shift=sample([(1,0),(27,0),(36,-.025),(44,.033),(49,-.034),(54,0),(61,.020),(69,0),
                          (82,0),(90,-.028),(99,0),(109,.025),(118,0)],f)
            roll=-side*sample([(1,0),(hit-7,0),(hit-3,-27),(hit,38),(hit+5,8),(hit+13,0)],f)
            settings=((1-swap,-side,1),(swap,-side,1),(1,side*.70,-.21))
            for j,(code,(weight,slide,twist)) in enumerate(zip(codes,settings)):
                grip=ordered[side][code]
                pivot=grip.parent
                angle=math.radians(roll*twist*active*weight)
                spin=Matrix.Rotation(angle,3,"Y")
                key_transform(pivot,f,(pivot.location.x,slide*shift*active*weight,pivot.location.z),spin)
                if (j==0 and swap==0) or (j==1 and swap==1) or j==2:
                    # Existing hand curves already contain the axial pull. Add the small wrist shift from the turn.
                    delta=(spin@UP-UP)*(.019*active)
                    arm="R" if j<2 else "L"
                    correct_hand(shot,rig,arm,f,delta)
                    if (j==0 and f==24) or (j==1 and f==hit) or (j==2 and f==24):
                        bpy.context.view_layer.update()
                        point=grip.matrix_world.translation+spin@UP*.019
                        shot.hand_cues.append((f,rig,arm,actors.GRIP,lambda point=point:point))
    ball=shot.use(shot.obj("Ivory foosball"))
    points=[(1,(.073,-.072,.797)),(52,(.073,-.072,.797)),(54,(.080,-.064,.797)),
            (60,(.44,.158,.797)),(68,(.56,-.103,.797)),(79,(.18,-.270,.797)),
            (91,(-.24,.174,.797)),(99,(-.369,.073,.797)),(108,(-.535,.038,.797)),
            (113,(-.665,.014,.797)),(117,(-.703,0,.749))]
    for f in range(1,shot.end+1):
        key_transform(ball,f,path(points,f),Matrix.Rotation((f-52)*.26 if 52<=f<=117 else 0,3,"Y"))
        ball.hide_render=ball.hide_viewport=f>=117
        ball.keyframe_insert("hide_render",frame=f)
        ball.keyframe_insert("hide_viewport",frame=f)
    shot.mark(113,"Ball enters goal")
    shot.check_motion(ball,52,60,.25)
    for x,pivot in shafts:
        if abs(abs(x)-.072)<.012:
            shot.check_motion(pivot,24,36,.004)
        elif abs(abs(x)-.360)<.012:
            shot.check_motion(pivot,82,90,.004)


def air_hockey(shot):
    puck=next(o for o in shot.scene.objects if o.name.startswith("Black puck"))
    # Extend the last shot into the goal after the existing mallet contacts.
    for f,pos in [(113,(.325,-.02,.825)),(119,(.288,.382,.825)),(125,(.075,.717,.825)),
                  (129,(.038,.924,.825)),(131,(.038,.957,.781)),(150,(.038,.957,.781))]:
        keys_linear(puck.animation_data.action)
        key_transform(puck,f,pos)
    for curve in puck.animation_data.action.fcurves:
        if curve.data_path=="location":
            for f in (123,135):
                key=next(k for k in curve.keyframe_points if round(k.co.x)==f)
                curve.keyframe_points.remove(key)
    for f,hidden in ((1,False),(129,False),(130,True)):
        puck.hide_render=puck.hide_viewport=hidden
        puck.keyframe_insert("hide_render",frame=f)
        puck.keyframe_insert("hide_viewport",frame=f)
    displays=[]
    for face in shot.parts("Recessed display glass"):
        for offset in (-.046,.046):
            origin=face.location+Vector((offset,0,.006))
            displays.append(digit_display(shot,"Air hockey score",origin,.033,"up"))
    for old in shot.parts("Score standby segment"):
        old.hide_render=old.hide_viewport=True
    for i,digits in enumerate(displays):
        score_at(digits,1,0)
        score_at(digits,129,0)
        score_at(digits,130,1 if i in (0,3) else 0)
    shot.mark(130,"Goal and score")
    shot.check_motion(puck,113,129,.75)
    shot.check_motion(shot.obj("Near mallet • loose prop"),36,47,.09)


def drafting(shot):
    # The board angle stays constant during drawing. Follow the existing pencil and graphite cues.
    pencil=shot.obj("Pencil • loose preview prop")
    shot.mark(28,"Brace paper")
    shot.mark(82,"Stroke ends")
    shot.check_motion(pencil,40,82,.25)


def cel(shot):
    pane=shot.obj("Frosted blank cel on the lightbox")
    strength=emissive(pane,(.61,.86,.82))
    shot.curves.append(pane.data.materials[0].node_tree)
    sheet=shot.obj("Cel • loose preview prop")
    acetate=emissive(sheet,(.50,.69,.62))
    shot.curves.append(sheet.data.materials[0].node_tree)
    for f in range(1,shot.end+1):
        illuminated=sample([(1,0),(23,0),(29,.72),(119,.72),(126,.28),(141,.05),(158,.05)],f)
        light_key(strength,f,illuminated)
        light_key(acetate,f,illuminated*.47)
    shot.mark(29,"Lightbox comes up")
    shot.mark(125,"Cel leaves the lightbox")
    shot.check_motion(sheet,29,146,.10)


SHOTS=((0,"Compact Walk-Up Copier",copier),(1,"Arcade Cabinet",arcade),(2,"Pinball Machine",pinball),
       (3,"Foosball Table",foosball),(4,"Air Hockey Table",air_hockey),
       (5,"Tilting Drafting Board",drafting),(6,"Cel Animation Desk",cel))


if __name__=="__main__":
    selected={int(s) for s in sys.argv[sys.argv.index("--")+1:]} if "--" in sys.argv else set()
    for number,title,build in SHOTS:
        if not selected or number in selected:
            shot=Shot(number,title)
            build(shot)
            shot.save()
