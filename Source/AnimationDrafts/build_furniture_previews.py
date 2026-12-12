"""Bake original actor actions and local previews for the six review scenes."""

import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE / "Compact Walk-Up Copier"))
import build_copier_action as rig_tools


REPO = HERE.parents[1]
OUTPUT = REPO.parent / "Resources/Research/furniture-animation-review"
LOUNGE_SCENES = REPO / "Source/LoungeModelDrafts/Lounge Game Drafts.blend"
LOUNGE_FURNITURE = REPO / "Source/Furniture/Enterprise Edition Lounges"
ART_SCENES = REPO / "Source/OfficeModelDrafts/Artist Workstation Drafts.blend"
CHAIR_SCENES = REPO / "Source/OfficeModelDrafts/Workstation Furniture.blend"
UP = rig_tools.UP
FWD = rig_tools.FORWARD
RGT = Vector((1, 0, 0))
INDEX = rig_tools.INDEX
PINCH = rig_tools.PINCH
GRIP = Vector((0, .062, -.017))
BRACE = Vector((0, .056, -.013))
TOOL = Vector((-.014, .071, -.011))
HAND_PREFIXES = {"R": "BoneRigR", "L": "BoneRigLArm"}
LEG_PREFIXES = {"R": "BoneRigR", "L": "BoneRigLLeg"}


def collection(name):
    result = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(result)
    return result


def objects_at(source, key, destination, shift=(0, 0, 0), is_scene=False):
    with bpy.data.libraries.load(str(source), link=False) as (_, assets):
        if is_scene:
            assets.scenes = [key]
        else:
            assets.collections = [key]
    original, = assets.scenes if is_scene else assets.collections
    objects = {}
    for obj in original.objects:
        if obj.type not in ("MESH", "CURVE") or obj.name.startswith(("Icon floor", "Icon ground", "Studio ground")):
            continue
        destination.objects.link(obj)
        obj.location += Vector(shift)
        objects[obj.name] = obj
    if is_scene:
        bpy.data.scenes.remove(original)
    else:
        bpy.data.collections.remove(original)
    return objects


def part(objects, stem, *, sign=0, index=0, axis=1):
    matches = [obj for name, obj in objects.items()
               if (name == stem or re.fullmatch(re.escape(stem) + r"\.\d{3}", name))
               and (not sign or obj.location[axis] * sign > 0)]
    matches.sort(key=lambda obj: (obj.location.x, obj.name))
    if len(matches) <= index:
        raise ValueError(f"Missing {stem} in the authored furniture model")
    return matches[index]


def standing_point(item, key):
    text = (LOUNGE_FURNITURE / (item + ".tyd")).read_text(encoding="utf-8-sig")
    match = re.search(r"Name\s+" + key + r"\s+Position\s+\[([^\]]+)\]\s+Rotation\s+\[([^\]]+)\]", text)
    if not match:
        raise ValueError(f"Missing {key}")
    x, y, z = map(float, match[1].split(";"))
    yaw = float(match[2].split(";")[1])
    return (-x, -z, y), yaw


def top(obj):
    bpy.context.view_layer.update()
    vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return Vector((obj.location.x, obj.location.y, max(v.z for v in vertices)))


def scalar(keys, frame):
    return rig_tools.sample(keys, frame)


def vector(keys, frame):
    return rig_tools.motion(keys, frame)


def mix(a, b, factor):
    return Vector(a).lerp(Vector(b), factor)


@dataclass
class Hand:
    point: Vector
    direction: Vector
    landmark: Vector
    press: float = 0
    pinch: float = 0
    grip: float = 0
    roll: float = 0

    def blend(self, other, weight):
        return Hand(self.point.lerp(other.point, weight), self.direction.lerp(other.direction, weight),
                    self.landmark.lerp(other.landmark, weight),
                    self.press + (other.press - self.press) * weight,
                    self.pinch + (other.pinch - self.pinch) * weight,
                    self.grip + (other.grip - self.grip) * weight,
                    self.roll + (other.roll - self.roll) * weight)


def hand(point, direction, mode="grip", roll=0):
    landmark = {"grip": GRIP, "tap": INDEX, "pinch": PINCH, "brace": BRACE, "tool": TOOL}[mode]
    return Hand(Vector(point), Vector(direction), landmark,
                press=float(mode == "tap"), pinch=float(mode in ("pinch", "tool")),
                grip=float(mode == "grip"), roll=roll)


def hands(keys, frame):
    if frame <= keys[0][0]:
        return keys[0][1]
    for (a, start), (b, finish) in zip(keys, keys[1:]):
        if frame <= b:
            u = (frame - a) / (b - a)
            return start.blend(finish, u * u * (3 - 2 * u))
    return keys[-1][1]


def grip_shape(side):
    vertices, faces = [], []
    axes = (RGT, -UP)
    rig_tools.tube(vertices, faces, [
        ((0, -.005, 0), .021, .015), ((0, .022, 0), .030, .016), ((0, .052, 0), .027, .013),
    ], *axes, sides=8)
    for x in (-.014, -.001, .012, .024):
        rig_tools.tube(vertices, faces, [
            ((x, .044, 0), .008, .007), ((x, .067, -.005), .008, .007),
            ((x, .071, -.027), .007, .006), ((x, .059, -.037), .004, .004),
        ], *axes, sides=8)
    rig_tools.tube(vertices, faces, [
        ((-.020, .017, -.003), .010, .009), ((-.032, .043, -.011), .009, .008),
        ((-.025, .057, -.031), .006, .005),
    ], *axes, sides=8)
    return [Vector((-v.x, v.y, v.z)) for v in vertices] if side == "L" else vertices


