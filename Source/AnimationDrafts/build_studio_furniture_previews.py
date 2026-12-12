"""Build the rotary phone, compact synth, and overhead projector review scenes."""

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
from build_additional_furniture_previews import Interaction, bounds, key_matrix, set_location

OUTPUT = actors.OUTPUT.parent / "furniture-interaction-batch-3"
OFFICE = actors.REPO / "Source/OfficeModelDrafts"
rig = actors.rig_tools
V = Vector
Z = V((0, 0, 1))
I = Matrix.Identity(3)
hand = actors.hand
ease = actors.scalar


def rotation(degrees, axis):
    return Matrix.Rotation(math.radians(degrees), 3, axis)


def pivot_parts(parts, frame, center, target, turn):
    for obj, point, rest in parts:
        key_matrix(obj, frame, target + turn @ (point - center), turn @ rest)


def transforms(objects):
    return [(obj, obj.location.copy(), obj.rotation_euler.to_matrix()) for obj in objects]


def seated_desk(review, x=0):
    desk = actors.objects_at(actors.CHAIR_SCENES, "Crank_Frame_Desk", review.fixed)
    chair = actors.objects_at(actors.CHAIR_SCENES, "Tubular_Sled_Chair", review.fixed)
    chair_center = V((x, -.622, 0))
    matrix = Matrix.Translation(chair_center) @ Matrix.Rotation(math.pi, 4, "Z")
    bpy.context.view_layer.update()
    for obj in chair.values():
        obj.matrix_world = matrix @ obj.matrix_world
    return actors.top(actors.part(desk, "Laminate worktop")).z, (x, chair_center.y - .041, 0)


def lap(actor, side):
    return hand(actor.root + V((.155 if side == "R" else -.155, .095, .468)),
                (0, .80, -.55), "brace")


def visibility(obj, frame, visible):
    obj.hide_render = not visible
    obj.keyframe_insert("hide_render", frame=frame)


