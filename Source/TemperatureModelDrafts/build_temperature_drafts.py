"""Build the temperature furniture models, paint atlas, and style thumbnails in Blender 4.2."""

import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Euler, Vector

SOURCE = Path(__file__).resolve().parent
PACKAGE = SOURCE.parent / "Furniture" / "Enterprise Edition Temperature"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE.parent / "OfficeModelDrafts"))

import build_office_drafts as drafts
from sync_furniture_meshes import game_obj


PALETTE = {
    "Enamel": ("D9C9AA", .59, 0),
    "Reflector": ("CCD0D1", .27, 0),
    "Steel guard": ("8D969B", .42, 0),
    "Rubber": ("282725", .82, 0),
    "Ceramic": ("DDD1B2", .76, 0),
    "Heating coil": ("713225", .68, 0),
    "Rotor housing": ("444B4F", .58, 0),
    "Blade finish": ("926B49", .69, 0),
    "Cast enamel": ("D1C8B5", .66, 0),
    "Dark iron": ("494747", .73, 0),
    "Valve brass": ("A1895B", .43, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "AC housing": ("CBBA9E", .60, 0),
    "AC fascia": ("5C4B40", .68, 0),
    "Dark intake": ("303435", .78, 0),
    "Utility label": ("DAD2BF", .67, 0),
    "Utility steel": ("797F81", .58, 0),
    "Convector enamel": ("DFDAD0", .62, 0),
    "Roof housing": ("A9AFB0", .65, 0),
    "Boiler casing": ("596250", .71, 0),
    "Boiler doors": ("2B2D2B", .75, 0),
    "Boiler hardware": ("ADAFAD", .52, 0),
    "Diffuser enamel": ("E1DDD2", .56, 0),
    "Exhaust housing": ("A5ADB0", .59, 0),
    "Exhaust grille": ("454D51", .69, 0),
    "Radiant enamel": ("D7C4A4", .57, 0),
    "Radiant ceramic": ("9F6549", .69, 0),
    "Radiant grille": ("8C8982", .63, 0),
    "Heat pump enclosure": ("ADB5B8", .60, 0),
    "Heat pump grille": ("40484B", .70, 0),
    "Heat pump trim": ("778186", .62, 0),
    "Beam housing": ("E4E2DA", .56, 0),
    "Beam end caps": ("AAAEB0", .63, 0),
    "Beam fin": ("8A9293", .67, 0),
    "Cast register iron": ("514E48", .72, 0),
    "Slotted register aluminum": ("B8C0C4", .42, 0),
    "Register hardware": ("8D897C", .64, 0),
    "Desk fan enamel": ("72A7A0", .57, 0),
    "Fan cage steel": ("B9C3C4", .39, 0),
    "Fan blade alloy": ("8D9494", .53, 0),
    "Tower fan shell": ("DFE3E1", .63, 0),
    "Tower fan trim": ("42494C", .66, 0),
    "Tower fan indicator": ("609B95", .54, 0),
    "Box fan shell": ("C9B99E", .59, 0),
    "Box fan grille": ("5B4A40", .66, 0),
    "Workshop fan housing": ("A4ADB0", .55, 0),
    "Workshop fan cage": ("41484A", .62, 0),
    "Pedestal fan plastic": ("ECE7D9", .57, 0),
    "Pedestal fan accent": ("86A7B5", .54, 0),
}
PAINT = {
    "Enamel": "FF0000",
    "Rotor housing": "FF0000",
    "Blade finish": "00FF00",
    "Cast enamel": "FF0000",
    "AC housing": "FF0000",
    "AC fascia": "00FF00",
    "Convector enamel": "FF0000",
    "Roof housing": "FF0000",
    "Boiler casing": "FF0000",
    "Boiler doors": "00FF00",
    "Boiler hardware": "0000FF",
    "Diffuser enamel": "FF0000",
    "Exhaust housing": "FF0000",
    "Exhaust grille": "00FF00",
    "Radiant enamel": "FF0000",
    "Heat pump enclosure": "FF0000",
    "Heat pump grille": "00FF00",
    "Heat pump trim": "0000FF",
    "Beam housing": "FF0000",
    "Beam end caps": "00FF00",
    "Beam fin": "0000FF",
    "Cast register iron": "FF0000",
    "Slotted register aluminum": "FF0000",
    "Desk fan enamel": "FF0000",
    "Fan cage steel": "00FF00",
    "Tower fan shell": "FF0000",
    "Tower fan trim": "00FF00",
    "Box fan shell": "FF0000",
    "Box fan grille": "00FF00",
    "Workshop fan housing": "FF0000",
    "Workshop fan cage": "00FF00",
    "Pedestal fan plastic": "FF0000",
    "Pedestal fan accent": "00FF00",
}


def elliptical_loft(group, name, profile, material, *, segments=24, location=(0, 0, 0),
                    rotation=(0, 0, 0), capped=True):
    rings = [
        [(rx * math.cos(i * math.tau / segments), ry * math.sin(i * math.tau / segments), z)
         for i in range(segments)]
        for rx, ry, z in profile
    ]
    obj = drafts.loft(group, name, rings, material, cap_start=capped, cap_end=capped)
    obj.location = location
    obj.rotation_euler = rotation
    for poly in obj.data.polygons:
        poly.use_smooth = len(poly.vertices) == 4
    return obj


def circle(radius, height):
    return [(radius, radius, z) for z in height]


def dish_heater(group):
    box = drafts.box
    tube = drafts.tube
    elliptical_loft(group, "Rubber base", [(.145, .121, 0), (.151, .127, .014),
                    (.149, .126, .027)], "Rubber", location=(0, .047, 0))
    elliptical_loft(group, "Enamel plinth", [(.147, .124, .026), (.145, .121, .047),
                    (.125, .102, .063)], "Enamel", location=(0, .047, 0))
    box(group, "Rocker switch", (.048, -.027, .063), (.032, .024, .017), "Rubber", .003)
    for x in (-.065, .065):
        tube(group, "Pivot yoke", [(x * 1.43, .093, .051), (x * 1.43, .085, .177),
             (x, .056, .264)], .013, "Enamel")
        elliptical_loft(group, "Pivot collar", circle(.026, (-.020, .020)), "Steel guard",
                        location=(x, .052, .265), rotation=(0, math.pi / 2, 0), segments=16)

    center = Vector((0, .035, .302))
    tilt = (math.radians(72), 0, 0)
    rotate = Euler(tilt).to_matrix()

    def face_point(x, y, z):
        return center + rotate @ Vector((x, y, z))

    shell = [(.036, .036, -.078), (.092, .092, -.059), (.157, .157, -.024),
             (.186, .186, .031), (.192, .192, .057), (.188, .188, .061)]
    elliptical_loft(group, "Pressed reflector housing", shell, "Enamel", location=center,
                    rotation=tilt, capped=False, segments=40)
    elliptical_loft(group, "Rear cover", circle(.037, (-.079, -.069)), "Enamel",
                    location=center, rotation=tilt, segments=24)
    # Move from the lip toward the center so the concave surface faces out.
    reflector = [(.187, .187, .062), (.174, .174, .055), (.137, .137, .021),
                 (.093, .093, -.004), (.048, .048, -.016), (.024, .024, -.018)]
    elliptical_loft(group, "Concave reflector", reflector, "Reflector", location=center,
                    rotation=tilt, capped=False, segments=40)
    elliptical_loft(group, "Ceramic former", [(.042, .042, -.019), (.036, .036, .038),
                    (.022, .022, .059)], "Ceramic", location=center, rotation=tilt)
    coil = [
        face_point((.045 - .014 * i / 119) * math.cos(math.tau * i / 24),
                   (.045 - .014 * i / 119) * math.sin(math.tau * i / 24),
                   -.002 + .053 * i / 119)
        for i in range(120)
    ]
    tube(group, "Heating element", coil, .0034, "Heating coil")
    for radius, front, gauge in ((.188, .063, .0039), (.153, .081, .0028), (.106, .102, .0028),
                                 (.060, .112, .0028), (.023, .115, .0028)):
        points = [face_point(radius * math.cos(i * math.tau / 40),
                            radius * math.sin(i * math.tau / 40), front) for i in range(41)]
        tube(group, "Concentric guard ring", points, gauge, "Steel guard")
    for i in range(8):
        bearing = i * math.tau / 8
        points = [face_point(radius * math.cos(bearing), radius * math.sin(bearing), depth)
                  for radius, depth in ((.023, .115), (.060, .112), (.106, .102), (.153, .081), (.188, .063))]
        tube(group, "Radial guard spoke", points, .0028, "Steel guard")


def sweep_fan(group):
    elliptical_loft(group, "Ceiling canopy", [(.095, .095, 1.929), (.125, .125, 1.949),
                    (.147, .147, 1.970), (.147, .147, 1.982)], "Rotor housing")
    elliptical_loft(group, "Downrod", circle(.039, (1.848, 1.957)), "Rotor housing", segments=16)
    elliptical_loft(group, "Low motor drum", [(.092, .092, 1.757), (.147, .147, 1.771),
                    (.168, .168, 1.795), (.168, .168, 1.821), (.144, .144, 1.850),
                    (.079, .079, 1.866)], "Rotor housing", segments=36)
    elliptical_loft(group, "Motor's lower seam", circle(.110, (1.765, 1.772)), "Dark iron", segments=32)

    silhouette = ((.113, -.040), (.240, -.078), (.480, -.112), (.692, -.099),
                  (.862, -.052), (.927, .010), (.927, .062), (.862, .105), (.704, .143),
                  (.485, .145), (.290, .109), (.113, .064))
    for index in range(3):
        angle = index * math.tau / 3
        layers = [
            [(x * math.cos(angle) - y * math.sin(angle), x * math.sin(angle) + y * math.cos(angle),
              z + .021 * y + .018 * (x - .113))
             for x, y in silhouette]
            for z in (1.784, 1.808)
        ]
        blade = drafts.loft(group, f"Swept blade {index + 1}", layers, "Blade finish")
        blade["export_part"] = "blades"
        bevel = blade.modifiers.new("Rounded blade edges", "BEVEL")
        bevel.width = .009
        bevel.segments = 2
        bevel.harden_normals = True


def column_radiator(group):
    box = drafts.box
    tube = drafts.tube
    for z in (.104, .475):
        tube(group, "Cast header", [(-.346, -.195, z), (.210, -.195, z)], .036, "Cast enamel")
        for x in (-.349, .217):
            elliptical_loft(group, "Cast end plug", circle(.038, (-.009, .009)), "Dark iron",
                            location=(x, -.195, z), rotation=(0, math.pi / 2, 0), segments=16)
    column = [(.020, .040, .071), (.031, .065, .086), (.033, .069, .113),
              (.033, .071, .159), (.032, .067, .196), (.031, .064, .411),
              (.032, .069, .457), (.032, .070, .506), (.028, .060, .538), (.017, .038, .553)]
    for index in range(7):
        x = -.314 + index * .082
        elliptical_loft(group, f"Rounded cast section {index + 1}", column, "Cast enamel",
                        location=(x, -.197, 0), segments=16)
    for x in (-.314, .178):
        box(group, "Cast foot", (x, -.191, .035), (.061, .110, .058), "Cast enamel", .010)
        box(group, "Rear wall lug", (x, -.133, .334), (.061, .036, .076), "Dark iron", .005)
    tube(group, "Feed pipe and elbow", [(.207, -.195, .104), (.249, -.195, .104), (.253, -.195, .093),
         (.253, -.195, .019)], .018, "Dark iron")
    elliptical_loft(group, "Valve union", circle(.027, (.098, .135)), "Valve brass",
                    location=(.253, -.195, 0), segments=12)
    elliptical_loft(group, "Valve handwheel", [(.018, .018, .135), (.029, .029, .143),
                    (.029, .029, .155), (.021, .021, .161)], "Dark iron",
                    location=(.253, -.195, 0), segments=16)
    box(group, "Handwheel center", (.253, -.195, .160), (.016, .013, .006), "Valve brass", .0015)
    # The stock wall anchor is offset from the center of its selection box.
    for obj in group.objects:
        obj.location.x += .076


def through_wall_ac(group):
    box = drafts.box
    box(group, "Through-wall sleeve", (.014, .005, 1.415), (.914, .384, .610), "AC housing", .022)
    box(group, "Exterior condenser casing", (-.018, .152, 1.437), (.866, .282, .577), "AC housing", .021)
    box(group, "Lower drain lip", (-.018, .164, 1.159), (.892, .248, .039), "Dark intake", .007)
    box(group, "Indoor lower step", (0, -.147, 1.202), (.914, .113, .155), "AC fascia", .009)
    box(group, "Indoor upper surround", (0, -.179, 1.451), (.963, .063, .411), "AC housing", .022)
    box(group, "Recessed discharge", (.077, -.214, 1.535), (.748, .020, .158), "Dark intake", .009)
    for i in range(5):
        box(group, "Discharge louver", (.077, -.222, 1.476 + i * .030), (.714, .017, .011),
            "AC fascia", .0015, rotation=(-.22, 0, 0))
    for x in (-.204, .057, .308):
        box(group, "Louver support", (x, -.218, 1.535), (.010, .011, .135), "Dark intake")
    box(group, "Return-air face", (.077, -.214, 1.350), (.748, .019, .150), "AC fascia", .007)
    for i in range(23):
        box(group, "Recessed intake slot", (-.251 + i * .0298, -.224, 1.352),
            (.010, .003, .104), "Dark intake", .0015)
    box(group, "Control strip", (-.373, -.215, 1.437), (.125, .023, .325), "AC fascia", .007)
    for z in (1.394, 1.502):
        elliptical_loft(group, "Rotary control", [(.035, .035, 0), (.033, .033, .010), (.027, .027, .014)],
                        "Dark intake", location=(-.372, -.216, z), rotation=(math.pi / 2, 0, 0), segments=12)
        box(group, "Knob pointer", (-.373, -.230, z + .012), (.006, .003, .022), "Utility label", .001)
    box(group, "Scale plate", (-.372, -.228, 1.338), (.069, .003, .019), "Utility label", .002)

    box(group, "Exterior condenser frame", (-.027, .278, 1.450), (.748, .019, .464), "AC fascia", .011)
    box(group, "Exterior coil recess", (-.027, .288, 1.450), (.704, .005, .417), "Dark intake", .008)
    for i in range(11):
        box(group, "Condenser guard louver", (-.027, .291, 1.267 + i * .036),
            (.682, .009, .017), "AC fascia", .0014)
    for x in (-.264, .211):
        box(group, "Exterior guard upright", (x, .295, 1.450), (.012, .006, .401), "AC fascia")
    for x in (-.447, .408):
        for j in range(5):
            box(group, "Side intake slot", (x, .181, 1.364 + j * .038), (.004, .131, .012), "Dark intake", .001)


def baseboard_convector(group):
    box = drafts.box
    box(group, "Recess beneath the skirt", (0, -.182, .097), (1.793, .110, .138), "Dark intake", .008)
    for x in (-.752, .752):
        box(group, "Inset mounting cleat", (x, -.171, .048), (.059, .088, .070), "Dark intake", .004)
    profile = (
        (1.847, -.238, -.123, .017, .119),
        (1.865, -.242, -.118, .015, .140),
        (1.865, -.240, -.118, .015, .221),
        (1.860, -.232, -.119, .016, .252),
        (1.834, -.199, -.122, .018, .277),
        (1.799, -.163, -.126, .020, .280),
    )
    drafts.loft(group, "Rolled steel cover", [drafts.ring(*section) for section in profile], "Convector enamel")
    box(group, "Recessed slot", (0, -.239, .219), (1.711, .008, .026), "Dark intake", .003,
        rotation=(.16, 0, 0))
    for i in range(21):
        box(group, "Discharge slot separator", (-.821 + i * .0821, -.244, .221),
            (.009, .007, .025), "Convector enamel", .0009)
    for x in (-.906, .906):
        box(group, "Rounded end cover", (x, -.178, .177), (.062, .123, .188), "Convector enamel", .012)
    drafts.tube(group, "Setback connection elbow", [(-.887, -.183, .106), (-.918, -.183, .103),
                (-.922, -.183, .089), (-.922, -.183, .016)], .013, "Dark iron")
    box(group, "Union nut", (-.922, -.188, .076), (.038, .038, .022), "Valve brass", .004)


def twin_fan_roof_unit(group):
    box = drafts.box
    box(group, "Packaged rooftop curb", (-.212, .218, 2.038), (1.908, 1.824, .076), "Dark intake", .015)
    box(group, "Folded rooftop cabinet", (-.212, .218, 2.299), (1.943, 1.853, .483),
        "Roof housing", .029)
    box(group, "Top fan deck", (-.212, .218, 2.553), (1.969, 1.865, .068), "Roof housing", .012)
    box(group, "Raised rear service plenum", (-.276, .738, 2.678), (1.612, .549, .225),
        "Roof housing", .018)
    box(group, "Service plenum cover", (-.276, .738, 2.800), (1.650, .570, .043),
        "Roof housing", .009)
    for x in (-.676, .280):
        y = -.166
        elliptical_loft(group, "Deep fan opening", circle(.356, (2.582, 2.597)), "Dark intake",
                        location=(x, y, 0), segments=36)
        elliptical_loft(group, "Rolled fan rim", [(.365, .365, 2.583), (.365, .365, 2.625),
                        (.351, .351, 2.626), (.344, .344, 2.607), (.344, .344, 2.587)],
                        "Dark intake", location=(x, y, 0), capped=False, segments=36)
        elliptical_loft(group, "Fan motor hub", circle(.054, (2.597, 2.627)), "Utility steel",
                        location=(x, y, 0), segments=20)
        for blade in range(6):
            angle = blade * math.tau / 6
            bx, by = x + .163 * math.cos(angle), y + .163 * math.sin(angle)
            box(group, "Fan impeller", (bx, by, 2.601), (.247, .068, .012),
                "Utility steel", .009, rotation=(0, 0, angle + .32))
        for radius in (.105, .168, .231, .292, .335):
            points = [(x + radius * math.cos(i * math.tau / 36),
                       y + radius * math.sin(i * math.tau / 36), 2.628) for i in range(37)]
            drafts.tube(group, "Concentric top safety grille", points, .0054, "Utility steel")
        for strut in range(6):
            angle = strut * math.tau / 6
            box(group, "Top grille strut", (x + .177 * math.cos(angle), y + .177 * math.sin(angle), 2.629),
                (.335, .013, .014), "Utility steel", .002, rotation=(0, 0, angle))

    box(group, "Large condenser recess", (-.413, -.708, 2.308), (1.380, .011, .332), "Dark intake", .011)
    for i in range(8):
        box(group, "Condenser bank louver", (-.413, -.715, 2.168 + i * .040),
            (1.335, .013, .017), "Utility steel", .0016, rotation=(-.26, 0, 0))
    box(group, "Front service door", (.467, -.705, 2.308), (.312, .020, .354), "Roof housing", .010)
    box(group, "Door pull", (.509, -.721, 2.328), (.072, .015, .028), "Dark intake", .004)
    box(group, "Service plate", (.473, -.721, 2.451), (.096, .007, .040), "Utility label", .002)
    for x in (-1.179, .759):
        box(group, "Side coil frame", (x, .255, 2.315), (.013, 1.525, .329), "Dark intake", .009)
        for i in range(10):
            box(group, "Vertical coil protector", (x, -.409 + i * .145, 2.315),
                (.016, .035, .292), "Utility steel", .002)
    for x in (-.775, -.275, .225):
        box(group, "Plenum service panel", (x, 1.014, 2.671), (.442, .012, .140), "Roof housing", .004)
        box(group, "Plenum door latch", (x + .131, 1.024, 2.670), (.043, .008, .021), "Dark intake", .002)


def sectional_gas_boiler(group):
    box = drafts.box
    tube = drafts.tube
    for x in (-.765, .762):
        box(group, "Cast mounting runner", (x, 0, .046), (.166, .924, .092), "Dark iron", .012)
        for y in (-.337, .337):
            box(group, "Anchor bolt", (x, y, .097), (.063, .063, .034), "Boiler hardware", .004)
    box(group, "Common cast bed", (0, 0, .131), (2.041, .978, .109), "Boiler doors", .019)
    for x, width, depth, top in ((-.522, 1.117, .933, 1.455), (.528, .935, .840, 1.225)):
        box(group, "Sectional cast jacket", (x, .013, (top + .16) / 2),
            (width, depth, top - .16), "Boiler casing", .042)
        box(group, "Folded top cover", (x, .013, top + .026),
            (width + .039, depth + .044, .079), "Boiler casing", .019)
        face = .013 - depth / 2
        box(group, "Rounded firebox door", (x, face - .013, .689),
            (width * .77, .050, .744), "Boiler doors", .069)
        box(group, "Upper inspection plate", (x, face - .018, top - .182),
            (width * .56, .031, .154), "Boiler doors", .031)
        for height in (.507, .845):
            box(group, "Door hinge", (x - width * .330, face - .026, height),
                (.078, .054, .113), "Boiler hardware", .008)
        box(group, "Firebox handle", (x + width * .262, face - .051, .696),
            (.104, .036, .043), "Boiler hardware", .009)
        for i in range(4):
            box(group, "Lower draft slot", (x + (i - 1.5) * .107, face - .006, .275),
                (.078, .022, .028), "Dark intake", .003)
        for i in range(3):
            box(group, "Cast side rib", (x + width / 2 - .009, -.249 + .237 * i, .798),
                (.034, .040, .723), "Boiler casing", .004)
    elliptical_loft(group, "Main flue collar", circle(.128, (1.470, 1.567)), "Boiler hardware",
                    location=(-.687, .197, 0), segments=20)
    tube(group, "Bent main flue", [(-.687, .197, 1.547), (-.687, .197, 1.730),
         (-.657, .197, 1.791), (-.595, .197, 1.842), (-.325, .197, 1.842)],
         .086, "Boiler hardware", bevel_resolution=1)
    elliptical_loft(group, "Flue J-joint", circle(.100, (-.039, .039)), "Dark iron",
                    location=(-.380, .197, 1.842), rotation=(0, math.pi / 2, 0), segments=20)
    tube(group, "Secondary supply riser", [(.450, .235, 1.226), (.450, .235, 1.491),
         (.415, .235, 1.537), (.158, .235, 1.537), (.100, .235, 1.478)],
         .061, "Boiler hardware", bevel_resolution=1)
    tube(group, "Side return pipe", [(.938, -.037, .310), (1.158, -.037, .310),
         (1.191, -.023, .281), (1.191, -.012, .103), (1.320, -.012, .103)],
         .047, "Boiler hardware", bevel_resolution=1)
    elliptical_loft(group, "Gas union", circle(.065, (-.029, .029)), "Valve brass",
                    location=(1.294, -.012, .103), rotation=(0, math.pi / 2, 0), segments=14)
    wall_normal = (math.pi / 2, 0, 0)
    elliptical_loft(group, "Gauge bezel", circle(.064, (0, .034)), "Boiler hardware",
                    location=(-.263, -.459, 1.273), rotation=wall_normal, segments=24)
    elliptical_loft(group, "Gauge face", circle(.047, (.031, .039)), "Utility label",
                    location=(-.263, -.459, 1.273), rotation=wall_normal, segments=20)
    tube(group, "Gauge needle", [(-.263, -.499, 1.273), (-.238, -.499, 1.294)],
         .004, "Dark intake")


def round_wall_diffuser(group):
    center = (0, -.100, 1.60)
    front = (math.pi / 2, 0, 0)
    elliptical_loft(group, "Wall mounting plate", [(.133, .133, 0), (.145, .145, .009),
                    (.145, .145, .016)], "Diffuser enamel", location=center, rotation=front, segments=36)
    elliptical_loft(group, "Recessed air passage", circle(.119, (.015, .029)), "Dark intake",
                    location=center, rotation=front, segments=36)
    elliptical_loft(group, "Curved circular rim", [(.145, .145, .015), (.146, .146, .032),
                    (.142, .142, .053), (.133, .133, .063), (.122, .122, .065), (.116, .116, .053),
                    (.116, .116, .024)], "Diffuser enamel", location=center, rotation=front,
                    segments=36, capped=False)
    for z, span in ((1.552, .205), (1.600, .229), (1.648, .205)):
        drafts.box(group, "Broad air louver", (0, -.142, z), (span, .036, .019), "Diffuser enamel", .003,
                   rotation=(-.28, 0, 0))


def hooded_server_exhaust(group):
    # The stock animated rotor sits farther back than the louver face. The steel
    # surround and grille wrap around it without replacing its mesh or animation.
    box = drafts.box
    shell = ((-.342, -.362), (.342, -.362), (.387, -.310), (.389, .191),
             (.333, .329), (.270, .368), (-.270, .368), (-.333, .329),
             (-.389, .191), (-.387, -.310))
    opening = ((-.293, -.259), (.293, -.259), (.316, -.226), (.318, .045),
               (.271, .079), (.219, .087), (-.219, .087), (-.271, .079),
               (-.318, .045), (-.316, -.226))

    def hood_depth(z):
        return .194 - max(0, z - .087) * .18

    def profile(points, depth):
        return [(x, -(depth if depth is not None else hood_depth(z)), z) for (x, z) in points]

    drafts.loft(group, "Back plate", [profile(shell, depth) for depth in (.101, .109)], "Exhaust housing")
    drafts.loft(group, "Angled hood and return lip",
                [profile(shell, .107), profile(shell, .142), profile(shell, None), profile(opening, .195),
                 profile(opening, .152)], "Exhaust housing", cap_start=False, cap_end=False)
    for z in (-.222, -.152, -.082, -.012, .057):
        box(group, "Downturned exhaust louver", (0, -.174, z), (.608, .033, .021),
            "Exhaust grille", .0025, rotation=(.28, 0, 0))
    for x in (-.319, .319):
        for z in (-.301, .193):
            elliptical_loft(group, "Service screw", circle(.013, (0, .004)), "Utility steel",
                            location=(x, -hood_depth(z), z), rotation=(math.pi / 2, 0, 0), segments=12)
    box(group, "Embossed inspection tab", (.236, -hood_depth(.153), .153), (.105, .007, .029), "Exhaust grille", .002)


def enamel_radiant_bar(group):
    box = drafts.box
    center_height = .410
    segments = 16

    def oval_frame(half_straight, rx, rz, depth):
        points = []
        for side in (1, -1):
            start = -math.pi / 2 if side == 1 else math.pi / 2
            for i in range(segments + 1):
                angle = start + math.pi * i / segments
                points.append((side * half_straight + rx * math.cos(angle), -depth,
                               center_height + rz * math.sin(angle)))
        return points

    # A pressed, capsule-shaped shell ends in a rolled return around the dark recess.
    drafts.loft(group, "Pressed enamel capsule",
                [oval_frame(.263, rx, rz, depth) for rx, rz, depth in (
                    (.112, .128, .103), (.125, .145, .118), (.125, .145, .150),
                    (.115, .133, .180), (.089, .104, .183), (.088, .103, .156),
                )], "Radiant enamel", cap_end=False)
    drafts.loft(group, "Recessed reflector face",
                [oval_frame(.260, .090, .104, depth) for depth in (.141, .157)], "Dark intake")
    box(group, "Radiant strip frame", (-.042, -.160, center_height), (.566, .012, .134),
        "Dark iron", .008)
    for z in (.390, .430):
        box(group, "Ceramic radiant bar", (-.043, -.167, z), (.551, .011, .021),
            "Radiant ceramic", .004)
    for x in (-.257, -.126, .013, .151):
        box(group, "Recessed metal guard", (x, -.176, center_height), (.012, .010, .117),
            "Radiant grille", .003)
    box(group, "Analog rating plate", (.297, -.167, .438), (.052, .011, .021),
        "Utility label", .003)
    elliptical_loft(group, "Thermostat knob", [(.025, .025, 0), (.023, .023, .013),
                    (.018, .018, .016)], "Dark iron",
                    location=(.301, -.168, .377), rotation=(math.pi / 2, 0, 0), segments=16)
    box(group, "Knob marker", (.301, -.182, .388), (.004, .004, .008), "Utility label", .001)


def side_discharge_heat_pump(group):
    box = drafts.box
    tube = drafts.tube
    for x in (-.704, .704):
        box(group, "Raised cabinet runner", (x, .506, .555), (.245, .776, .110), "Dark intake", .010)
    box(group, "Rolled casing lower lip", (0, .506, .649), (1.872, .847, .128),
        "Heat pump enclosure", .026)

    # Different corner profiles make a shallow shoulder across the top of the outdoor cabinet.
    drafts.loft(group, "Formed side-discharge cabinet", [drafts.ring(*section) for section in (
        (1.872, .079, .935, .073, .627),
        (1.896, .067, .949, .075, .693),
        (1.896, .067, .949, .075, 1.441),
        (1.842, .082, .949, .073, 1.526),
        (1.744, .129, .924, .068, 1.607),
        (1.676, .144, .913, .063, 1.620),
    )], "Heat pump enclosure")
    box(group, "External wraparound intake", (-.127, .949, 1.072), (1.435, .023, .642),
        "Dark intake", .012)
    for i in range(19):
        box(group, "Vertical intake louvers", (-.798 + i * .0745, .963, 1.072), (.025, .017, .594),
            "Heat pump grille", .002)
    box(group, "Return intake on short end", (-.943, .580, 1.073), (.018, .578, .606),
        "Dark intake", .031)
    for i in range(8):
        box(group, "Return end louver", (-.956, .354 + i * .063, 1.074), (.016, .025, .558),
            "Heat pump grille", .002)
    box(group, "Sealed service spine", (.700, .956, 1.079), (.202, .023, .625),
        "Heat pump enclosure", .014)
    box(group, "Service latch", (.711, .970, 1.104), (.093, .012, .032), "Heat pump grille", .004)
    box(group, "Service label", (.702, .970, 1.316), (.102, .011, .051), "Utility label", .003)

    # The short-end fan is part of the cabinet, like the stock stationary exterior mesh.
    fan_y, fan_z = .510, 1.074
    x_axis = (0, math.pi / 2, 0)
    fan_end = (.936, fan_y, fan_z)
    elliptical_loft(group, "Recessed end fan well", circle(.315, (0, .016)), "Dark intake",
                    location=fan_end, rotation=x_axis, segments=40)
    elliptical_loft(group, "Rolled end fan rim", [(.328, .328, .009), (.328, .328, .042),
                    (.314, .314, .043), (.307, .307, .035), (.307, .307, .012)], "Heat pump grille",
                    location=fan_end, rotation=x_axis, segments=40, capped=False)
    for i in range(5):
        angle = i * math.tau / 5
        shaft = (fan_y + .147 * math.cos(angle), fan_z + .147 * math.sin(angle))
        box(group, "Recessed side fan impeller", (.956, *shaft), (.012, .242, .072),
            "Heat pump trim", .005, rotation=(angle + .24, 0, 0))
    elliptical_loft(group, "Side fan hub", circle(.054, (.019, .037)), "Heat pump trim",
                    location=fan_end, rotation=x_axis, segments=20)
    for rad in (.092, .153, .215, .275, .303):
        ring = [(.975, fan_y + rad * math.cos(i * math.tau / 40),
                 fan_z + rad * math.sin(i * math.tau / 40)) for i in range(41)]
        tube(group, "Concentric short-end guard", ring, .0041, "Heat pump grille")
    for angle in (0, math.pi / 3, 2 * math.pi / 3):
        box(group, "Side fan guard crosspiece", (.976, fan_y, fan_z), (.009, .596, .010),
            "Heat pump grille", .002, rotation=(angle, 0, 0))

    # The stock access point sits slightly to one side on the interior face.
    box(group, "Through-wall service neck", (-.520, -.011, 1.236), (.347, .247, .367),
        "Heat pump enclosure", .026)
    box(group, "Indoor manifold cover", (-.520, -.160, 1.230), (.350, .093, .335),
        "Heat pump trim", .016)
    for x in (-.611, -.429):
        elliptical_loft(group, "Indoor pipe coupling", circle(.032, (0, .030)), "Heat pump grille",
                        location=(x, -.195, 1.181), rotation=(math.pi / 2, 0, 0), segments=16)
    box(group, "Indoor inspection label", (-.522, -.209, 1.319), (.104, .004, .032),
        "Utility label", .003)


def twin_slot_ceiling_beam(group):
    box = drafts.box
    for y in (-.708, .708):
        box(group, "Ceiling attachment plate", (0, y, 1.983), (.178, .182, .034), "Beam end caps", .005)
        box(group, "Shallow standoff", (0, y, 1.913), (.109, .127, .126), "Beam end caps", .005)
    drafts.loft(group, "Tapered diffuser beam", [drafts.ring(*section) for section in (
        (.221, -.890, .890, .036, 1.694),
        (.242, -.938, .938, .046, 1.717),
        (.247, -.956, .956, .046, 1.823),
        (.229, -.934, .934, .039, 1.875),
        (.208, -.907, .907, .035, 1.894),
    )], "Beam housing")
    for y in (-.887, .887):
        box(group, "Tapered end cap", (0, y, 1.771), (.224, .171, .124),
            "Beam end caps", .030)
    for x in (-.058, .058):
        box(group, "Twin discharge channel", (x, 0, 1.691), (.060, 1.631, .013),
            "Dark intake", .006)
        box(group, "Linear louver", (x - .004, 0, 1.686), (.013, 1.596, .010),
            "Beam fin", .002, rotation=(0, -.16, 0))
        for y in (-.530, 0, .530):
            box(group, "Louver bridge", (x, y, 1.690), (.039, .020, .017),
                "Beam end caps", .002)
    box(group, "Central divider", (0, 0, 1.684), (.027, 1.656, .018),
        "Beam housing", .003)


def register_frame(group, material, width, depth, corner, border_x, border_y):
    """Build a return lip around the slats in the stock floor opening."""
    center = .300
    half = depth / 2
    inner_width = width - 2 * border_x
    inner_half = half - border_y
    rings = (
        drafts.ring(width - .005, center - half + .002, center + half - .002, corner, .002),
        drafts.ring(width, center - half, center + half, corner, .010),
        drafts.ring(width - .006, center - half + .003, center + half - .003, corner, .015),
        drafts.ring(inner_width, center - inner_half, center + inner_half, max(.006, corner / 2), .015),
        drafts.ring(inner_width - .006, center - inner_half + .003, center + inner_half - .003,
                    max(.006, corner / 2), .005),
    )
    drafts.loft(group, "Recessed register frame", rings, material, cap_start=False, cap_end=False)
    drafts.box(group, "Air passage backing", (0, center, .0025),
               (width - .021, depth - .020, .004), "Dark intake", .003)


def cast_iron_bar_register(group):
    register_frame(group, "Cast register iron", .596, .246, .026, .037, .033)
    for i in range(11):
        x = (i - 5) * .043
        # The slats cross the narrow opening and have broad, rounded crowns in plan.
        drafts.loft(group, "Rounded transverse cast bar", [drafts.ring(*section, height) for section, height in (
            ((.023, .212, .388, .007), .006),
            ((.028, .209, .391, .009), .010),
            ((.022, .213, .387, .008), .015),
        )], "Cast register iron").location.x = x
    for x in (-.266, .266):
        for y in (.225, .375):
            elliptical_loft(group, "Inset fixing head", circle(.007, (.012, .0155)), "Register hardware",
                            location=(x, y, 0), segments=16)
            drafts.box(group, "Fixing slot", (x, y, .0155), (.010, .0018, .0014), "Dark intake", .0005)


def brushed_aluminum_slot_register(group):
    register_frame(group, "Slotted register aluminum", .594, .244, .010, .024, .020)
    for i in range(7):
        y = .300 + (i - 3) * .027
        drafts.box(group, "Straight longitudinal vane", (0, y, .011), (.548, .014, .008),
                   "Slotted register aluminum", .002)
    for x in (-.186, .186):
        drafts.box(group, "Setback vane support", (x, .300, .007), (.007, .196, .005),
                   "Slotted register aluminum", .001)
    for x in (-.280, .280):
        for y in (.224, .376):
            elliptical_loft(group, "Flush fastener", circle(.0054, (.013, .0155)), "Register hardware",
                            location=(x, y, 0), segments=12)


def stamp_register_icon(path, heating):
    """Give the two replacement thumbnails distinct heating and cooling symbols."""
    texture = bpy.data.images.load(str(path), check_existing=False)
    pixels = list(texture.pixels)
    width, height = texture.size
    cx, cy = width - 34, height - 34
    segments = []
    if heating:
        for i in range(8):
            t = math.tau * i / 8
            x, y = math.cos(t), math.sin(t)
            segments.append((9.0 * x, 9.0 * y, 14.2 * x, 14.2 * y))
        color = (1.0, .39, .16)
    else:
        for i in range(6):
            t = math.tau * i / 6
            ux, uy = math.cos(t), math.sin(t)
            segments.append((0, 0, 14.0 * ux, 14.0 * uy))
            for side in (-1, 1):
                segments.append((9.6 * ux, 9.6 * uy,
                                 7.0 * ux - side * 4.2 * uy, 7.0 * uy + side * 4.2 * ux))
        color = (.29, .67, .96)

    for py in range(cy - 16, cy + 17):
        for px in range(cx - 16, cx + 17):
            x, y = px + .5 - cx, py + .5 - cy
            alpha = max(0.0, min(1.0, 6.9 - math.hypot(x, y))) if heating else 0.0
            for ax, ay, bx, by in segments:
                dx, dy = bx - ax, by - ay
                bias = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
                distance = math.hypot(x - ax - bias * dx, y - ay - bias * dy)
                alpha = max(alpha, max(0.0, min(1.0, 1.75 - distance)))
            if alpha > 0:
                at = (py * width + px) * 4
                pixels[at:at + 4] = (*color, alpha)
    texture.pixels[:] = pixels
    texture.save()
    bpy.data.images.remove(texture)


def wire_cage_desk_fan(group):
    box = drafts.box
    tube = drafts.tube
    elliptical_loft(group, "Rubber sole", [(.113, .102, 0), (.123, .106, .008), (.120, .104, .017)],
                    "Rubber")
    elliptical_loft(group, "Flared enamel base", [(.120, .103, .014), (.114, .100, .034),
                    (.097, .080, .047), (.077, .063, .052)], "Desk fan enamel")
    box(group, "Control plate", (0, -.067, .046), (.079, .038, .013), "Dark intake", .005)
    box(group, "Mechanical speed slider", (.013, -.069, .053), (.022, .018, .011), "Fan cage steel", .003)
    elliptical_loft(group, "Tapered stem", [(.040, .038, .046), (.037, .035, .069),
                    (.026, .032, .139)], "Desk fan enamel", location=(0, .028, 0))
    box(group, "Head tilt hinge", (0, .036, .148), (.081, .059, .064), "Desk fan enamel", .012)
    box(group, "Head support arm", (0, .054, .203), (.055, .039, .107), "Desk fan enamel", .010)

    # The cage faces the room along Blender -Y. The coil and blades read through both wire rings.
    z = .225
    rim = .151
    axis = (math.pi / 2, 0, 0)
    elliptical_loft(group, "Barrel motor", [(.047, .047, -.096), (.058, .058, -.085),
                    (.060, .060, -.036), (.047, .047, -.026), (.030, .030, .008)], "Desk fan enamel",
                    location=(0, -.022, z), rotation=axis, segments=24)
    for x in (-.037, .037):
        for i in range(4):
            box(group, "Motor side vent", (x, .055 + i * .010, z + .034), (.015, .0045, .009),
                "Dark intake", .001, rotation=(0, -.47 if x > 0 else .47, 0))
    for radius, y, gauge in ((rim, -.025, .0046), (rim, .009, .0041), (.105, .017, .0029),
                             (.127, -.060, .003), (.089, -.074, .0025), (.052, -.081, .0025)):
        points = [(radius * math.cos(i * math.tau / 36), y, z + radius * math.sin(i * math.tau / 36))
                  for i in range(37)]
        tube(group, "Rolled wire hoop", points, gauge, "Fan cage steel")
    for i in range(12):
        angle = math.tau * i / 12
        for count, profile in enumerate((
            ((.035, -.086), (.052, -.081), (.089, -.074), (.127, -.060), (rim, -.025)),
            ((.058, .019), (.105, .017), (rim, .009), (rim, -.025)),
        )):
            points = [(r * math.cos(angle), y, z + r * math.sin(angle)) for r, y in profile]
            tube(group, "Front cage guard" if count == 0 else "Rear cage guard", points, .0022, "Fan cage steel")
    elliptical_loft(group, "Cage center button", [(.036, .036, .053), (.036, .036, .066),
                    (.028, .028, .071)], "Desk fan enamel", location=(0, -.022, z), rotation=axis, segments=20)

    # Export the blades flat around their native local spin axis before mounting them in the Blender scene.
    silhouette = ((.017, -.015), (.060, -.024), (.099, -.020), (.129, -.003), (.128, .019),
                  (.105, .044), (.075, .046), (.034, .025), (.017, .014))
    for i in range(3):
        theta = i * math.tau / 3
        rings = [[(x * math.cos(theta) - y * math.sin(theta), x * math.sin(theta) + y * math.cos(theta),
                   height + .13 * y) for x, y in silhouette] for height in (.002, .010)]
        blade = drafts.loft(group, "Curved desk fan blade", rings, "Fan blade alloy")
        blade["export_part"] = "rotor"
        edges = blade.modifiers.new("Rounded leading edges", "BEVEL")
        edges.width = .0035
        edges.segments = 2
    hub = elliptical_loft(group, "Rotor hub", circle(.026, (0, .020)), "Fan blade alloy", segments=20)
    hub["export_part"] = "rotor"


def slim_tower_fan(group):
    box = drafts.box
    elliptical_loft(group, "Weighted rubber base", [(.162, .145, 0), (.175, .154, .009),
                    (.174, .154, .021), (.162, .144, .040)], "Tower fan trim", segments=32)
    elliptical_loft(group, "Oval tower housing", [(.074, .063, .034), (.085, .073, .063),
                    (.088, .072, .123), (.087, .071, .900), (.079, .066, 1.033),
                    (.067, .056, 1.083), (.057, .049, 1.092)], "Tower fan shell", segments=32)
    # An inset grille leaves a continuous, readable long opening at game camera scale.
    box(group, "Vertical grille shell", (0, -.061, .560), (.125, .049, .863), "Tower fan trim", .018)
    box(group, "Cavity behind outlet", (0, -.084, .561), (.103, .012, .806), "Dark intake", .011)
    for x in (-.039, -.020, 0, .020, .039):
        box(group, "Outlet vane", (x, -.094, .563), (.0085, .010, .780),
            "Tower fan trim", .0014, rotation=(0, 0, 0))
    for z in (.196, .565, .930):
        box(group, "Outlet separator", (0, -.095, z), (.104, .010, .010), "Tower fan trim", .0013)
    for i in range(14):
        box(group, "Rear intake slot", (0, .071, .184 + i * .052), (.105, .005, .013), "Dark intake", .0029)
    elliptical_loft(group, "Recessed control panel", [(.053, .044, 1.085), (.053, .044, 1.095),
                    (.048, .041, 1.102)], "Tower fan trim", segments=24)
    box(group, "Power button", (0, -.006, 1.103), (.027, .018, .004), "Tower fan shell", .003)
    box(group, "Status indicator", (0, -.027, 1.105), (.018, .0045, .002), "Tower fan indicator", .0013)
    for x in (-.018, .018):
        box(group, "Speed button", (x, .023, 1.104), (.013, .010, .004), "Tower fan shell", .0023)

    # This motor hub remains within the opaque tower housing when its shared pivot spins.
    hub = elliptical_loft(group, "Enclosed tower motor hub", circle(.015, (0, .023)),
                          "Dark intake", segments=14)
    hub["export_part"] = "rotor"

def carry_handle_box_fan(group):
    box = drafts.box
    center = .225
    steps = 32

    def square_profile(rx, rz, y):
        points = []
        for i in range(steps):
            angle = i * math.tau / steps
            x, z = math.cos(angle), math.sin(angle)
            points.append((rx * math.copysign(abs(x) ** .39, x), y,
                           center + rz * math.copysign(abs(z) ** .39, z)))
        return points

    layers = [square_profile(rx, rz, depth) for rx, rz, depth in (
        (.142, .116, .079), (.153, .126, .063), (.154, .128, -.062), (.150, .124, -.079),
    )]
    for radius, depth in ((.112, -.088), (.106, -.076), (.106, .064)):
        layers.append([(radius * math.cos(i * math.tau / steps), depth,
                        center + radius * math.sin(i * math.tau / steps)) for i in range(steps)])
    drafts.loft(group, "Rounded square molded housing", layers, "Box fan shell", cap_end=False)
    elliptical_loft(group, "Recessed rear motor can", [(.038, .038, 0), (.043, .043, .015),
                    (.041, .041, .043)], "Box fan grille", location=(0, .058, .225),
                    rotation=(-math.pi / 2, 0, 0), segments=20)
    for z in (.144, .171, .198, .225, .252, .279, .306):
        span = 2 * math.sqrt(.108 ** 2 - (z - center) ** 2)
        box(group, "Straight grille bars", (0, -.087, z), (span, .014, .008),
            "Box fan grille", .002)
    for x in (-.045, .045):
        box(group, "Grille vertical web", (x, -.087, .225), (.008, .012, .189), "Box fan grille", .0018)
    for x in (-.102, .102):
        box(group, "Rubber foot", (x, .001, .010), (.055, .152, .020), "Rubber", .0045)
        box(group, "Straight base riser", (x, .001, .055), (.048, .134, .090), "Box fan shell", .0057)
    for x in (-.058, .058):
        box(group, "Carry handle mount", (x, -.005, .351), (.022, .042, .032), "Box fan grille", .004)
    box(group, "Molded carry handle", (0, -.005, .371), (.139, .044, .018), "Box fan grille", .005)
    box(group, "Selector plate", (.125, -.081, .130), (.032, .012, .026), "Utility label", .002)
    elliptical_loft(group, "Three-speed selector", circle(.011, (0, .011)), "Box fan grille",
                    location=(.125, -.089, .130), rotation=(math.pi / 2, 0, 0), segments=16)

    add_portable_fan_rotor(group, 4, .100, "Fan blade alloy")


def tripod_workshop_fan(group):
    box = drafts.box
    tube = drafts.tube
    center_height = .899
    axis = (math.pi / 2, 0, 0)
    for angle in (math.pi / 2, 7 * math.pi / 6, 11 * math.pi / 6):
        x, y = math.cos(angle), math.sin(angle)
        start = Vector((.019 * x, .019 * y, .308))
        end = Vector((.146 * x, .139 * y, .028))
        tube(group, "Splayed tubular tripod leg", (start, end), .0115, "Workshop fan housing",
             bevel_resolution=1)
        box(group, "Rolled foot cap", (end.x, end.y, .012), (.037, .026, .024), "Workshop fan cage",
            .0042, rotation=(0, 0, angle))
    elliptical_loft(group, "Tripod central mounting collar", circle(.038, (.270, .335)),
                    "Workshop fan cage", segments=20)
    elliptical_loft(group, "Lower tubular stand", circle(.021, (.258, .597)),
                    "Workshop fan housing", segments=20)
    elliptical_loft(group, "Telescoping stem", circle(.015, (.562, .778)),
                    "Workshop fan housing", segments=20)
    box(group, "Stem locking block", (.020, .011, .583), (.037, .045, .035),
        "Workshop fan cage", .0064)
    for x in (-.148, .148):
        sign = -1 if x < 0 else 1
        tube(group, "Tilt yoke side", [(0, .007, .756), (.101 * sign, .022, .752),
             (x, .024, .799), (x, .024, center_height)], .0115, "Workshop fan housing", bevel_resolution=1)
        elliptical_loft(group, "Tilt lock cap", circle(.021, (-.011, .011)), "Workshop fan cage",
                        location=(x, .023, center_height), rotation=(0, math.pi / 2, 0), segments=16)
    elliptical_loft(group, "Ribbed workshop motor", [(.043, .043, -.089), (.057, .057, -.081),
                    (.060, .060, -.030), (.040, .040, .004)], "Workshop fan housing",
                    location=(0, -.022, center_height), rotation=axis, segments=24)
    for dy in (.035, .055):
        elliptical_loft(group, "Motor cooling band", circle(.061, (.001, .006)), "Workshop fan cage",
                        location=(0, dy, center_height), rotation=axis, segments=24)
    for radius, y, gauge in ((.164, -.017, .0060), (.159, .017, .0045), (.116, -.053, .0033),
                             (.074, -.065, .0027), (.051, .022, .0030)):
        points = [(radius * math.cos(i * math.tau / 40), y, center_height + radius * math.sin(i * math.tau / 40))
                  for i in range(41)]
        tube(group, "Heavy rolled safety hoop", points, gauge, "Workshop fan cage")
    for i in range(14):
        angle = math.tau * i / 14
        for back, profile in enumerate((
            ((.038, -.073), (.074, -.065), (.116, -.053), (.164, -.017)),
            ((.051, .022), (.103, .021), (.159, .017), (.164, -.017)),
        )):
            points = [(r * math.cos(angle), y, center_height + r * math.sin(angle)) for r, y in profile]
            tube(group, "Rear cage strut" if back else "Front cage strut", points, .0025, "Workshop fan cage")
    elliptical_loft(group, "Workshop cage center plate", circle(.032, (.044, .061)),
                    "Workshop fan housing", location=(0, -.022, center_height), rotation=axis, segments=20)
    box(group, "Motor switch", (0, .028, .830), (.031, .027, .021), "Workshop fan cage", .004)

    add_portable_fan_rotor(group, 5, .140, "Fan blade alloy")


def home_pedestal_fan(group):
    plastic = "Pedestal fan plastic"
    accent = "Pedestal fan accent"
    center = (0, -.022, .899)
    front = (math.pi / 2, 0, 0)
    elliptical_loft(group, "Rubber ring under base", [(.149, .133, 0), (.165, .147, .004),
                    (.166, .148, .010), (.164, .146, .014)], "Rubber", segments=40)
    elliptical_loft(group, "Weighted molded plastic base", [(.163, .144, .009), (.173, .153, .015),
                    (.176, .156, .023), (.175, .155, .033), (.164, .145, .044),
                    (.123, .110, .062), (.061, .058, .076), (.045, .044, .076)], plastic, segments=40)
    elliptical_loft(group, "Raised plastic center socket", [(.044, .044, .073), (.044, .044, .087),
                    (.035, .035, .107)], accent, segments=28)
    elliptical_loft(group, "Molded column sleeve", [(.032, .032, .100), (.030, .030, .129),
                    (.025, .025, .520), (.026, .026, .541)], plastic, segments=24)
    elliptical_loft(group, "Height adjustment collar", [(.026, .026, .521), (.033, .033, .531),
                    (.033, .033, .563), (.025, .025, .571)], accent, segments=24)
    elliptical_loft(group, "Telescoping inner tube", circle(.017, (.557, .726)), "Boiler hardware", segments=24)
    drafts.box(group, "Push-button neck panel", (0, .003, .745), (.073, .081, .146), plastic, .017)
    for x in (-.022, 0, .022):
        drafts.box(group, "Speed push button", (x, -.038, .722), (.016, .012, .026), accent, .004)
    elliptical_loft(group, "Tilt joint", circle(.028, (-.033, .033)), accent,
                    location=(0, .019, .802), rotation=(0, math.pi / 2, 0), segments=24)
    elliptical_loft(group, "Rounded motor shroud", [(.030, .030, -.110), (.052, .052, -.101),
                    (.057, .057, -.075), (.053, .053, -.027), (.037, .037, .001)], plastic,
                    location=center, rotation=front, segments=32)

    def guard_point(radius, depth, angle):
        return (center[0] + radius * math.cos(angle), center[1] - depth,
                center[2] + radius * math.sin(angle))

    front_profile = ((.033, .069), (.068, .065), (.108, .054), (.142, .034), (.158, .009))
    back_profile = ((.050, -.044), (.105, -.040), (.142, -.025), (.158, .001))
    for radius, depth, gauge in ((.158, .006, .005), (.142, .034, .0025),
                                 (.108, .054, .0022), (.068, .065, .0022)):
        points = [guard_point(radius, depth, i * math.tau / 48) for i in range(49)]
        drafts.tube(group, "Round plastic safety grille rim", points, gauge, plastic)
    for i in range(16):
        angle = i * math.tau / 16
        for profile in (front_profile, back_profile):
            drafts.tube(group, "Curved grille spoke", [guard_point(r, d, angle) for r, d in profile],
                        .0024, plastic)
    elliptical_loft(group, "Round hub badge", [(.036, .036, .065), (.036, .036, .073),
                    (.029, .029, .077)], accent, location=center, rotation=front, segments=24)
    add_portable_fan_rotor(group, 3, .143, accent)


def add_portable_fan_rotor(group, blade_count, radius, material):
    shape = ((.10, -.13), (.38, -.18), (.72, -.13), (.99, -.02), (.96, .20),
             (.75, .33), (.45, .30), (.16, .13))
    for i in range(blade_count):
        theta = i * math.tau / blade_count
        c, s = math.cos(theta), math.sin(theta)
        rings = [[(radius * (x * c - y * s), radius * (x * s + y * c), height + .1 * radius * y)
                  for x, y in shape] for height in (.002, .011)]
        blade = drafts.loft(group, "Pressed curved fan blade", rings, material)
        blade["export_part"] = "rotor"
        bevel = blade.modifiers.new("Soft blade leading edge", "BEVEL")
        bevel.width = .0027
        bevel.segments = 2
    hub = elliptical_loft(group, "Rotor hub", circle(.023, (0, .020)), material, segments=20)
    hub["export_part"] = "rotor"


def mount_portable_fan_rotor(group, height):
    pivot = bpy.data.objects.new("Desk fan rotor pivot", None)
    group.objects.link(pivot)
    for obj in group.objects:
        if obj.get("export_part") == "rotor":
            obj.parent = pivot
    pivot.location = (0, -.022, height)
    pivot.rotation_euler.x = math.pi / 2


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()

    for subdir in ("Textures", "Models", "Icons"):
        (PACKAGE / subdir).mkdir(parents=True, exist_ok=True)
    drafts.write_palette(PACKAGE / "Textures/TemperaturePaint.png",
                         (PAINT.get(name, color) for name, (color, _, _) in PALETTE.items()))
    # Native Standard extra-map channels are smoothness, emission and paint mask.
    drafts.write_palette(PACKAGE / "Textures/TemperatureExtra.png", (
        "1EFF00" if name in ("Heating coil", "Tower fan indicator") else
        "970000" if name == "Reflector" else
        "1E00FF" if name in PAINT else "1E0000"
        for name in PALETTE
    ))

    styles = (
        ("Reflector Dish Heater", "Reflector_Dish_Heater", dish_heater,
         .255, (1.35, -3.4, 2.05), .61, (None,)),
        ("Three-Blade Sweep Fan", "Three_Blade_Sweep_Fan", sweep_fan,
         1.846, (1.7, -2.0, -.96), 2.22, (None, "blades")),
        ("Cast-Iron Column Radiator", "Cast_Iron_Column_Radiator", column_radiator,
         .282, (1.4, -3.1, 1.70), .84, (None,)),
        ("Stepped Through-Wall AC", "Stepped_Through_Wall_AC", through_wall_ac,
         1.417, (1.45, -3.65, 1.35), 1.35, (None,)),
        ("Low Baseboard Convector", "Low_Baseboard_Convector", baseboard_convector,
         .148, (1.4, -4.8, 1.65), 2.16, (None,)),
        ("Twin-Fan Roof Unit", "Twin_Fan_Roof_Unit", twin_fan_roof_unit,
         2.40, (3.05, -5.20, 3.75), 3.10, (None,)),
        ("Sectional Gas Boiler", "Sectional_Gas_Boiler", sectional_gas_boiler,
         .905, (2.3, -5.25, 2.45), 2.92, (None,)),
        ("Round Wall Diffuser", "Round_Wall_Diffuser", round_wall_diffuser,
         1.60, (1.30, -4.2, 1.45), .38, (None,)),
        ("Hooded Server Exhaust", "Hooded_Server_Exhaust", hooded_server_exhaust,
         .01, (1.45, -4.95, .93), 1.01, (None,)),
        ("Enamel Radiant Bar", "Enamel_Radiant_Bar", enamel_radiant_bar,
         .410, (1.40, -5.0, 1.13), .95, (None,)),
        ("Side-Discharge Heat Pump", "Side_Discharge_Heat_Pump", side_discharge_heat_pump,
         1.08, (3.70, 4.25, 2.5), 2.72, (None,)),
        ("Twin-Slot Ceiling Beam", "Twin_Slot_Ceiling_Beam", twin_slot_ceiling_beam,
         1.80, (3.75, -1.30, -3.7), 2.24, (None,)),
        ("Cast-Iron Bar Register", "Cast_Iron_Bar_Register", cast_iron_bar_register,
         .012, (1.1, -2.4, 4.6), .77, (None,)),
        ("Brushed-Aluminum Slot Register", "Brushed_Aluminum_Slot_Register", brushed_aluminum_slot_register,
         .012, (1.1, -2.4, 4.6), .77, (None,)),
        ("Wire-Cage Desk Fan", "Wire_Cage_Desk_Fan", wire_cage_desk_fan,
         .190, (1.3, -3.6, 1.45), .49, (None, "rotor")),
        ("Slim Tower Fan", "Slim_Tower_Fan", slim_tower_fan,
         .550, (1.40, -4.2, 2.03), 1.28, (None, "rotor")),
        ("Carry-Handle Box Fan", "Carry_Handle_Box_Fan", carry_handle_box_fan,
         .190, (1.65, -4.1, 1.63), .49, (None, "rotor")),
        ("Tripod Workshop Fan", "Tripod_Workshop_Fan", tripod_workshop_fan,
         .546, (1.65, -4.0, 1.49), 1.27, (None, "rotor")),
        ("Home Pedestal Fan", "Home_Pedestal_Fan", home_pedestal_fan,
         .531, (1.55, -4.0, 1.60), 1.24, (None, "rotor")),
    )
    with TemporaryDirectory(prefix="siee-temperature-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, name, model, height, view, width, parts in styles:
            scene, group = drafts.create_asset(title, name, model)
            for part in parts:
                suffix = {"blades": "_Blades", "rotor": "_Rotor"}
                filename = name if part is None else name + suffix[part]
                bottom = {"Three_Blade_Sweep_Fan": 1.757, "Three_Blade_Sweep_Fan_Blades": 1.784,
                          "Cast_Iron_Column_Radiator": .006, "Stepped_Through_Wall_AC": 1.109,
                          "Low_Baseboard_Convector": .013, "Twin_Fan_Roof_Unit": 2.0,
                          "Round_Wall_Diffuser": 1.454, "Hooded_Server_Exhaust": -.362,
                          "Enamel_Radiant_Bar": .265, "Side_Discharge_Heat_Pump": .5,
                          "Twin_Slot_Ceiling_Beam": 1.675, "Wire_Cage_Desk_Fan_Rotor": -.001,
                          "Carry_Handle_Box_Fan_Rotor": 0, "Tripod_Workshop_Fan_Rotor": -.001,
                          "Home_Pedestal_Fan_Rotor": -.001}.get(filename, 0)
                drafts.export_asset(scene, group, filename, part=part, bottom_height=bottom)
                mesh = drafts.EXPORTS / (filename + ".obj")
                (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            if "rotor" in parts:
                mount_portable_fan_rotor(group, .225 if model in (wire_cage_desk_fan, carry_handle_box_fan) else .899)
            floor_register = model in (cast_iron_bar_register, brushed_aluminum_slot_register)
            target_depth = .30 if floor_register else .40 if model is side_discharge_heat_pump else -.07
            drafts.studio(scene, (0, target_depth, height), view, width, (256, 256))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
                elif model in (sweep_fan, twin_slot_ceiling_beam) and fixture.type == "LIGHT":
                    fixture.location.z *= -.65
                    fixture.rotation_euler = (Vector((0, 0, height)) - fixture.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = str(PACKAGE / "Icons" / (name + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            if floor_register:
                stamp_register_icon(Path(scene.render.filepath), heating=model is cast_iron_bar_register)
            scene.render.filepath = "//../Furniture/Enterprise Edition Temperature/Icons/" + name + ".png"

    bpy.context.window.scene = bpy.data.scenes[styles[-1][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Temperature Furniture Drafts.blend"))


if __name__ == "__main__":
    build()