class Employee:
    def __init__(self, template, name, stance, yaw, furniture, second=False, seated=False):
        self.model = collection(name + " • preview employee")
        self.rig = template.copy()
        self.rig.data = template.data.copy()
        self.rig.name = name + " • game rig"
        self.model.objects.link(self.rig)
        bpy.context.view_layer.update()
        self.rig.animation_data_clear()
        self.rig.show_in_front = False
        skin = rig_tools.draw_employee(self.model, self.rig)
        if seated:
            waist = next(o for o in self.model.objects if o.name.startswith("Trouser waist"))
            for point in waist.data.vertices:
                point.co.x *= .87
        if second:
            jacket = next(o for o in self.model.objects if o.name.startswith("Jacket")).data.materials[0]
            jacket.diffuse_color = (.36, .174, .094, 1)
            jacket.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = jacket.diffuse_color
        self.hands = {}
        for side, prefix in HAND_PREFIXES.items():
            proxy = rig_tools.make_hand(self.model, self.rig, "Right" if side == "R" else "Left", prefix + "Palm", skin)
            key = proxy.shape_key_add(name="grip")
            for vertex, pose in zip(key.data, grip_shape(side)):
                vertex.co = pose
            self.hands[side] = proxy
        self.root = Vector(stance)
        self.rig.location = self.root
        self.rig.rotation_mode = "XYZ"
        self.rig.rotation_euler = (0, 0, math.radians(yaw))
        self.facing = Matrix.Rotation(math.radians(yaw - 180), 3, "Z")
        for bone in self.rig.pose.bones:
            bone.rotation_mode = "QUATERNION"
            bone.matrix_basis = Matrix.Identity(4)
        self.pelvis = self.rig.pose.bones["BoneRigPelvis"]
        bpy.context.view_layer.update()
        self.pelvis_space = (self.rig.matrix_world @ self.pelvis.bone.matrix_local).to_3x3().inverted()
        self.feet = {key: rig_tools.joint(self.rig, prefix + "Foot") for key, prefix in LEG_PREFIXES.items()}
        self.seated = seated
        self.action = bpy.data.actions.new(name)
        self.action.use_fake_user = True
        self.rig.animation_data_create().action = self.action
        self.previous = {}
        self.elbow_directions = {}
        self.arm_rotations = {}
        self.furniture = furniture

    def reach(self, side, wrist, grip, pole):
        prefix = HAND_PREFIXES[side]
        upper, lower, palm = (prefix + suffix for suffix in ("Upperarm", "Forearm", "Palm"))
        shoulder, elbow, endpoint = rig_tools.limb_joints(self.rig, upper, lower, palm, wrist, pole)
        axis = (endpoint - shoulder).normalized()
        bend_center = shoulder + axis * (elbow - shoulder).dot(axis)
        bend_arm = elbow - bend_center
        nominal = bend_arm.normalized()
        previous = self.elbow_directions.get(side, nominal)
        in_plane = previous - axis * previous.dot(axis)
        base = in_plane.normalized() if in_plane.length > .05 else nominal
        best = float("inf")
        for angle in (0, -6, 6, -13, 13, -22, 22):
            radial = Matrix.Rotation(math.radians(angle), 3, axis) @ base
            candidate = bend_center + radial * bend_arm.length
            penalty = .00018 * (1 - radial.dot(nominal)) + .000028 * (angle / 22) ** 2
            for start, end, checks in ((shoulder, candidate, ((.25, .052), (.55, .048), (.85, .042))),
                                        (candidate, endpoint, ((.12, .041), (.38, .038), (.66, .035),
                                                               (.86, .030), (.97, .026)))):
                for u, margin in checks:
                    point = start.lerp(end, u)
                    hit, normal, _, distance = self.furniture.find_nearest(point, .09)
                    if hit is not None:
                        clearance = distance if (point - hit).dot(normal) >= 0 else -distance
                        penalty += max(0, margin - clearance) ** 2
            if penalty < best:
                best = penalty
                selected, selected_direction = candidate, radial
        self.elbow_directions[side] = selected_direction
        for name, direction in ((upper, selected - shoulder), (lower, endpoint - selected)):
            rotation = self.arm_rotations.get(name)
            if rotation is None:
                rotation = (self.rig.matrix_world @ self.rig.data.bones[name].matrix_local).to_quaternion()
            rotation = (rotation @ FWD).rotation_difference(direction) @ rotation
            self.arm_rotations[name] = rotation
            rig_tools.aim(self.rig, name, rotation)
        rig_tools.aim(self.rig, palm, grip.to_quaternion())

    def offset(self, local):
        return self.facing @ Vector(local)

    def idle(self, side, shift=(0, 0, 0)):
        sign = 1 if side == "R" else -1
        point = self.root + self.offset((sign * .153, .060, .665)) + self.offset(shift)
        direction = self.offset((sign * .03, .23, -1))
        return Hand(point, direction, BRACE)

    def wrist(self, side):
        return self.rig.matrix_world @ self.rig.pose.bones[HAND_PREFIXES[side] + "Palm"].matrix

    def pose(self, frame, right, left, *, shift=(0, 0, 0), lean=0, nod=0, look=0,
             foot_moves=None, elbow_lift=(0, 0)):
        rig, orientation = self.rig, self.facing
        offset = self.offset(shift)
        self.pelvis.location = self.pelvis_space @ offset
        bpy.context.view_layer.update()
        side_axis = orientation @ RGT
        rig_tools.turn_from_rest(rig, "BoneRigSpine1", [(-lean * .7, side_axis)])
        rig_tools.turn_from_rest(rig, "BoneRigSpine3", [(-lean * .3, side_axis)])
        rig_tools.turn_from_rest(rig, "BoneRigHead", [(look, UP), (-nod, side_axis)])
        for side, prefix in LEG_PREFIXES.items():
            movement = (foot_moves or {}).get(side, (0, 0, 0))
            target = self.feet[side] + self.offset(movement)
            thigh, calf, foot = (prefix + suffix for suffix in ("Thigh", "Calf", "Foot"))
            knee_pole = self.root + self.offset((.10 if side == "R" else -.10, .65, .40))
            hip, knee, ankle = rig_tools.limb_joints(rig, thigh, calf, foot, target, knee_pole)
            for bone, direction in ((thigh, knee - hip), (calf, ankle - knee)):
                rest = (rig.matrix_world @ rig.data.bones[bone].matrix_local).to_quaternion()
                rig_tools.aim(rig, bone, (rest @ FWD).rotation_difference(direction) @ rest)
            original = (rig.matrix_world @ rig.data.bones[foot].matrix_local).to_quaternion()
            rig_tools.aim(rig, foot, original)
        for side, target in (("L", left), ("R", right)):
            sign = 1 if side == "R" else -1
            grip = rig_tools.local_directions(target.direction)
            grip = grip @ Matrix.Rotation(math.radians(target.roll), 3, "Y")
            wrist = target.point - grip @ target.landmark
            support_height = .65 + .48 * min(1, abs(target.roll) / 48) if not self.seated else .69
            support_height += elbow_lift[0 if side == "R" else 1]
            pole = self.root + offset + self.offset((sign * .33, -.035, support_height))
            self.reach(side, wrist, grip, pole)
            keys = self.hands[side].data.shape_keys.key_blocks
            for name, value in (("press", target.press), ("pinch", target.pinch), ("grip", target.grip)):
                keys[name].value = value
                keys[name].keyframe_insert("value", frame=frame)
        self.pelvis.keyframe_insert("location", frame=frame, group=self.pelvis.name)
        for bone in rig.pose.bones:
            q = bone.rotation_quaternion.copy()
            previous = self.previous.get(bone.name)
            if previous is not None and q.dot(previous) < 0:
                q.negate()
                bone.rotation_quaternion = q
            self.previous[bone.name] = q
            bone.keyframe_insert("rotation_quaternion", frame=frame, group=bone.name)


