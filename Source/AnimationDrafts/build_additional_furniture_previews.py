"""Author silent previews for three additional Enterprise Edition interactions."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

import build_furniture_previews as actors
import build_furniture_object_previews as motion

OUTPUT = actors.OUTPUT.parent / "furniture-interaction-batch-2"
LOUNGE = actors.REPO / "Source/LoungeModelDrafts/Lounge Model Drafts.blend"
PROJECTION = actors.REPO / "Source/OfficeModelDrafts/Office Projection Drafts.blend"
rig = actors.rig_tools
V = Vector
Z = V((0, 0, 1))


class Interaction(actors.Review):
    def __init__(self, number, title, template, frames, cues, style):
        super().__init__(number, title, template, frames, cues, style)
        self.moving = actors.collection("Animated furniture parts")

    def animate(self, *objects):
        for obj in objects:
            self.fixed.objects.unlink(obj)
            self.moving.objects.link(obj)


def bounds(obj):
    bpy.context.view_layer.update()
    vertices = [obj.matrix_world @ V(vertex) for vertex in obj.bound_box]
    return tuple(V(function(v[axis] for v in vertices) for axis in range(3))
                 for function in (min, max))


def set_location(obj, frame, point):
    motion.key_transform(obj, frame, location=point)


def key_matrix(obj, frame, point, rotation):
    motion.key_transform(obj, frame, location=point, rotation=rotation)


def key_scale_z(obj, frame, z):
    obj.scale.z = z
    obj.keyframe_insert("scale", index=2, frame=frame)


def recess(review, *panels):
    # The icon meshes are solid behind the visible frame. Open the cavity in this scene.
    cutter = motion.box(review.props, "Temporary retrieval recess cutter", (-.014, -.333, .310),
                        (.400, .226, .106), None)
    lining = rig.material("Charcoal retrieval chute", (.028, .032, .036))
    bpy.context.view_layer.update()
    for panel in panels:
        with bpy.context.temp_override(object=panel):
            for authored_modifier in list(panel.modifiers):
                bpy.ops.object.modifier_apply(modifier=authored_modifier.name)
        panel.data.materials.append(lining)
        cutter.data.materials.clear()
        for mat in panel.data.materials:
            cutter.data.materials.append(mat)
        for face in cutter.data.polygons:
            face.material_index = len(cutter.data.materials) - 1
        modifier = panel.modifiers.new("Cut the recessed product bay", "BOOLEAN")
        modifier.operation = "DIFFERENCE"
        modifier.object = cutter
        with bpy.context.temp_override(object=panel):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def vending(template):
    title = "Retro Push-Button Vending Machine"
    review = Interaction(1, title, template, 144, [
        (1, "Ready"), (23, "Select snack"), (34, "Product drops inside chute"),
        (53, "Open retrieval door"), (76, "Grip packet"), (89, "Close door"),
        (125, "Hold snack"), (144, "End"),
    ], title)
    objects = actors.objects_at(LOUNGE, title, review.fixed, is_scene=True)
    button = objects["Physical push button.005"]
    flap = objects["Black swing-down retrieval door"]
    display = objects["Teal header inset"]
    review.animate(button, flap, display)
    recess(review, objects["Rounded enamel vending cabinet"], objects["Chrome retrieval surround"])

    actor = review.actor("Select and collect snack", (-.082, -.768, 0), 180)
    button_home = button.location.copy()
    low, _ = bounds(button)
    button_face = V((button_home.x, low.y, button_home.z))
    flap_home = flap.location.copy()
    hinge = flap_home - Z * .054
    door_grip = V((.036, -.386, .349))
    packet = motion.box(review.props, "Vendable blue snack packet", (0, 0, 0), (.083, .040, .028),
                        rig.material("Blue snack wrapper", (.095, .26, .66)))
    stripe = motion.box(review.props, "Snack packet label", (0, 0, .015), (.028, .039, .002),
                        rig.material("Ivory snack label", (.90, .75, .45)))
    stripe.parent = packet
    glow = motion.emissive(display, (.13, .80, .83))
    delivery = V((.034, -.374, .295))
    packet_grip = delivery + V((.006, -.019, .009))
    pick = actors.hand(packet_grip, (.03, 1, -.10))
    review.anchor("Selection button face", button_face)
    review.anchor("Hinge", hinge)
    review.anchor("Packet at pickup", packet_grip)

    bend = [(1, 0), (32, 0), (51, 1), (84, 1), (116, 0), (144, 0)]
    press = [(1, 0), (20, 0), (23, 1), (26, 1), (30, 0), (144, 0)]
    door = [(1, 0), (53, 0), (67, 83), (83, 83), (97, 0), (144, 0)]
    route = [(1, (.034, -.250, .455)), (33, (.034, -.250, .455)),
             (40, (.034, -.250, .289)), (44, (.034, -.257, .287)),
             (66, (.034, -.257, .287)), (72, delivery), (76, delivery)]
    grip_offset = None
    for frame in range(1, review.end + 1):
        dip = actors.scalar(bend, frame)
        depth = actors.scalar(press, frame) * .009
        opening = math.radians(actors.scalar(door, frame))
        rotation = Matrix.Rotation(opening, 3, "X")
        flap_touch = hinge + rotation @ (door_grip - hinge)
        tap_point = button_face + V((0, depth, 0))
        tap = actors.hand(tap_point, (0, 1, .08), "tap")
        door_hand = actors.hand(flap_touch, (.10, 1, -.26), "pinch")
        drop_hand = actors.hand((.087, -.470, .395), (-.08, 1, -.55))
        lift = actors.hand((.146, -.637, .794), (.04, .80, .54), roll=-14)
        shift = (0, .054 * dip, -.365 * dip)
        right = actors.hands([(1, actor.idle("R")), (23, tap), (26, tap),
                              (34, actor.idle("R")), (46, drop_hand), (53, door_hand), (67, door_hand),
                              (71, actors.hand(packet_grip - V((0, .095, 0)), (0, 1, .02))),
                              (76, pick), (81, actors.hand(packet_grip - V((0, .157, 0)), (0, 1, .16))),
                              (116, lift), (144, lift)], frame)
        left = actor.idle("L", shift)
        actor.pose(frame, right, left, shift=shift, lean=14 * dip,
                   nod=actors.scalar([(1, 2), (31, 2), (52, 20), (82, 17), (116, 11), (144, 8)], frame))
        set_location(button, frame, button_home + V((0, depth, 0)))
        key_matrix(flap, frame, hinge + rotation @ (flap_home - hinge), rotation)
        motion.light_key(glow, frame, actors.scalar([(1, .06), (22, .06), (23, 1), (40, .6),
                                                     (58, .06), (144, .06)], frame))
        if frame <= 76:
            set_location(packet, frame, actors.vector(route, frame))
        if frame == 76:
            grip_offset = actor.wrist("R").inverted() @ Matrix.Translation(delivery)
        if frame > 76:
            carried = actor.wrist("R") @ grip_offset
            key_matrix(packet, frame, carried.translation, carried)
        elif frame == 76:
            key_matrix(packet, frame, delivery, Matrix.Identity(3))
        if frame in (23, 26):
            review.check(frame, actor, "R", tap_point, actors.INDEX, "Button press")
        if frame in (53, 60, 67):
            review.check(frame, actor, "R", flap_touch, actors.PINCH, "Retrieval flap")
        if frame == 76:
            review.check(frame, actor, "R", packet_grip, actors.GRIP, "Snack grip")
    review.save((2.85, -2.22, 1.33), (-.06, -.32, .72), 2.15, 76)


def cup_mesh(review):
    # Revolve one paper wall with a rolled lip, an interior, and closed floor.
    profile = [(0, 0), (.024, 0), (.032, .064), (.033, .067), (.030, .068),
               (.027, .065), (.022, .005), (0, .005)]
    sides = 32
    vertices = [(radius * math.cos(i * math.tau / sides), radius * math.sin(i * math.tau / sides), z)
                for radius, z in profile for i in range(sides)]
    faces = [tuple((row + dy) * sides + (i + dx) % sides
                   for dy, dx in ((0, 0), (0, 1), (1, 1), (1, 0)))
             for row in range(len(profile) - 1) for i in range(sides)]
    cup = rig.mesh_object(review.props, "Cream paper drinking cup", vertices, faces,
                          rig.material("Cream paper cup", (.85, .80, .65)))
    for face in cup.data.polygons:
        face.use_smooth = True
    return cup


def cylinder(review, name, radius, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=1)
    obj = bpy.context.object
    obj.name = name
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    review.props.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def cooler(template):
    title = "Bottled Cooler with Cup Dispenser"
    review = Interaction(2, title, template, 151, [
        (1, "Cup in hand"), (29, "Position under spout"), (40, "Press paddle and fill"),
        (77, "Release paddle"), (109, "Sip"), (140, "Cup lowered"), (151, "End"),
    ], title)
    objects = actors.objects_at(LOUNGE, title, review.fixed, is_scene=True)
    paddle = objects["Cool water paddle.001"]
    nozzle = objects["Short water nozzle.001"]
    review.animate(paddle)
    actor = review.actor("Fill paper cup and drink", (.149, -.414, 0), 180)
    paddle_home = paddle.location.copy()
    paddle_low, _ = bounds(paddle)
    paddle_face = V((paddle_home.x, paddle_low.y, paddle_home.z))
    nozzle_low, nozzle_high = bounds(nozzle)
    mouth = (nozzle_low + nozzle_high) * .5
    mouth.z = nozzle_low.z
    cup = cup_mesh(review)
    water_mat = rig.material("Pale blue water", (.24, .67, .86))
    shader = water_mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .16
    shader.inputs["Emission Color"].default_value = (.12, .51, .65, 1)
    shader.inputs["Emission Strength"].default_value = .18
    stream = cylinder(review, "Water from spout", .005, water_mat)
    level = cylinder(review, "Water inside cup", .023, water_mat)
    level.parent = cup
    review.anchor("Spout outlet", mouth)
    review.anchor("Cold water paddle", paddle_face)

    fill = V((mouth.x, mouth.y, .704))
    cup_wait = V((.047, -.310, .766))
    standby = V((.066, -.321, .782))
    cup_contact = V((-.027, -.020, .032))
    cup_rim = V((0, -.032, .067))
    sip_tilt = Matrix.Rotation(math.radians(19), 3, "X")
    head = actor.rig.pose.bones["BoneRigHead"]
    lip = head.bone.matrix_local.inverted() @ V((0, -.067, 1.196))
    for frame in range(1, review.end + 1):
        pressing = actors.scalar([(1, 0), (38, 0), (41, 1), (74, 1), (78, 0), (151, 0)], frame)
        sip = actors.scalar([(1, 0), (87, 0), (108, 1), (120, 1), (140, 0), (151, 0)], frame)
        nod = actors.scalar([(1, 2), (32, 18), (77, 15), (106, -8), (120, -8), (141, 4)], frame)
        tap_point = paddle_face + V((0, .007 * pressing, 0))
        right = actors.hands([(1, actor.idle("R")), (22, actor.idle("R")),
                              (38, actors.hand(tap_point, (-.15, 1, -.16), "tap")),
                              (78, actors.hand(tap_point, (-.15, 1, -.16), "tap")),
                              (93, actor.idle("R")), (151, actor.idle("R"))], frame)
        base = actors.vector([(1, cup_wait), (11, cup_wait), (29, fill), (82, fill),
                              (90, standby), (151, standby)], frame)
        tilt = Matrix.Identity(3).to_quaternion().slerp(sip_tilt.to_quaternion(), sip).to_matrix()
        shift = (0, .031 * pressing, 0)
        lean = 7 * pressing
        left = actors.hand(base + tilt @ cup_contact, (.38, .87, .06 + sip * .35), roll=-30 - 10 * sip)
        actor.pose(frame, right, left, shift=shift, lean=lean, nod=nod, look=3)
        if sip:
            lip_world = actor.rig.matrix_world @ head.matrix @ lip
            drink = lip_world + V((0, .002, -.007)) - tilt @ cup_rim
            base = base.lerp(drink, sip)
            left = actors.hand(base + tilt @ cup_contact, (.38, .87, .06 + sip * .35), roll=-30 - 10 * sip)
            actor.pose(frame, right, left, shift=shift, lean=lean, nod=nod, look=3)
        key_matrix(cup, frame, base, tilt)
        set_location(paddle, frame, paddle_home + V((0, .007 * pressing, 0)))
        flow = actors.scalar([(1, 0), (40, 0), (43, 1), (74, 1), (77, 0), (151, 0)], frame)
        surface = actors.scalar([(1, .010), (42, .010), (74, .050), (109, .050), (120, .030), (151, .030)], frame)
        stream_bottom = actors.scalar([(1, mouth.z), (41, mouth.z), (44, fill.z + .012),
                                      (74, fill.z + .051), (77, fill.z + .051), (151, fill.z + .051)], frame)
        thickness = max(.0001, flow * (mouth.z - stream_bottom))
        set_location(stream, frame, (mouth.x, mouth.y, mouth.z - thickness * .5))
        key_scale_z(stream, frame, thickness)
        stream.hide_render = flow == 0
        stream.keyframe_insert("hide_render", frame=frame)
        set_location(level, frame, (0, 0, surface))
        key_scale_z(level, frame, .001)
        level.hide_render = frame < 43
        level.keyframe_insert("hide_render", frame=frame)
        if frame in (41, 59, 74):
            review.check(frame, actor, "R", tap_point, actors.INDEX, "Paddle press")
        if frame in (29, 59, 114, 140):
            review.check(frame, actor, "L", left.point, actors.GRIP, "Held cup")
    review.save((-2.62, -1.74, 1.27), (.06, -.24, .74), 1.99, 58)


def projection(template):
    title = "Pull-Down Projection Screen"
    review = Interaction(3, title, template, 151, [
        (1, "Screen rolled up"), (32, "Grip pull ring"), (66, "Unroll screen"),
        (91, "Latch and release"), (124, "Step clear"), (151, "End"),
    ], title)
    mount = 1.035
    objects = actors.objects_at(PROJECTION, "Pull_Down_Projection_Screen", review.fixed, shift=(0, 0, mount))
    drawbar = [objects[name] for name in ("Weighted drawbar", "Pull cord", "Pull ring")]
    fabric = [objects[name] for name in ("Black-bordered fabric", "Matte projection surface")]
    review.animate(*drawbar, *fabric)
    motion.box(review.fixed, "Preview wall", (0, .007, .812), (1.86, .175, 1.68),
               rig.material("Warm neutral meeting room wall", (.53, .52, .48)))
    actor = review.actor("Unroll and latch screen", (-.186, -.431, 0), 180)
    originals = {obj: obj.location.copy() for obj in drawbar + fabric}
    bottom, top = bounds(drawbar[-1])
    loop = V((.012, bottom.y - .002, (bottom.z + top.z) * .5))
    fabric_exit = mount + .3795
    stowed = 1.010
    review.anchor("Pull ring at rest", loop + Z * stowed)
    review.anchor("Pull ring deployed", loop)
    travel = [(1, stowed), (32, stowed), (48, .833), (69, .357), (88, -.016),
              (94, .007), (100, 0), (151, 0)]
    squat = [(1, 0), (40, 0), (62, .15), (88, 1), (101, .81), (125, 0), (151, 0)]
    for frame in range(1, review.end + 1):
        rise = actors.scalar(travel, frame)
        dip = actors.scalar(squat, frame)
        scale = max(.008, 1 - rise / 1.019)
        for obj in drawbar:
            set_location(obj, frame, originals[obj] + Z * rise)
        for obj in fabric:
            rest = originals[obj]
            set_location(obj, frame, (rest.x, rest.y, fabric_exit + (rest.z - fabric_exit) * scale))
            key_scale_z(obj, frame, scale)
        reach = actors.hand(loop + Z * rise, (.08, 1, -.04), "pinch", roll=10)
        released = actors.hand(loop + V((-.036, -.137, .037)), (0, 1, -.46))
        clear = actors.scalar([(1, 0), (105, 0), (125, 1), (151, 1)], frame)
        weight = (-.122 * clear, .010 * dip - .062 * clear, -.352 * dip)
        right = actors.hands([(1, actor.idle("R")), (13, actor.idle("R")), (32, reach),
                             (94, reach), (102, released), (125, actor.idle("R", weight)),
                             (151, actor.idle("R", weight))], frame)
        step_l = actors.scalar([(1, 0), (105, 0), (119, 1), (151, 1)], frame)
        step_r = actors.scalar([(1, 0), (116, 0), (129, 1), (151, 1)], frame)
        feet = {side: (-.125 * step, -.065 * step, .028 * math.sin(math.pi * step))
                for side, step in (("L", step_l), ("R", step_r))}
        nod = actors.scalar([(1, -8), (32, -26), (53, -5), (87, 27), (101, 18), (125, 0)], frame)
        actor.pose(frame, right, actor.idle("L", weight), shift=weight, lean=dip * 14, nod=nod,
                   look=-7 * clear, foot_moves=feet)
        if frame in (32, 48, 65, 80, 89, 94):
            review.check(frame, actor, "R", loop + Z * rise, actors.PINCH, "Pull ring")
    review.save((2.20, -3.47, 1.56), (0, -.18, .80), 2.61, 69)


if __name__ == "__main__":
    actors.OUTPUT = OUTPUT
    selected = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ()
    for index, build in enumerate((vending, cooler, projection), 1):
        if selected and str(index) not in selected:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(rig.RIG_FILE))
        character = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
        build(character)
