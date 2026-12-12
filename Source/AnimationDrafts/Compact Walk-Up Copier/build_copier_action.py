"""Build the original actor action and a local Blender review scene."""

import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
WORKSPACE = REPO.parent
RESEARCH = WORKSPACE / "Resources" / "Research"
RIG_FILE = RESEARCH / "Software Inc Character Armature.blend"
COPIER_FILE = REPO / "Source/OfficeModelDrafts/Office Printing Drafts.blend"
DEFINITION = REPO / "Source/Furniture/Enterprise Edition Office Equipment/Compact Walk-Up Copier.tyd"
OUTPUT = RESEARCH / "copier-animation-preview"
ACTION_NAME = "Compact Walk-Up Copier - Press Wait Collect"
END = 98
PRESS = 22
GRASP = 66
UP = Vector((0, 0, 1))
FORWARD = Vector((0, 1, 0))

# Hand landmarks on the preview mesh in palm-bone space.
INDEX = Vector((-.014, .108, -.004))
PINCH = Vector((-.015, .102, -.006))


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = .64
    return mat


def mesh_object(collection, name, coordinates, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(coordinates, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def tube(vertices, faces, rows, x_axis, y_axis, sides=10):
    start = len(vertices)
    for center, width, depth in rows:
        for i in range(sides):
            theta = 2 * math.pi * i / sides
            vertices.append(Vector(center) + x_axis * (width * math.cos(theta)) + y_axis * (depth * math.sin(theta)))
    faces.append(tuple(start + i for i in reversed(range(sides))))
    for row in range(len(rows) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            base = start + row * sides
            faces.append((base + i, base + j, base + j + sides, base + i + sides))
    end = start + (len(rows) - 1) * sides
    faces.append(tuple(end + i for i in range(sides)))


def local_directions(direction, dorsal=UP):
    y = Vector(direction).normalized()
    x = y.cross(dorsal).normalized()
    if x.length_squared < .001:
        x = y.cross(FORWARD).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


def bind(obj, rig, weights):
    for name, entries in weights.items():
        group = obj.vertex_groups.new(name=name)
        for vertex, weight in entries:
            if weight:
                group.add([vertex], weight, "REPLACE")
    modifier = obj.modifiers.new("Game deform rig", "ARMATURE")
    modifier.object = rig
    obj.parent = rig
    # The armature object placement is set after creating meshes in its rest space.


def body_mesh(collection, rig, name, rows, axes, mat, sides=12):
    vertices, faces = [], []
    tube(vertices, faces, [row[:3] for row in rows], *axes, sides)
    weights = {}
    for i, (_, _, _, groups) in enumerate(rows):
        for bone, amount in groups.items():
            weights.setdefault(bone, []).extend((i * sides + j, amount) for j in range(sides))
    obj = mesh_object(collection, name, vertices, faces, mat)
    bind(obj, rig, weights)
    return obj


def draw_employee(collection, rig):
    bones = rig.data.bones
    x, y = Vector((1, 0, 0)), FORWARD
    jacket = material("Employee • slate work jacket", (.105, .215, .275))
    cuff = material("Employee • ribbed cuffs", (.057, .125, .158))
    pants = material("Employee • charcoal trousers", (.064, .083, .105))
    shoes = material("Employee • leather shoes", (.031, .027, .027))
    skin = material("Employee • copper complexion", (.48, .235, .142))
    hair = material("Employee • dark brown hair", (.068, .037, .026))
    eye = material("Employee • eyes", (.035, .024, .021))

    body_mesh(collection, rig, "Jacket", [
        ((0, .015, .685), .134, .075, {"BoneRigPelvis": 1}),
        ((0, .016, .745), .136, .078, {"BoneRigPelvis": .6, "BoneRigSpine1": .4}),
        ((0, .013, .853), .119, .069, {"BoneRigSpine2": 1}),
        ((0, .012, .952), .140, .083, {"BoneRigSpine3": 1}),
        ((0, .010, 1.034), .150, .066, {"BoneRigSpine4": .4, "BoneRigRibcage": .6}),
        ((0, .019, 1.083), .060, .045, {"BoneRigRibcage": 1}),
    ], (x, y), jacket)
    body_mesh(collection, rig, "Trouser waist", [
        ((0, .009, .625), .130, .068, {"BoneRigPelvis": 1}),
        ((0, .008, .715), .136, .074, {"BoneRigPelvis": 1}),
    ], (x, y), pants)
    body_mesh(collection, rig, "Neck", [
        ((0, .021, 1.049), .047, .042, {"BoneRigNeck1": 1}),
        ((0, .019, 1.157), .044, .041, {"BoneRigNeck2": 1}),
    ], (x, y), skin)
    body_mesh(collection, rig, "Head", [
        ((0, -.005, 1.134), .040, .043, {"BoneRigHead": 1}),
        ((0, .000, 1.170), .065, .068, {"BoneRigHead": 1}),
        ((0, .004, 1.228), .083, .079, {"BoneRigHead": 1}),
        ((0, .012, 1.289), .083, .077, {"BoneRigHead": 1}),
        ((0, .017, 1.319), .057, .058, {"BoneRigHead": 1}),
        ((0, .020, 1.334), .021, .033, {"BoneRigHead": 1}),
    ], (x, y), skin, 14)
    body_mesh(collection, rig, "Hair", [
        ((0, .033, 1.222), .082, .061, {"BoneRigHead": 1}),
        ((0, .014, 1.286), .087, .081, {"BoneRigHead": 1}),
        ((0, .014, 1.320), .077, .072, {"BoneRigHead": 1}),
        ((0, .015, 1.349), .055, .052, {"BoneRigHead": 1}),
        ((0, .019, 1.355), .025, .025, {"BoneRigHead": 1}),
    ], (x, y), hair, 14)
    body_mesh(collection, rig, "Nose", [
        ((0, -.063, 1.196), .012, .012, {"BoneRigHead": 1}),
        ((0, -.075, 1.212), .016, .018, {"BoneRigHead": 1}),
        ((0, -.064, 1.248), .010, .014, {"BoneRigHead": 1}),
    ], (x, y), skin, 8)
    for sign in (-1, 1):
        body_mesh(collection, rig, "Eye", [
            ((sign * .031, -.065, 1.239), .009, .006, {"BoneRigHead": 1}),
            ((sign * .031, -.066, 1.247), .010, .006, {"BoneRigHead": 1}),
        ], (x, y), eye, 8)
    for side, prefix, leg in (("Right", "BoneRigR", "BoneRigR"), ("Left", "BoneRigLArm", "BoneRigLLeg")):
        upper, lower, palm = (prefix + suffix for suffix in ("Upperarm", "Forearm", "Palm"))
        shoulder, elbow, wrist = (bones[name].head_local for name in (upper, lower, palm))
        arm_axis = (wrist - shoulder).normalized().cross(y).normalized()
        direction = (wrist - elbow).normalized()
        body_mesh(collection, rig, side + " sleeve", [
            (wrist - direction * .010, .028, .029, {lower: 1}),
            (elbow.lerp(wrist, .78), .033, .035, {lower: 1}),
            (elbow.lerp(wrist, .20), .036, .034, {upper: .13, lower: .87}),
            (elbow, .040, .037, {upper: .45, lower: .55}),
            (shoulder.lerp(elbow, .65), .047, .041, {upper: 1}),
            (shoulder.lerp(elbow, .12), .054, .048, {upper: 1}),
            (shoulder.lerp(elbow, -.12), .038, .035, {upper: 1}),
        ], (arm_axis, y), jacket)
        body_mesh(collection, rig, side + " cuff", [
            (wrist - direction * .007, .028, .029, {lower: 1}),
            (wrist - direction * .036, .030, .031, {lower: 1}),
        ], (arm_axis, y), cuff)
        thigh, calf, foot = (leg + suffix for suffix in ("Thigh", "Calf", "Foot"))
        hip, knee, ankle = (bones[name].head_local for name in (thigh, calf, foot))
        body_mesh(collection, rig, side + " trouser leg", [
            (ankle + UP * .028, .042, .047, {calf: 1}),
            (knee.lerp(ankle, .53), .049, .045, {calf: 1}),
            (knee, .055, .050, {thigh: .45, calf: .55}),
            (hip.lerp(knee, .45), .067, .063, {thigh: 1}),
            (hip, .069, .068, {thigh: 1}),
        ], (x, y), pants)
        ax, ay, _ = ankle
        body_mesh(collection, rig, side + " shoe", [
            ((ax, ay - .031, .002), .050, .089, {foot: 1}),
            ((ax, ay - .033, .025), .051, .092, {foot: 1}),
            ((ax, ay - .018, .052), .043, .069, {foot: 1}),
            ((ax, ay + .002, .068), .038, .042, {foot: 1}),
        ], (x, y), shoes)
    return skin


def hand_shape(side, mode):
    def finger_rows(x, length, end_z):
        return [
            ((x, .044, 0), .008, .007),
            ((x, .061, end_z * .18), .008, .007),
            ((x, length - .009, end_z), .007, .006),
            ((x, length, end_z), .004, .004),
        ]

    vertices, faces = [], []
    axes = (Vector((1, 0, 0)), -UP)
    tube(vertices, faces, [
        ((0, -.005, 0), .021, .015),
        ((0, .022, 0), .030, .016),
        ((0, .052, 0), .027, .013),
    ], *axes, sides=8)
    for i, x in enumerate((-.014, -.001, .012, .024)):
        length, depth = (.091 - i * .004, -.020 - i * .001)
        if i == 0 and mode == "press":
            length, depth = INDEX.y, INDEX.z + .004
        if i == 0 and mode == "pinch":
            length, depth = PINCH.y, PINCH.z + .004
        if i > 0 and mode in ("press", "pinch"):
            length, depth = .069 - i * .003, .014 if mode == "press" else .008
        tube(vertices, faces, finger_rows(x, length, depth), *axes, sides=8)
    end = (-.023, .092, -.007) if mode == "pinch" else (-.032, .057, -.013)
    tube(vertices, faces, [
        ((-.020, .017, -.003), .010, .009),
        ((-.034, .040, -.009), .009, .008),
        (end, .006, .005),
    ], *axes, sides=8)
    if side == "Left":
        vertices = [Vector((-v.x, v.y, v.z)) for v in vertices]
        faces = [tuple(reversed(face)) for face in faces]
    return vertices, faces


def make_hand(collection, rig, side, bone, skin):
    vertices, faces = hand_shape(side, "relaxed")
    hand = mesh_object(collection, side + " hand • preview fingers", vertices, faces, skin)
    follow = hand.constraints.new("COPY_TRANSFORMS")
    follow.target, follow.subtarget = rig, bone
    hand.shape_key_add(name="Relaxed")
    for mode in ("press", "pinch"):
        key = hand.shape_key_add(name=mode)
        for point, target in zip(key.data, hand_shape(side, mode)[0]):
            point.co = target
    return hand


def anchor(collection, name, location):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.empty_display_type = "SPHERE"
    obj.empty_display_size = .012
    obj.location = location
    return obj


def load_copier(scene):
    with bpy.data.libraries.load(str(COPIER_FILE), link=False) as (_, assets):
        assets.collections = ["Compact_Walk_Up_Copier"]
    copier, = assets.collections
    copier.name = "Compact Walk-Up Copier • fixed"
    scene.collection.children.link(copier)
    # Use the right-hand on-screen control. Work from the top face of its actual key mesh.
    button = copier.objects["On-screen control.001"]
    normal = button.rotation_euler.to_matrix() @ UP
    touch = button.location + max(v.co.z for v in button.data.vertices) * normal
    sheet = copier.objects["Sheet in tray"]
    sheet_matrix = sheet.matrix_basis.copy()
    paper_edge = Vector((max(v.co.x for v in sheet.data.vertices) - .016,
                         min(v.co.y for v in sheet.data.vertices), max(v.co.z for v in sheet.data.vertices)))
    # The draft sheet is a pre-existing fixture. Use a separate, removable copy of that sheet.
    paper = sheet.copy()
    paper.name = "Paper • removable preview prop"
    scene.collection.objects.link(paper)
    bpy.data.objects.remove(sheet, do_unlink=True)
    return copier, touch, paper, sheet_matrix, paper_edge


def game_stance():
    definition = DEFINITION.read_text(encoding="utf-8")
    pattern = r"ComponentName\s+CopierStandingPoint\s+Name\s+Use\s+Animation\s+Idle\s+Position\s+\[([^\]]+)\]\s+Rotation\s+\[([^\]]+)\]"
    point = re.search(pattern, definition)
    if point is None:
        raise ValueError("Could not find the actual copier standing point.")
    x, y, z = (float(v) for v in point[1].split(";"))
    rx, yaw, rz = (float(v) for v in point[2].split(";"))
    if rx or rz:
        raise ValueError("The copier standing point must remain level.")
    return Vector((-x, -z, y)), math.radians(yaw)


def sample(keys, frame):
    if frame <= keys[0][0]:
        return keys[0][1]
    for (f0, a), (f1, b) in zip(keys, keys[1:]):
        if frame <= f1:
            u = (frame - f0) / (f1 - f0)
            ease = u * u * (3 - 2 * u)
            return a + ease * (b - a)
    return keys[-1][1]


def motion(points, frame):
    return sample([(t, Vector(v)) for t, v in points], frame)


def aim(rig, name, rotation):
    bone = rig.pose.bones[name]
    parent = bone.parent
    inherited = rig.matrix_world @ parent.matrix @ parent.bone.matrix_local.inverted() @ bone.bone.matrix_local
    bone.rotation_quaternion = inherited.to_quaternion().inverted() @ rotation
    bpy.context.view_layer.update()


def joint(rig, name):
    return rig.matrix_world @ rig.pose.bones[name].head


def limb_joints(rig, top, mid, end, target, pole):
    origin = joint(rig, top)
    first = (rig.data.bones[mid].head_local - rig.data.bones[top].head_local).length
    second = (rig.data.bones[end].head_local - rig.data.bones[mid].head_local).length
    span = target - origin
    distance = min(first + second - .00001, max(abs(first - second) + .00001, span.length))
    direction = span.normalized()
    across = (pole - origin) - direction * (pole - origin).dot(direction)
    along = (first * first - second * second + distance * distance) / (2 * distance)
    middle = origin + direction * along + across.normalized() * math.sqrt(max(0, first * first - along * along))
    return origin, middle, origin + direction * distance


def reach(rig, prefix, wrist, grip, pole):
    upper, lower, palm = (prefix + suffix for suffix in ("Upperarm", "Forearm", "Palm"))
    shoulder, elbow, hand = limb_joints(rig, upper, lower, palm, wrist, pole)
    aim(rig, upper, local_directions(elbow - shoulder, FORWARD).to_quaternion())
    aim(rig, lower, local_directions(hand - elbow, FORWARD).to_quaternion())
    aim(rig, palm, grip.to_quaternion())


def step(rig, prefix, target, pitch, root):
    thigh, calf, foot = (prefix + suffix for suffix in ("Thigh", "Calf", "Foot"))
    hip, knee, ankle = limb_joints(rig, thigh, calf, foot, target, root + Vector((0, .6, .375)))
    for bone, direction in ((thigh, knee - hip), (calf, ankle - knee)):
        rest = (rig.matrix_world @ rig.data.bones[bone].matrix_local).to_quaternion()
        aim(rig, bone, (rest @ FORWARD).rotation_difference(direction) @ rest)
    rest = (rig.matrix_world @ rig.data.bones[foot].matrix_local).to_quaternion()
    aim(rig, foot, Matrix.Rotation(math.radians(pitch), 3, "X").to_quaternion() @ rest)


def turn_from_rest(rig, name, angles):
    bone = rig.pose.bones[name]
    bone.rotation_quaternion.identity()
    bpy.context.view_layer.update()
    inherited = (rig.matrix_world @ bone.matrix).to_quaternion()
    rotation = inherited
    for angle, axis in angles:
        rotation = Matrix.Rotation(math.radians(angle), 3, axis).to_quaternion() @ rotation
    aim(rig, name, rotation)


def compose(scene, review, root):
    def area(name, location, power, size, aim_point, color):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.shape, data.size, data.color = power, "DISK", size, color
        obj = bpy.data.objects.new(name, data)
        review.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector(aim_point) - obj.location).to_track_quat("-Z", "Y").to_euler()

    ground = material("Stage • warm grey", (.37, .34, .30))
    mesh_object(review, "Ground", [(-200,-200,-.004), (200,-200,-.004), (200,200,-.004), (-200,200,-.004)], [(0,1,2,3)], ground)
    data = bpy.data.cameras.new("Copier and reaching hand")
    camera = bpy.data.objects.new(data.name, data)
    review.objects.link(camera)
    camera.location = (2.25, -3.40, 1.76)
    camera.rotation_euler = (Vector((.14, -.34, .71)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    data.type, data.ortho_scale = "ORTHO", 2.14
    scene.camera = camera
    area("Key", (0, -3.4, 4.5), 375, 4.5, root + UP, (1, .87, .73))
    area("Fill", (3.1, -.8, 2.5), 180, 3.0, (0, -.3, .8), (.76, .88, 1))
    area("Rim", (-1.6, 1.0, 3.3), 300, 2.0, (0, -.3, .8), (1, .91, .78))
    scene.world = bpy.data.worlds.new("Preview ambience")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value = (.20, .22, .25, 1)
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x, scene.render.resolution_y = 720, 600
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"


def build():
    bpy.ops.wm.open_mainfile(filepath=str(RIG_FILE))
    scene = bpy.context.scene
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    rig.animation_data_clear()
    rig.show_in_front = False
    copier, start, paper, initial_paper, paper_edge = load_copier(scene)
    scene.frame_start, scene.frame_end = 1, END
    for mark in list(scene.timeline_markers):
        scene.timeline_markers.remove(mark)
    for frame, name in ((1, "Ready"), (PRESS, "Press Start"), (36, "Wait"),
                        (52, "Reach to tray"), (GRASP, "Grip paper"), (80, "Sheet clear"), (92, "Hold copy")):
        scene.timeline_markers.new(name, frame=frame)

    def collection(name):
        data = bpy.data.collections.new(name)
        scene.collection.children.link(data)
        return data

    model = collection("Employee • original preview mesh")
    contacts = collection("Contact reference points")
    review = collection("Preview camera and lighting")
    skin = draw_employee(model, rig)
    right = make_hand(model, rig, "Right", "BoneRigRPalm", skin)
    left = make_hand(model, rig, "Left", "BoneRigLArmPalm", skin)
    root, yaw = game_stance()
    rig.location = root
    rig.rotation_mode = "XYZ"
    rig.rotation_euler = (0, 0, yaw)
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.matrix_basis = Matrix.Identity(4)
    pose_bones = rig.pose.bones
    bpy.context.view_layer.update()
    pelvis = pose_bones["BoneRigPelvis"]
    root_inverse = (rig.matrix_world @ pelvis.bone.matrix_local).to_3x3().inverted()
    planted = {prefix: joint(rig, prefix + "Foot") for prefix in ("BoneRigR", "BoneRigLLeg")}
    press_marker = anchor(contacts, "Start • index pad", start)
    grasp = initial_paper @ paper_edge + UP * .004
    grasp_marker = anchor(contacts, "Paper • right front edge", grasp)
    anchor(contacts, "CopierStandingPoint • game stance", root)
    compose(scene, review, root)
    paper.rotation_mode = "QUATERNION"
    action = bpy.data.actions.new(ACTION_NAME)
    action.use_fake_user = True
    rig.animation_data_create().action = action
    right_idle = root + Vector((.185, .045, .715))
    left_idle = root + Vector((-.174, .040, .713))
    pressed_pose = local_directions((-.02, 1, -.34))
    pinch_pose = local_directions((-.11, 1, -.23))
    press_wrist = start - pressed_pose @ INDEX
    grasp_wrist = grasp - pinch_pose @ PINCH
    # Local paper transform recorded from the contact pose. Only the loose page moves.
    paper_in_hand = (Matrix.Translation(grasp_wrist) @ pinch_pose.to_4x4()).inverted() @ initial_paper
    frames = []
    previous_quaternions = {}
    for f in range(1, END + 1):
        tilt = sample([(1, 0), (16, -4), (23, -5), (36, 0), (50, -1),
                       (63, -16), (68, -16), (79, -8), (91, -2), (98, -2)], f)
        glance = sample([(1, -8), (19, -14), (26, -12), (43, -8), (54, -18),
                         (66, -7), (77, -12), (91, -24), (98, -24)], f)
        twist = sample([(1, 0), (22, 5), (35, 0), (53, 0), (66, 13), (79, 9), (94, 3)], f)
        shift = motion([(1, (0, 0, 0)), (48, (0, 0, 0)), (53, (-.045, .024, -.019)),
                        (57, (-.081, .082, -.029)), (62, (-.180, .164, -.060)),
                        (67, (-.213, .202, -.056)), (80, (-.207, .202, -.031)),
                        (94, (-.200, .202, -.015))], f)
        pelvis.location = root_inverse @ shift
        bpy.context.view_layer.update()
        turn_from_rest(rig, "BoneRigSpine1", [(tilt * .68, "X")])
        turn_from_rest(rig, "BoneRigSpine3", [(tilt * .32, "X")])
        turn_from_rest(rig, "BoneRigSpine4", [(twist, "Z")])
        look_at_copy = sample([(1, 0), (79, 0), (92, -29)], f)
        turn_from_rest(rig, "BoneRigHead", [(glance, "X"), (look_at_copy, "Z")])

        foot_targets = []
        for prefix, lift, plant, stride in (("BoneRigR", 49, 58, (-.168, .218, 0)),
                                             ("BoneRigLLeg", 57, 65, (-.225, .173, 0))):
            phase = max(0, min(1, (f - lift) / (plant - lift)))
            arc = math.sin(math.pi * phase)
            target = planted[prefix] + Vector(stride) * (phase * phase * (3 - 2 * phase)) + UP * (.045 * arc)
            step(rig, prefix, target, -9 * arc * (1 - 2 * phase), root)
            foot_targets.append(target)

        right_wrist = motion([
            (1, right_idle), (7, right_idle), (14, (.379, -.615, .940)),
            (19, press_wrist + Vector((0, -.035, .040))), (PRESS, press_wrist), (24, press_wrist),
            (27, press_wrist + Vector((.010, -.057, .036))), (37, right_idle + Vector((-.028, .020, .018))),
            (49, right_idle + Vector((-.040, .016, .014))), (55, (.286, -.523, .755)),
            (62, (.129, -.308, .731)), (GRASP, grasp_wrist), (68, grasp_wrist),
            (80, grasp_wrist + Vector((0, -.365, .033))),
            (86, (.245, -.652, .751)), (93, (.325, -.675, .773)), (98, (.323, -.673, .772)),
        ], f)
        grip_direction = motion([
            (1, (.03, .20, -1)), (8, (.03, .35, -1)), (17, (-.03, 1, -.40)),
            (PRESS, (-.02, 1, -.34)), (24, (-.02, 1, -.34)), (32, (.05, .60, -.82)),
            (39, (.02, .27, -1)), (50, (.03, .26, -1)), (58, (-.27, 1, -.38)),
            (GRASP, (-.11, 1, -.23)), (80, (-.11, 1, -.23)), (86, (.12, .72, .18)),
            (93, (.37, .36, .86)), (98, (.37, .35, .86)),
        ], f)
        grip = local_directions(grip_direction)
        reach(rig, "BoneRigR", right_wrist, grip, root + Vector((.23, -.06, .65)))
        left_wrist = left_idle + shift + Vector((.018, .027, -.012)) * min(1, abs(tilt) / 18)
        reach(rig, "BoneRigLArm", left_wrist, local_directions((-.02, .30, -1)), root + Vector((-.14, -.17, .64)))
        palm = rig.matrix_world @ pose_bones["BoneRigRPalm"].matrix
        frames.append((f, palm @ INDEX, palm @ PINCH, palm.translation.copy(), foot_targets))
        pelvis.keyframe_insert("location", frame=f, group=pelvis.name)
        for name in ("Spine1", "Spine3", "Spine4", "Head", "RUpperarm", "RForearm", "RPalm",
                     "LArmUpperarm", "LArmForearm", "LArmPalm", "RThigh", "RCalf", "RFoot",
                     "LLegThigh", "LLegCalf", "LLegFoot"):
            bone = pose_bones["BoneRig" + name]
            current = bone.rotation_quaternion.copy()
            if name in previous_quaternions and current.dot(previous_quaternions[name]) < 0:
                current.negate()
                bone.rotation_quaternion = current
            previous_quaternions[name] = current
            bone.keyframe_insert("rotation_quaternion", frame=f, group=bone.name)

        key = right.data.shape_keys.key_blocks["press"]
        key.value = sample([(1, 0), (12, 0), (20, 1), (25, 1), (33, 0)], f)
        key.keyframe_insert("value", frame=f)
        key = right.data.shape_keys.key_blocks["pinch"]
        key.value = sample([(1, 0), (56, 0), (GRASP, 1), (98, 1)], f)
        key.keyframe_insert("value", frame=f)
        paper.matrix_world = initial_paper if f <= GRASP else palm @ paper_in_hand
        paper.keyframe_insert("location", frame=f)
        paper.keyframe_insert("rotation_quaternion", frame=f)

    for datablock in (action, paper.animation_data.action, right.data.shape_keys.animation_data.action):
        for curve in datablock.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"
    check_contacts(scene, frames, press_marker, grasp_marker, rig, copier, paper, paper_edge, model)
    for obj in scene.objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = rig
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.shading.color_type = "MATERIAL"
    scene.frame_set(PRESS)
    bpy.context.preferences.filepaths.save_version = 0
    OUTPUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "Compact Walk-Up Copier Preview.blend"), compress=True)
    bpy.data.libraries.write(str(HERE / "Compact Walk-Up Copier Action.blend"), {action}, fake_user=True, compress=True)


def world_surface(obj):
    vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return BVHTree.FromPolygons(vertices, [p.vertices[:] for p in obj.data.polygons])


def check_contacts(scene, frames, press, grasp, rig, copier, paper, paper_edge, model):
    fixed = {obj.name: obj.matrix_world.copy() for obj in copier.objects}
    toes = ["BoneRigRFoot", "BoneRigLLegFoot"]
    distances = []
    scene.frame_set(1)
    geometry = [obj for obj in copier.objects if obj.type == "MESH"]
    surfaces = [(obj.name, world_surface(obj)) for obj in geometry]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for f, index, pinch, wrist, feet in frames:
        scene.frame_set(f)
        if any(obj.matrix_world != fixed[obj.name] for obj in copier.objects):
            raise ValueError(f"Copier moved at frame {f}.")
        if any((joint(rig, name) - pos).length > .002 for name, pos in zip(toes, feet)):
            raise ValueError(f"Feet slide at frame {f}.")
        palm = rig.matrix_world @ rig.pose.bones["BoneRigRPalm"].matrix
        if (palm.translation - wrist).length > .0001:
            raise ValueError(f"Baked wrist differs from the authored pose at frame {f}.")
        if f == PRESS:
            distances.append(("Start", (index - press.location).length))
        if f == GRASP:
            distances.append(("Paper", (pinch - grasp.location).length))
        if f > GRASP and abs(((paper.matrix_world @ paper_edge) - (palm @ PINCH)).length - .004) > .003:
            raise ValueError(f"Paper slipped at frame {f}.")
        for obj in model.objects:
            if obj.name == "Right hand • preview fingers":
                continue
            actor_surface = world_surface(obj.evaluated_get(depsgraph))
            overlap = [name for name, surface in surfaces if surface.overlap(actor_surface)]
            if overlap:
                raise ValueError(f"{obj.name} clips through {', '.join(overlap)} at frame {f}.")
        if f >= 80:
            vertices = [paper.matrix_world @ v.co for v in paper.data.vertices]
            if max(v.y for v in vertices) > -.245:
                raise ValueError(f"Paper returns into the tray opening at frame {f}.")
            sheet = world_surface(paper)
            overlap = [name for name, surface in surfaces if surface.overlap(sheet)]
            if overlap:
                raise ValueError(f"Collected paper clips through {', '.join(overlap)} at frame {f}.")
        for name, surface in surfaces:
            closest, normal, _, distance = surface.find_nearest(wrist, .019)
            if distance is not None and (wrist - closest).dot(normal) < -.008:
                raise ValueError(f"Wrist enters {name} at frame {f}.")
    for name, gap in distances:
        print(f"{name} contact gap: {gap * 1000:.2f} mm")
        if gap > .003:
            raise ValueError(f"{name} contact missed by {gap * 1000:.2f} mm.")


if __name__ == "__main__":
    build()