def step_offset(frame, enter, leave=None, advance=.20, across=0):
    start, end = enter
    progress = max(0, min(1, (frame - start) / (end - start)))
    height = math.sin(math.pi * progress) * .037
    progress = progress ** 2 * (3 - 2 * progress)
    if leave is not None and frame >= leave[0]:
        p = min(1, (frame - leave[0]) / (leave[1] - leave[0]))
        height = math.sin(math.pi * p) * .034
        progress = 1 - p ** 2 * (3 - 2 * p)
    return across * progress, advance * progress, height


def furniture_surface(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    vertices, triangles = [], []
    for obj in objects:
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        try:
            mesh.calc_loop_triangles()
            start = len(vertices)
            vertices.extend(evaluated.matrix_world @ vertex.co for vertex in mesh.vertices)
            triangles.extend(tuple(start + i for i in face.vertices) for face in mesh.loop_triangles)
        finally:
            evaluated.to_mesh_clear()
    return BVHTree.FromPolygons(vertices, triangles, all_triangles=True)


class Review:
    def __init__(self, number, title, template, duration, cues, style):
        self.scene = bpy.context.scene
        self.scene.name = title
        self.title = title
        self.style = style
        self.template = template
        self.folder = OUTPUT / f"{number:02d} {title}"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.end = duration
        self.cues = cues
        self.fixed = collection(title + " • stationary furniture")
        self.controls = collection("Contact markers")
        self.props = collection("Loose preview props")
        self.actors = []
        self.checks = []
        self.collision_surface = None
        for marker in list(self.scene.timeline_markers):
            self.scene.timeline_markers.remove(marker)
        for frame, caption in cues:
            self.scene.timeline_markers.new(caption, frame=frame)

    def actor(self, name, stance, yaw, seated=False):
        if self.collision_surface is None:
            bpy.context.view_layer.update()
            self.collision_surface = furniture_surface(self.fixed.objects)
        actor = Employee(self.template, name, stance, yaw, self.collision_surface, bool(self.actors), seated)
        self.actors.append(actor)
        rig_tools.anchor(self.controls, name + " • starting point", Vector(stance))
        return actor

    def anchor(self, name, point):
        return rig_tools.anchor(self.controls, name, point)

    def check(self, frame, actor, side, expected, landmark, label, limit=.006):
        self.checks.append((frame, actor, side, Vector(expected), landmark, label, limit))

    def save(self, camera, focus, scale, thumbnail):
        scene = self.scene
        scene.frame_start, scene.frame_end = 1, self.end
        stage = collection("Preview camera and lighting")
        rig_tools.compose(scene, stage, Vector((0, 0, 0)))
        scene.camera.name = "Interaction review camera"
        scene.camera.location = camera
        scene.camera.rotation_euler = (Vector(focus) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera.data.ortho_scale = scale
        scene.render.resolution_x, scene.render.resolution_y = 760, 600
        scene.eevee.taa_render_samples = 12
        for action in bpy.data.actions:
            for curve in action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "LINEAR"
        scene.frame_set(1)
        fixed = [(obj, obj.matrix_world.copy()) for obj in self.fixed.objects]
        for obj, _ in fixed:
            if obj.animation_data is not None:
                raise ValueError(f"Unexpected furniture data on {obj.name}")
        for frame in range(1, self.end + 1):
            scene.frame_set(frame)
            if any(obj.matrix_world != matrix for obj, matrix in fixed):
                raise ValueError(f"{self.title}: furniture moves at frame {frame}")
        print(f"{self.title}: {len(fixed)} furniture meshes stationary over {self.end} frames")
        for f, actor, side, point, landmark, label, limit in self.checks:
            scene.frame_set(f)
            gap = (actor.wrist(side) @ landmark - point).length
            print(f"{self.title} / {label}: {gap * 1000:.1f} mm")
            if gap > limit:
                raise ValueError(f"{self.title}: {label} misses by {gap * 1000:.1f} mm")
        bpy.data.objects.remove(self.template, do_unlink=True)
        for obj in scene.objects:
            obj.select_set(False)
        bpy.context.view_layer.objects.active = self.actors[0].rig
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == "VIEW_3D":
                    space = area.spaces.active
                    space.region_3d.view_perspective = "CAMERA"
                    space.overlay.show_overlays = False
                    space.shading.color_type = "MATERIAL"
        scene.frame_set(thumbnail)
        bpy.ops.file.pack_all()
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / (self.title + " Preview.blend")), compress=True)
        bpy.data.libraries.write(str(HERE / (self.title + " Actions.blend")),
                                 {actor.action for actor in self.actors}, fake_user=True, compress=True)