def lead_curve(review, material):
    data = bpy.data.curves.new("Flexible handset cord", "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = .003
    data.bevel_resolution = 2
    spline = data.splines.new("POLY")
    spline.points.add(48)
    spline.use_smooth = True
    data.materials.append(material)
    obj = bpy.data.objects.new(data.name, data)
    review.moving.objects.link(obj)
    return spline


def cord_pose(spline, frame, base, receiver, desk, lift):
    for i, point in enumerate(spline.points):
        t = i / (len(spline.points) - 1)
        taper = math.sin(math.pi * t)
        curl = math.tau * 4 * t
        center = base.lerp(receiver, t)
        center.x -= taper * (.051 + .026 * lift)
        center.y -= taper * (.037 + .061 * lift)
        center.z = max(desk + .005, center.z - taper * (.006 + .062 * lift))
        point.co = (center.x + .004 * taper * math.cos(curl), center.y + .005 * taper * math.sin(curl),
                    center.z + .004 * taper * math.cos(curl), 1)
        point.keyframe_insert("co", frame=frame)


def phone(template):
    title = "Rotary Desk Phone"
    review = Interaction(1, title, template, 209, [
        (1, "Ready"), (23, "Grip handset"), (49, "Handset at ear"), (60, "Dial first digit"),
        (102, "Dial second digit"), (126, "Listen"), (170, "Lower handset"),
        (193, "Hang up"), (209, "End"),
    ], title)
    desk, stance = seated_desk(review, x=-.120)
    offset = V((-.100, -.249, desk))
    objects = actors.objects_at(OFFICE / "Office Model Drafts.blend", "Rotary_Phone", review.fixed, offset)
    handset = [o for name, o in objects.items() if name.startswith(("Earpiece", "Handset seam", "Handset grip"))]
    dial = [o for name, o in objects.items() if name.startswith(("Ivory finger wheel", "Dark finger recess"))]
    review.animate(*handset, *dial)
    cable = objects["Handset lead"]
    lead = lead_curve(review, cable.data.materials[0])
    bpy.data.objects.remove(cable, do_unlink=True)
    actor = review.actor("Lift, dial, listen and hang up", stance, 180, seated=True)
    handset_origin = objects["Handset grip"].location.copy()
    dial_center = objects["Ivory finger wheel"].location.copy()
    receiver_parts = transforms(handset)
    dial_parts = transforms(dial)
    dial_face = rotation(12, "X")
    tilt = rotation(25, "X") @ rotation(-90, "Y")
    head = actor.rig.pose.bones["BoneRigHead"]
    ear_rest = head.bone.matrix_local.inverted() @ V((.077, .004, 1.231))
    ear_end = V((.073, -.004, -.023))
    grip = V((0, -.012, .010))
    digits = [(60, 77, 89, 58), (102, 121, 135, 124)]
    review.anchor("Handset cradle grip", handset_origin + grip)
    review.anchor("Dial axis", dial_center)
    for frame in range(1, review.end + 1):
        lift = ease([(1, 0), (23, 0), (49, 1), (170, 1), (193, 0), (209, 0)], frame)
        press = 0
        fingertip = None
        right = lap(actor, "R")
        for start, stop, returned, angle in digits:
            if not start - 12 <= frame <= returned:
                continue
            travel = -(angle + 31)
            press = ease([(start, 0), (stop, travel), (stop + 2, travel), (returned, 0)], frame)
            phase = math.radians(angle + (press if frame <= stop else travel))
            fingertip = dial_center + dial_face @ V((.036 * math.cos(phase), .036 * math.sin(phase), .0048))
            approach = ease([(start - 12, .083), (start, 0), (stop, 0), (stop + 7, .077)], frame)
            weight = ease([(start - 12, 0), (start - 4, 1), (stop, 1), (stop + 9, 0)], frame)
            right = right.blend(hand(fingertip + Z * approach, (-.20, .77, -.65), "tap"), weight)
            break
        dial_turn = dial_face @ rotation(press, "Z") @ dial_face.inverted()
        pivot_parts(dial_parts, frame, dial_center, dial_center, dial_turn)
        nod = ease([(1, 8), (23, 16), (49, 2), (62, 19), (120, 14),
                    (130, 4), (170, 4), (193, 17), (209, 8)], frame)
        look = ease([(1, 0), (50, 0), (130, 5), (170, 5), (193, 0)], frame)
        idle_l = lap(actor, "L")
        actors.seated_pose(actor, frame, right, idle_l, lean=4, nod=nod, look=look)
        ear = actor.rig.matrix_world @ head.matrix @ ear_rest
        seated_receiver = ear + V((-.004, -.006, -.005)) - tilt @ ear_end
        turn = I.to_quaternion().slerp(tilt.to_quaternion(), lift).to_matrix()
        center = handset_origin.lerp(seated_receiver, lift)
        center.y -= .076 * math.sin(math.pi * lift)
        center.z += .037 * math.sin(math.pi * lift)
        grab = hand(center + turn @ grip, (-.06, .86, -.40 + .52 * lift), roll=23 * lift)
        hold = ease([(1, 0), (10, 0), (23, 1), (193, 1), (209, 0)], frame)
        actors.seated_pose(actor, frame, right, idle_l.blend(grab, hold), lean=4, nod=nod, look=look)
        pivot_parts(receiver_parts, frame, handset_origin, center, turn)
        cord_pose(lead, frame, offset + V((-.086, .018, .025)),
                  center + turn @ V((-.091, -.002, -.014)), desk, lift)
        if frame in (23, 42, 49, 126, 181, 193):
            review.check(frame, actor, "L", grab.point, actors.GRIP, "Handset grip")
        if any(start <= frame <= stop for start, stop, _, _ in digits):
            review.check(frame, actor, "R", fingertip, actors.INDEX, "Finger in dial recess")
    review.save((-2.68, -.85, 1.72), (-.20, -.31, .61), 1.78, 72)


def synth(template):
    title = "Compact Synth Workstation"
    review = Interaction(2, title, template, 186, [
        (1, "Hands ready"), (27, "First bass note"), (35, "Play melody"), (89, "Turn filter knob"),
        (136, "Resume playing"), (164, "Hold final interval"), (186, "End"),
    ], title)
    desk, stance = seated_desk(review)
    objects = actors.objects_at(actors.ART_SCENES, "Compact_Synth", review.fixed, (0, -.020, desk))
    white = sorted((o for name, o in objects.items() if name.startswith("Ivory key")), key=lambda o: o.location.x)
    notes = {
        "R": [(35, 40, 17), (46, 51, 19), (57, 63, 18), (70, 76, 21),
              (104, 111, 19), (119, 123, 20), (137, 142, 18),
              (151, 156, 21), (164, 176, 19)],
        "L": [(27, 39, 8), (53, 66, 10), (74, 84, 9), (136, 145, 8), (164, 176, 10)],
    }
    knob = objects["Rotary control.002"]
    stripe = objects["Knob index.002"]
    display = objects["Olive patch display"]
    played = {white[index] for sequence in notes.values() for _, _, index in sequence}
    review.animate(*played, knob, stripe, display)
    actor = review.actor("Play compact synth and adjust filter", stance, 180, seated=True)
    knob_origin = knob.location.copy()
    knob_contact = knob_origin + V((0, -.010, .011))
    knobs = transforms([knob, stripe])
    origins = {obj: obj.location.copy() for obj in played}
    glow = motion.emissive(display, (.52, .70, .21))
    screen = objects["Curved CRT glass"]
    low, _ = bounds(screen)
    meter_material = rig.material("Muted green CRT meter", (.040, .139, .079))
    meters = []
    for row, label in enumerate(("Note level", "Filter setting")):
        lights = []
        for i in range(9):
            segment = motion.box(review.moving, f"{label} segment {i + 1}",
                                 (-.097 + .024 * i, low.y - .001, low.z + .053 + .042 * row),
                                 (.018, .001, .017), meter_material)
            lights.append(motion.emissive(segment, (.27, .83, .38)))
        meters.append(lights)
    note_level = 0.0
    strikes = {key: actors.top(key).z for key in played}
    review.anchor("Filter control", knob_origin)
    for frame in range(1, review.end + 1):
        angle = ease([(1, 0), (94, 0), (112, 78), (186, 78)], frame)
        turn = rotation(angle, "Z")
        pivot_parts(knobs, frame, knob_origin, knob_origin, turn)
        depths = dict.fromkeys(played, 0.0)
        poses = {}
        for side, sequence in notes.items():
            start_point = lap(actor, side)
            ready = hand((.112 if side == "R" else -.115, -.295, desk + .109), (0, .83, -.46), "tap")
            hands_at = [(1, start_point), (19, ready)]
            active = None
            for start, end, index in sequence:
                key = white[index]
                depth = ease([(start - 3, 0), (start, .007), (end, .007), (end + 3, 0)], frame)
                point = V((key.location.x, -.284, strikes[key]))
                raised = hand(point + Z * .036, (0, .82, -.54), "tap")
                press = hand(point - Z * depth, (0, .82, -.54), "tap")
                hands_at.extend([(start - 4, raised), (start, press), (end, press), (end + 4, raised)])
                if start - 3 <= frame <= end + 3:
                    depths[key] = max(depths[key], depth)
                if start <= frame <= end:
                    active = press
            if side == "L":
                control = hand(knob_origin + turn @ (knob_contact - knob_origin), (0, .89, -.45), "pinch", roll=36)
                raised = hand(knob_contact + V((0, -.115, .085)), (0, .91, -.42), "pinch")
                hands_at.extend([(90, raised), (94, control), (114, control),
                                 (123, raised)])
                if 94 <= frame <= 114:
                    review.check(frame, actor, side, control.point, actors.PINCH, "Filter knob")
            if side == "R":
                hover = hand((.158, -.385, desk + .138), (0, .82, -.54), "tap")
                hands_at.extend([(82, hover), (98, hover)])
            hands_at.append((186, start_point))
            poses[side] = actors.hands(sorted(hands_at, key=lambda beat: beat[0]), frame)
            if active is not None:
                review.check(frame, actor, side, active.point, actors.INDEX, "Pressed synth key")
        for key, depth in depths.items():
            set_location(key, frame, origins[key] - Z * depth)
        motion.light_key(glow, frame, .22 + .25 * (sum(depths.values()) / .014) + .52 * angle / 78)
        note_level = max(note_level * .88, min(8.8, .65 + 560 * sum(depths.values())))
        for level, segments in zip((note_level, 2 + 6 * angle / 78), meters):
            for segment, glow_input in enumerate(segments):
                brightness = min(1, max(0, level - segment))
                motion.light_key(glow_input, frame, .05 + 1.1 * brightness)
        nod = ease([(1, 10), (21, 22), (87, 22), (103, 13), (125, 20), (176, 20), (186, 9)], frame)
        lean_in = ease([(1, 0), (83, 0), (94, 1), (114, 1), (129, 0), (186, 0)], frame)
        actor.pose(frame, poses["R"], poses["L"], lean=7 + 15 * lean_in, nod=nod,
                   shift=(0, .037 + .077 * lean_in, -.255),
                   foot_moves={"R": (.030, .377, 0), "L": (-.022, .345, 0)},
                   elbow_lift=(.24 * lean_in, .12 * lean_in))
    review.save((2.4, -2.17, 1.91), (0, -.19, .57), 2.09, 105)


def chart(review, center, dimensions, paper, ink, projected=False):
    width, height = dimensions
    root = bpy.data.objects.new("Projected chart" if projected else "Held transparency", None)
    review.props.objects.link(root)
    parts = [
        ("Chart background", (0, 0), (1, 1), paper),
        ("Horizontal axis", (-.025, -.29), (.75, .024), ink),
        ("Vertical axis", (-.397, .01), (.018, .616), ink),
        ("Short bar", (-.23, -.12), (.126, .30), ink),
        ("Medium bar", (-.024, -.038), (.126, .462), ink),
        ("Tall bar", (.18, .044), (.126, .628), ink),
        ("Title bar", (-.203, .36), (.367, .041), ink),
    ]
    for name, (x, y), (w, h), material in parts:
        layer = -1 if name == "Chart background" else 1
        local = (x * width, y * height, layer * .0015)
        obj = motion.box(review.props, name, local, (w * width, h * height, .0014), material)
        obj.parent = root
    root.location = center
    if projected:
        root.rotation_euler.x = math.pi / 2
    return root


def projection(template):
    title = "Overhead Projector Cart"
    review = Interaction(3, title, template, 182, [
        (1, "Carry transparency"), (35, "Place on glass"), (55, "Press lamp switch"),
        (80, "Chart visible"), (102, "Adjust focus"), (142, "Point to chart"), (182, "End"),
    ], title)
    source = OFFICE / "Office Projection Drafts.blend"
    objects = actors.objects_at(source, "Overhead_Projector_Cart", review.fixed)
    screen = actors.objects_at(source, "Pull_Down_Projection_Screen", review.fixed, (0, 1.15, 1.433))
    motion.box(review.fixed, "Meeting room wall", (0, 1.19, 1.02), (1.80, .185, 2.04),
               rig.material("Meeting room wall", (.49, .49, .45)))
    bpy.data.objects.remove(objects["Blank transparency corner"], do_unlink=True)
    knob = objects["Focus adjustment knob"]
    rocker = objects["Lamp rocker switch"]
    lamp = objects["Lamp indicator"]
    lens = objects["Downward lens ring"]
    backing = objects["Light bed backing"]
    review.animate(knob, rocker, lamp, lens, backing)
    actor = review.actor("Place transparency and present", (-.018, -.513, 0), 180)
    screen_face, _ = bounds(screen["Matte projection surface"])
    paper = rig.material("Pale acetate transparency", (.67, .79, .76))
    ink = rig.material("Teal transparency ink", (.061, .267, .24))
    chart_sheet = chart(review, (0, 0, 0), (.244, .177), paper, ink)
    project_white = rig.material("Warm projected white", (.79, .89, .74))
    project_ink = rig.material("Projected teal ink", (.12, .46, .39))
    image = chart(review, (-.004, screen_face.y - .003, 1.301), (.79, .545),
                  project_white, project_ink, projected=True)
    lights = [(motion.emissive(obj, color), 1.32 if i == 0 else .34)
              for i, obj in enumerate(image.children)
              for color in [(.87, 1.0, .78) if i == 0 else (.16, .64, .52)]]
    lamp_glow = motion.emissive(lamp, (.38, .96, .53))
    lens_glow = motion.emissive(lens, (.87, 1, .82))
    bed_glow = motion.emissive(backing, (.89, 1, .86))
    bed = V((-.044, -.026, .998))
    carry = V((.061, -.396, .902))
    sheet_grip = V((.063, -.080, .002))
    switch_location = rocker.location.copy()
    switch_part = transforms([rocker])
    switch_face, _ = bounds(rocker)
    switch = V((switch_location.x, switch_face.y, switch_location.z + .002))
    knob_turn = transforms([knob])
    knob_pivot = knob.location.copy()
    knob_index = motion.box(review.props, "Focus knob witness mark", (0, 0, 0), (.004, .004, .021),
                            rig.material("Focus knob trim", (.67, .67, .56)))
    review.anchor("Transparency registration", bed)
    review.anchor("Lamp rocker press", switch)
    review.anchor("Focus control", knob_pivot)
    for frame in range(1, review.end + 1):
        sheet_position = actors.vector([(1, carry), (12, carry), (25, (.016, -.159, 1.063)),
                                        (35, bed), (182, bed)], frame)
        sheet_angle = ease([(1, 22), (12, 22), (28, 4), (35, 0), (182, 0)], frame)
        sheet_turn = rotation(sheet_angle, "X")
        key_matrix(chart_sheet, frame, sheet_position, sheet_turn)
        placement = hand(sheet_position + sheet_turn @ sheet_grip, (.08, .91, -.23), "pinch")
        switch_power = ease([(1, 0), (53, 0), (56, 1), (182, 1)], frame)
        switch_turn = rotation(-11 * switch_power, "X")
        pivot_parts(switch_part, frame, switch_location, switch_location, switch_turn)
        tap_point = switch_location + switch_turn @ (switch - switch_location)
        tap = hand(tap_point, (0, 1, -.11), "tap")
        angle = ease([(1, 0), (97, 0), (117, 66), (182, 66)], frame)
        turn = rotation(angle, "X")
        pivot_parts(knob_turn, frame, knob_pivot, knob_pivot, turn)
        key_matrix(knob_index, frame, knob_pivot + turn @ V((.015, 0, .018)), turn)
        focus = hand(knob_pivot + turn @ V((.017, -.019, .014)), (-.27, .86, .09), "pinch", roll=-24)
        transfer = hand((.229, -.182, 1.168), (.16, .89, .18), "pinch")
        point = hand((.288, .125, 1.300), (-.17, 1, .17), "tap")
        step_r = ease([(1, 0), (73, 0), (85, 1), (182, 1)], frame)
        step_l = ease([(1, 0), (84, 0), (96, 1), (182, 1)], frame)
        moved = ease([(1, 0), (73, 0), (96, 1), (182, 1)], frame)
        feet = {side: (.224 * progress, .174 * progress, .044 * math.sin(math.pi * progress))
                for side, progress in (("R", step_r), ("L", step_l))}
        shift = (.224 * moved, .180 * moved, 0)
        right = actors.hands([(1, placement), (35, placement), (50, actor.idle("R")),
                              (76, actor.idle("R")), (89, transfer), (97, focus), (118, focus),
                              (125, transfer), (143, point), (154, point), (173, actor.idle("R", shift))], frame)
        left = actors.hands([(1, actor.idle("L")), (39, actor.idle("L")), (54, tap), (59, tap),
                             (73, actor.idle("L")), (182, actor.idle("L", shift))], frame)
        lean = ease([(1, 2), (35, 10), (56, 6), (79, 2), (99, 14), (117, 14), (128, 6), (182, 1)], frame)
        nod = ease([(1, 14), (35, 28), (55, 23), (77, -8), (103, -4), (117, -4), (143, -12), (182, -6)], frame)
        actor.pose(frame, right, left, shift=shift, lean=lean, nod=nod, foot_moves=feet)
        beam = ease([(1, 0), (55, 0), (69, .68), (99, .68), (117, 1), (182, 1)], frame)
        for obj, (glow, strength) in zip(image.children, lights):
            visibility(obj, frame, beam > 0)
            motion.light_key(glow, frame, beam * strength)
        motion.light_key(lamp_glow, frame, beam)
        motion.light_key(lens_glow, frame, beam * .75)
        motion.light_key(bed_glow, frame, beam * 1.15)
        if frame in (1, 20, 30, 35):
            review.check(frame, actor, "R", placement.point, actors.PINCH, "Transparency pinch")
        if frame in (54, 56, 59):
            review.check(frame, actor, "L", tap_point, actors.INDEX, "Lamp switch")
        if frame in (97, 107, 118):
            review.check(frame, actor, "R", focus.point, actors.PINCH, "Focus knob")
    review.save((2.35, -2.89, 1.91), (0, .24, 1.00), 3.15, 103)


if __name__ == "__main__":
    actors.OUTPUT = OUTPUT
    selected = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ()
    for index, build in enumerate((phone, synth, projection), 1):
        if selected and str(index) not in selected:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(rig.RIG_FILE))
        character = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
        build(character)