def arcade(template):
    review = Review(1, "Arcade Cabinet", template, 113,
                    [(1, "Ready"), (23, "Grip joystick"), (34, "First tap"), (64, "Quick inputs"),
                     (91, "Release"), (111, "Step back")], "Woodgrain CRT Arcade Cabinet")
    objects = objects_at(LOUNGE_SCENES, review.style, review.fixed, is_scene=True)
    actor = review.actor("Arcade player", *standing_point(review.title, "ArcadePlayer"))
    knob = top(part(objects, "Red joystick ball")) - UP * .002
    keys = [top(part(objects, "Action button", index=i)) + UP * .002 for i in range(3)]
    review.anchor("Joystick grip", knob)
    for i, point in enumerate(keys, 1):
        review.anchor(f"Button {i}", point)
    hit_frames = [(34, 0), (42, 1), (53, 0), (63, 2), (72, 1), (78, 1), (86, 2)]
    taps = [(1, hand(keys[0] + UP * .069, FWD, "tap")),
            (27, hand(keys[0] + UP * .025, (0, 1, -.38), "tap"))]
    for frame, index in hit_frames:
        point = keys[index]
        taps.extend([(frame - 2, hand(point + UP * .018, (0, 1, -.37), "tap")),
                     (frame, hand(point, (0, 1, -.48), "tap")),
                     (frame + 2, hand(point + UP * .020, (0, 1, -.35), "tap"))])
        review.check(frame, actor, "R", point, INDEX, f"button {index + 1}, frame {frame}")
    review.check(34, actor, "L", knob, GRIP, "joystick grip")
    for f in range(1, review.end + 1):
        advance = scalar([(1, 0), (7, 0), (22, .070), (93, .070), (112, 0)], f)
        engage = scalar([(1, 0), (8, 0), (23, 1), (89, 1), (100, 0)], f)
        feet = {"R": step_offset(f, (5, 17), (94, 103), .074, .03),
                "L": step_offset(f, (12, 23), (103, 112), .074)}
        shift = (0, advance, -.014 * engage)
        steer = scalar([(1, 0), (31, -17), (43, 19), (52, -16), (61, 13), (77, -19), (88, 0)], f)
        left = hand(knob, (steer / 72, 1, -.03), roll=steer * .8)
        actor.pose(f, actor.idle("R", shift).blend(hands(taps, f), engage),
                   actor.idle("L", shift).blend(left, engage), shift=shift,
                   lean=2 + 5 * engage, nod=scalar([(1, 2), (32, 12), (50, 2), (82, 9), (110, 1)], f),
                   look=steer * .18, foot_moves=feet, elbow_lift=(.07 * engage, .12 * engage))
    review.save((-1.80, -3.9, 2.80), (0, -.29, .90), 2.62, 63)


def pinball(template):
    review = Review(2, "Pinball Machine", template, 125,
                    [(1, "Approach"), (24, "Grip plunger"), (34, "Pull and release"),
                     (48, "Set both hands"), (61, "Flipper taps"), (112, "Release")], "Chrome Space-Race Pinball")
    objects = objects_at(LOUNGE_SCENES, review.style, review.fixed, is_scene=True)
    actor = review.actor("Pinball player", *standing_point(review.title, "PinballPlayer"))
    knob = part(objects, "Plunger knob").location.copy() + Vector((0, -.013, .018))
    left_button = part(objects, "Side flipper button", sign=-1, axis=0).location.copy() - RGT * .011
    right_button = part(objects, "Side flipper button", sign=1, axis=0).location.copy() + RGT * .011
    for label, pos in (("Plunger", knob), ("Left flipper button", left_button), ("Right flipper button", right_button)):
        review.anchor(label, pos)
    beats = {"L": (51, 62, 75, 86, 99), "R": (56, 68, 81, 91, 100)}

    def flipper(side, frame):
        sign = 1 if side == "R" else -1
        button = right_button if side == "R" else left_button
        pressure = max(max(0, 1 - abs(frame - beat) / 2) for beat in beats[side])
        point = button + RGT * (sign * (.017 * (1 - pressure)))
        return hand(point, (-sign * .50, .76, -.63), "tap", roll=sign * 43)

    for side, point in (("L", left_button), ("R", right_button)):
        for frame in beats[side]:
            review.check(frame, actor, side, point, INDEX, f"{side} flipper at {frame}")
    review.check(24, actor, "R", knob, GRIP, "plunger grip")
    for f in range(1, review.end + 1):
        forward = scalar([(1, 0), (5, 0), (23, .222), (109, .222), (125, 0)], f)
        weight = scalar([(1, 0), (15, 0), (24, 1), (108, 1), (121, 0)], f)
        shift = (.012 * weight, forward, -.026 * weight)
        release = scalar([(1, 0), (24, 0), (33, 1), (37, 1)], f)
        launch = hand(knob + Vector((.010 * release, -.079 * release, .037 * release)),
                      (.09, 1, -.31), roll=-20 * release)
        through = hand((.426, -.717, .943), (.16, 1, -.42), "tap", roll=48)
        right = hands([(1, launch), (36, launch), (41, through), (49, flipper("R", f))], f)
        left_waypoint = hand((-.419, -.734, .938), (-.18, 1, -.48), "tap", roll=-47)
        left = hands([(19, left_waypoint), (35, left_waypoint), (43, flipper("L", f))], f)
        left_engage = scalar([(1, 0), (19, 0), (40, 1), (108, 1), (121, 0)], f)
        feet = {"R": step_offset(f, (5, 16), (111, 119), .215, .052),
                "L": step_offset(f, (13, 24), (118, 125), .194, -.039)}
        outwards = scalar([(1, 0), (107, 0), (114, 1), (125, 0)], f)
        right_pose = actor.idle("R", shift).blend(right, weight)
        left_pose = actor.idle("L", shift).blend(left, left_engage)
        right_pose.point += Vector((.048, -.05, .068)) * outwards
        left_pose.point += Vector((-.048, -.05, .068)) * outwards
        actor.pose(f, right_pose, left_pose,
                   shift=shift, lean=5 + 19 * weight, nod=7 + 13 * weight,
                   look=scalar([(1, 0), (24, -10), (45, -2), (72, 7), (94, -6), (120, 0)], f),
                   foot_moves=feet)
    review.save((2.95, -3.05, 2.35), (0, -.20, .88), 2.88, 33)


def foosball(template):
    review = Review(3, "Foosball Table", template, 138,
                    [(1, "Ready at both sides"), (24, "Grip rods"), (54, "Near player shoots"),
                     (75, "Switch rods"), (99, "Far player counters"), (121, "Release")], "Walnut Foosball Table")
    objects = objects_at(LOUNGE_SCENES, review.style, review.fixed, is_scene=True)
    near = review.actor("Foosball near player", *standing_point(review.title, "FoosballPlayerNear"))
    far = review.actor("Foosball far player", *standing_point(review.title, "FoosballPlayerFar"))
    for actor, half, side in ((near, "Near", -1), (far, "Far", 1)):
        grips = [part(objects, "Ribbed grip", sign=side, index=i).location.copy() for i in range(4)]
        right, spare, left = (grips[1], grips[2], grips[0]) if side == -1 else (grips[2], grips[1], grips[3])
        for label, point in (("right", right), ("left", left), ("switch", spare)):
            review.anchor(f"{half} {label} rod grip", point)
        shoot = 54 if side == -1 else 99
        review.check(24, actor, "R", right + UP * .019, GRIP, half + " initial right grip")
        review.check(24, actor, "L", left + UP * .019, GRIP, half + " initial left grip")
        review.check(shoot, actor, "R", (right if side == -1 else spare) + UP * .019, GRIP, half + " shot contact")
        for f in range(1, review.end + 1):
            active = scalar([(1, 0), (6, 0), (24, 1), (117, 1), (136, 0)], f)
            switched = scalar([(1, 0), (65, 0), (82, 1)], f)
            regrip = max(0, math.sin(math.pi * switched)) * .064
            travel = scalar([(1, 0), (27, 0), (36, -.025), (44, .033), (49, -.034), (54, 0),
                             (61, .020), (69, 0), (82, 0), (90, -.028), (99, 0), (109, .025), (118, 0)], f)
            hit = scalar([(1, 0), (shoot - 7, 0), (shoot - 3, -27),
                          (shoot, 38), (shoot + 5, 8), (shoot + 13, 0)], f)
            right_point = right.lerp(spare, switched) + Vector((0, -side * travel, .019 + regrip))
            left_point = left + Vector((0, side * travel * .70, .019))
            shift = (switched * .048 + math.sin((f - 24) / 9) * .019 * active,
                     .064 * active, -.024 * active)
            feet = {"R": step_offset(f, (5, 17), (121, 131), .083, .070),
                    "L": step_offset(f, (13, 24), (127, 137), .066, -.023)}
            roll = -side * hit
            target = hand(right_point, actor.offset((.08, .77, -.66)), roll=roll)
            target.grip = 1 - min(1, regrip / .054)
            support = hand(left_point, actor.offset((-.07, .77, -.66)), roll=-roll * .21)
            approach = .088 * math.sin(math.pi * active)
            target_center = actor.idle("R", shift).blend(target, active)
            support_center = actor.idle("L", shift).blend(support, active)
            target_center.point += UP * approach
            support_center.point += UP * approach
            actor.pose(f, target_center, support_center,
                       shift=shift, lean=6 + active * 13 + abs(hit) / 19,
                       nod=13 + 17 * active, look=-side * (switched * 8 - hit / 6),
                       foot_moves=feet)
    review.save((3.30, -2.85, 2.35), (0, 0, .68), 2.82, 54)


def free_prop(review, parts, name):
    root = bpy.data.objects.new(name, None)
    review.props.objects.link(root)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = .015
    bpy.context.view_layer.update()
    origin = parts[0].location.copy()
    root.location = origin
    for obj in parts:
        review.props.objects.link(obj)
        review.fixed.objects.unlink(obj)
        obj.parent = root
        obj.location -= origin
    return root, origin


def air_hockey(template):
    review = Review(4, "Air Hockey Table", template, 150,
                    [(1, "Ready at both goals"), (27, "Grip mallets"), (47, "Near shot"),
                     (73, "Far return"), (101, "Near counter"), (133, "Park mallets")], "Low Black Air Hockey Table")
    objects = objects_at(LOUNGE_SCENES, review.style, review.fixed, is_scene=True)
    puck = part(objects, "Black puck")
    review.props.objects.link(puck)
    review.fixed.objects.unlink(puck)
    puck_path = [(1, (.14, -.23)), (34, (.14, -.23)), (47, (.116, -.536)),
                 (56, (.316, -.08)), (61, (.348, .232)), (73, (-.102, .536)),
                 (84, (-.28, .065)), (92, (-.246, -.31)), (101, (.104, -.538)),
                 (113, (.325, -.02)), (123, (.12, .50)), (135, (-.12, .38)), (150, (-.12, .38))]
    for frame, (x, y) in puck_path:
        puck.location = (x, y, .825)
        puck.keyframe_insert("location", frame=frame)
    mallets = []
    for label, side in (("Near", -1), ("Far", 1)):
        base = part(objects, "Mallet base", sign=side)
        grip = part(objects, "Mallet grip", sign=side)
        hold_height = top(grip).z
        mallet, origin = free_prop(review, [base, grip], label + " mallet • loose prop")
        park = Vector((-side * .074, side * .699, origin.z))
        mallets.append((label, side, mallet, park, hold_height - origin.z))
    for label, side, mallet, park, lift in mallets:
        actor = review.actor(f"Air hockey {label.lower()} player", *standing_point(review.title, "AirHockeyPlayer" + label))
        brace = Vector((side * .275, side * .949, .886))
        review.anchor(label + " rail brace", brace)
        review.anchor(label + " parked mallet", park + UP * lift)
        right_path = ([(1, park), (27, park), (36, (.20, -.755, .825)), (47, (.116, -.620, .825)),
                       (53, (.155, -.600, .825)), (63, (.169, -.759, .825)), (81, (-.13, -.748, .825)),
                       (93, (-.177, -.676, .825)), (101, (.104, -.622, .825)), (106, (.149, -.600, .825)),
                       (120, (.13, -.751, .825)), (134, park)]
                      if side == -1 else
                      [(1, park), (27, park), (42, (-.077, .762, .825)), (58, (-.23, .751, .825)),
                       (68, (-.038, .689, .825)), (73, (-.102, .620, .825)), (79, (-.127, .600, .825)),
                       (88, (-.18, .76, .825)), (110, (-.026, .759, .825)), (122, (-.124, .635, .825)),
                       (134, park)])
        check_frames = (27, 47, 101) if side == -1 else (27, 73)
        for frame in check_frames:
            review.check(frame, actor, "R", vector(right_path, frame) + UP * lift, GRIP, f"{label} mallet frame {frame}")
        review.check(47, actor, "L", brace, BRACE, label + " rail brace")
        for f in range(1, review.end + 1):
            active = scalar([(1, 0), (14, 0), (27, 1), (134, 1), (143, 0)], f)
            hand_raise = scalar([(1, 0), (6, 0), (15, 1), (143, 1), (150, 0)], f)
            point = vector(right_path, f)
            mallet.location = point
            mallet.keyframe_insert("location", frame=f)
            arm_target = hand(point + UP * lift, actor.offset((.04, .80, -.68)), roll=8 * side)
            brace_target = hand(brace, actor.offset((-.05, .47, -.81)), "brace")
            reach = max(0, (.73 - abs(point.y)) * 4) * active
            lateral = -side * point.x * .21 * active
            advance = scalar([(1, 0), (5, 0), (26, .206), (135, .206), (149, .124)], f)
            shift = (lateral, advance + reach * .020, -.026 * active)
            feet = {"R": step_offset(f, (4, 18), None, .241, .109),
                    "L": step_offset(f, (12, 26), None, .199, -.091)}
            if f > 135:
                for key, start, end in (("R", 136, 146), ("L", 142, 150)):
                    x, y, _ = feet[key]
                    back, _, raise_amount = step_offset(f, (start, end), None, .10, .10)
                    feet[key] = (x, y - back, raise_amount)
            puck_x = vector([(t, (x, y, 0)) for t, (x, y) in puck_path], f).x
            ready_r = hand(actor.root + actor.offset((.265, .188, .977)), actor.offset((.04, .80, -.32)), "brace")
            ready_l = hand(actor.root + actor.offset((-.289, .158, .964)), actor.offset((-.08, .80, -.35)), "brace")
            dominant = actor.idle("R", shift).blend(ready_r, hand_raise).blend(arm_target, active)
            support = actor.idle("L", shift).blend(ready_l, hand_raise).blend(brace_target, active)
            actor.pose(f, dominant, support,
                       shift=shift, lean=4 + active * 12 + reach * 11,
                       nod=12 + 21 * active, look=side * puck_x * 43,
                       foot_moves=feet, elbow_lift=(.31 * active, .26 * active))
    review.save((3.9, -2.95, 2.71), (0, 0, .62), 3.45, 47)


def seated_setup(review):
    stand = objects_at(ART_SCENES, "Drafting_Stand", review.fixed)
    stand_top = top(stand["Oak support shelf"]).z
    chair_center = Vector((0, -.618, 0))
    chair = objects_at(CHAIR_SCENES, "Tubular_Sled_Chair", review.fixed)
    rotation = Matrix.Translation(chair_center) @ Matrix.Rotation(math.pi, 4, "Z")
    bpy.context.view_layer.update()
    for obj in chair.values():
        obj.matrix_world = rotation @ obj.matrix_world
    board = objects_at(ART_SCENES, review.style, review.fixed, (0, 0, stand_top))
    # The stock seat marker is 0.07 m behind the chair origin and 0.395 m high.
    employee = review.actor(review.title + " artist", (0, chair_center.y - .041, 0), 180, seated=True)
    return employee, board


def pencil_proxy(review):
    pencil = bpy.data.objects.new("Pencil • loose preview prop", None)
    review.props.objects.link(pencil)
    for name, color, profile in (
        ("Graphite tip", (.038, .039, .041), [(0, .0008), (.012, .0035)]),
        ("Sharpened wood", (.62, .38, .16), [(.012, .0035), (.028, .006)]),
        ("Ochre shaft", (.78, .45, .10), [(.028, .006), (.150, .006)]),
        ("Eraser cap", (.55, .20, .18), [(.150, .006), (.162, .006)]),
    ):
        vertices, faces = [], []
        rig_tools.tube(vertices, faces, [((0, 0, z), radius, radius) for z, radius in profile], RGT, FWD, 6)
        part = rig_tools.mesh_object(review.props, name, vertices, faces, rig_tools.material(name, color))
        part.parent = pencil
    pencil.rotation_mode = "QUATERNION"
    return pencil


def put_pencil(pencil, tip, axis, frame):
    pencil.location = tip
    pencil.rotation_quaternion = axis.normalized().to_track_quat("Z", "Y")
    pencil.keyframe_insert("location", frame=frame)
    pencil.keyframe_insert("rotation_quaternion", frame=frame)


def drawing_curve(review, points, first, last, parent=None):
    curve = bpy.data.curves.new("Graphite stroke", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = .00155
    curve.bevel_resolution = 2
    line = curve.splines.new("POLY")
    line.points.add(len(points) - 1)
    for control, point in zip(line.points, points):
        control.co = (*point, 1)
    curve.materials.append(rig_tools.material("Graphite stroke", (.077, .087, .095)))
    result = bpy.data.objects.new("Graphite stroke • contact preview", curve)
    review.props.objects.link(result)
    result.parent = parent
    curve.bevel_factor_end = 0
    curve.keyframe_insert("bevel_factor_end", frame=first)
    curve.bevel_factor_end = 1
    curve.keyframe_insert("bevel_factor_end", frame=last)
    return result


def seated_pose(artist, frame, right, left, *, lean=8, nod=20, look=0, sideways=0, elbow_lift=(0, 0)):
    artist.pose(frame, right, left, shift=(sideways, .037, -.255), lean=lean, nod=nod, look=look,
                foot_moves={"R": (.030, .377, 0), "L": (-.022, .345, 0)}, elbow_lift=elbow_lift)


def drafting(template):
    review = Review(5, "Tilting Drafting Board", template, 126,
                    [(1, "Pencil ready"), (28, "Brace sheet"), (40, "Set pencil"),
                     (82, "Finish long stroke"), (91, "Lift pencil"), (116, "Check line")], "Tilting_Drafting_Board")
    artist, board = seated_setup(review)
    paper = board["Stack of blank drawing sheets"]
    bpy.context.view_layer.update()
    sheet_transform = paper.matrix_world.copy()
    paper_z = max(v.co.z for v in paper.data.vertices)
    normal = sheet_transform.to_3x3() @ UP

    def sheet_point(x, y):
        return sheet_transform @ Vector((x, y, paper_z + .0018))

    brace = sheet_point(-.152, -.106) + UP * .002
    start = sheet_point(-.097, -.132)
    finish = sheet_point(.202, -.027)
    review.anchor("Paper brace", brace)
    review.anchor("Pencil start", start)
    review.anchor("Pencil finish", finish)
    pencil = pencil_proxy(review)
    graphite = (start + normal * .0009, finish + normal * .0009)
    drawing_curve(review, graphite, 40, 82)
    direction = Vector((-.47, -.39, .79)).normalized()
    grip_offset = direction * .043
    for frame, point in ((40, start), (61, start.lerp(finish, .5)), (82, finish)):
        review.check(frame, artist, "R", point + grip_offset, TOOL, f"pencil grip at {frame}")
    review.check(32, artist, "L", brace, BRACE, "sheet brace")
    for f in range(1, review.end + 1):
        fraction = max(0, min(1, (f - 40) / 42))
        tip = start.lerp(finish, fraction)
        height = scalar([(1, .14), (20, .085), (37, .022), (40, 0),
                         (82, 0), (92, .068), (111, .090), (126, .080)], f)
        tip += normal * height
        if f > 91:
            tip += Vector((-.083, -.072, 0)) * scalar([(91, 0), (111, 1)], f)
        put_pencil(pencil, tip, direction, f)
        right = hand(tip + grip_offset, (.07, 1, -.42), "tool", roll=20)
        support = hand(brace, (-.10, 1, -.62), "brace")
        engaged = scalar([(1, 0), (11, 0), (28, 1), (103, 1), (121, 0)], f)
        idle = hand((-.17, -.438, .593), (-.10, .82, -.46), "brace")
        seated_pose(artist, f, right, idle.blend(support, engaged),
                    lean=7 + 7 * engaged, nod=15 + 10 * engaged,
                    look=8 - 17 * fraction, sideways=-.027 + .057 * fraction, elbow_lift=(0, .14 * engaged))
    review.save((2.12, -2.75, 2.16), (.015, -.225, .54), 1.83, 70)


def registered_cel(review):
    # Mesh tiles leave real openings in the front of the three registration pegs.
    vertices, faces = [], []
    for y0, y1, cuts in [(-.347, .055, []), (.055, .077, [(-.173, -.131), (-.014, .014), (.131, .173)]),
                         (.077, .091, [])]:
        spans = [-.219] + [x for gap in cuts for x in gap] + [.219]
        for x0, x1 in zip(spans[::2], spans[1::2]):
            start = len(vertices)
            vertices.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)])
            faces.append(tuple(range(start, start + 4)))
    mat = rig_tools.material("Frosted review cel", (.69, .78, .73))
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Roughness"].default_value = .32
    sheet = rig_tools.mesh_object(review.props, "Cel • loose preview prop", vertices, faces, mat)
    sheet.rotation_mode = "QUATERNION"
    rim = sheet.modifiers.new("Thin acetate", "SOLIDIFY")
    rim.thickness = .0015
    return sheet


def cel(template):
    review = Review(6, "Cel Animation Desk", template, 158,
                    [(1, "Hold cel over pegs"), (29, "Seat cel"), (48, "Pick up pencil"),
                     (58, "Begin tracing"), (104, "Line complete"), (120, "Lift cel"), (147, "Inspect drawing")],
                    "Cel_Animation_Desk")
    artist, board = seated_setup(review)
    peg = board["Round center registration peg"]
    pane = board["Frosted blank cel on the lightbox"]
    sheet = registered_cel(review)
    pencil = pencil_proxy(review)
    dock = Vector((peg.location.x, peg.location.y - .066, top(pane).z + .003))
    for name in ("Round center registration peg", "Flat registration peg", "Flat registration peg.001"):
        review.anchor(name + " • seat cel here", top(board[name]))
    paper_hold = {"R": Vector((.177, -.318, .004)), "L": Vector((-.171, -.318, .004))}
    outline = [(-.072, -.293), (-.036, -.253), (.002, -.227), (.055, -.235),
               (.092, -.272), (.135, -.294), (.166, -.276)]
    stroke = [Vector((x, y, .0018)) for x, y in outline]
    drawing_curve(review, stroke, 58, 104, sheet)
    stored_pencil = Vector((.219, -.268, top(pane).z + .013))
    writing_axis = Vector((-.41, -.45, .795)).normalized()
    trace_keys = []
    traveled = [0]
    for first, second in zip(stroke, stroke[1:]):
        traveled.append(traveled[-1] + (second - first).length)
    for point, distance in zip(stroke, traveled):
        trace_keys.append((58 + 46 * distance / traveled[-1], point))

    def trace_tip(frame):
        for (a, p), (b, q) in zip(trace_keys, trace_keys[1:]):
            if frame <= b:
                return p.lerp(q, max(0, (frame - a) / (b - a)))
        return trace_keys[-1][1]

    for f in range(1, review.end + 1):
        height = scalar([(1, .054), (12, .047), (21, .048), (29, 0),
                         (117, 0), (125, .055), (144, .101), (158, .101)], f)
        slide = scalar([(1, -.044), (20, 0), (123, 0), (143, -.079)], f)
        pitch = scalar([(1, -8), (20, 0), (125, 0), (146, -26)], f)
        yaw = scalar([(1, -7), (20, 0), (158, 0)], f)
        sheet.location = dock + Vector((0, slide, height))
        sheet.rotation_quaternion = (Matrix.Rotation(math.radians(yaw), 3, "Z") @
                                     Matrix.Rotation(math.radians(pitch), 3, "X")).to_quaternion()
        sheet.keyframe_insert("location", frame=f)
        sheet.keyframe_insert("rotation_quaternion", frame=f)
        sheet_matrix = Matrix.Translation(sheet.location) @ sheet.rotation_quaternion.to_matrix().to_4x4()
        left_contact = sheet_matrix @ paper_hold["L"]
        right_contact = sheet_matrix @ paper_hold["R"]
        left = hand(left_contact, (-.04, .72, -.67), "pinch")
        guide = hand(right_contact, (.07, .72, -.65), "pinch")
        pencil_use = scalar([(1, 0), (48, 0), (56, 1), (107, 1), (112, 0)], f)
        wrist_seek = scalar([(1, 0), (35, 0), (48, 1), (112, 1), (119, 0)], f)
        trace = dock + trace_tip(f)
        trace.z += scalar([(1, .060), (56, .077), (58, 0), (104, 0), (107, .052), (117, .076)], f)
        tip = stored_pencil.lerp(trace, pencil_use)
        axis = RGT.lerp(writing_axis, pencil_use).normalized()
        put_pencil(pencil, tip, axis, f)
        pencil_hand = hand(tip + axis * .043, (0, 1, -.33), "tool", roll=19 * pencil_use)
        right = guide.blend(pencil_hand, wrist_seek)
        fraction = max(0, min(1, (f - 58) / 46))
        seated_pose(artist, f, right, left, lean=scalar([(1, 12), (32, 10), (59, 15), (111, 12), (146, 6)], f),
                    nod=scalar([(1, 21), (26, 29), (58, 25), (100, 24), (145, 14)], f),
                    look=10 - 19 * fraction, sideways=-.028 + .049 * fraction,
                    elbow_lift=(.12 * wrist_seek, 0))
        if f in (12, 29, 146):
            review.check(f, artist, "L", left_contact, PINCH, f"left cel grip at {f}")
            review.check(f, artist, "R", right_contact, PINCH, f"right cel grip at {f}")
        elif f in (58, 76, 104):
            review.check(f, artist, "R", tip + axis * .043, TOOL, f"tracing grip at {f}")
    review.save((-1.90, -2.45, 2.24), (-.02, -.23, .55), 1.83, 147)


def build_all(only=None):
    builders = (arcade, pinball, foosball, air_hockey, drafting, cel)
    for i, build in enumerate(builders, 1):
        if only is not None and i not in only:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(rig_tools.RIG_FILE))
        template = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
        build(template)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build_all({int(arg) for arg in args} if args else None)
