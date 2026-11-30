"""Build the six tabletop station props and catalog assets with Blender 4.2."""

from math import hypot
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

SOURCE = Path(__file__).resolve().parent
FURNITURE = SOURCE.parent / "Furniture"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE.parent / "OfficeModelDrafts"))
import build_office_drafts as drafts
from sync_furniture_meshes import game_obj

box, disc, tube = drafts.box, drafts.disc, drafts.tube

FIXED_COLORS = {
    "Black": ("292F32", .70, 0),
    "Steel": ("A9B5B4", .35, 0),
    "Paper": ("ECE2CC", .82, 0),
    "Ink": ("788C91", .8, 0),
    "Glass": ("283E40", .32, 0),
    "Green": ("8FDAAB", .52, 0),
    "Amber": ("DB9C54", .62, 0),
    "Board": ("456A54", .75, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
}


def repair_mat(group):
    box(group, "Rubber service mat", (0, 0, .004), (.252, .164, .008), "Body", .006)
    for x in (-.112, .112):
        box(group, "Printed safe area line", (x, -.004, .0082), (.002, .134, .0004), "Trim")
    box(group, "Open drive chassis", (-.041, .012, .022), (.100, .111, .028), "Steel", .004)
    box(group, "Dark chassis recess", (-.041, .012, .0362), (.088, .098, .001), "Black")
    disc(group, "Exposed drive platter", (-.045, .002, .038), .035, .004, "Steel", sides=24)
    disc(group, "Drive hub", (-.045, .002, .041), .012, .004, "Black", sides=16)
    tube(group, "Actuator arm", [(-.014, .038, .041), (-.023, .028, .043), (-.045, .008, .043)], .004, "Trim")
    box(group, "Drive circuit board", (-.042, .054, .039), (.064, .010, .005), "Board", .001)
    box(group, "Parts tray", (.072, .007, .013), (.070, .078, .010), "Trim", .004)
    for y in (-.017, .008, .033):
        box(group, "Shallow tray pocket", (.072, y, .0182), (.055, .019, .001), "Black", .003)
        disc(group, "Screw head", (.069, y, .0205), .005, .004, "Steel", sides=8)
    tube(group, "Precision driver grip", [(.025, -.063, .017), (.069, -.063, .017)], .009, "Trim")
    tube(group, "Precision driver shaft", [(.069, -.063, .017), (.106, -.063, .017)], .0025, "Steel")


def diagnostics_dock(group):
    box(group, "Dock foot", (0, .004, .011), (.148, .116, .022), "Trim", .008)
    box(group, "Raked tester body", (-.007, .013, .080), (.116, .046, .127), "Body", .010, (-.23, 0, 0))
    box(group, "Glass display", (-.007, -.021, .110), (.092, .006, .048), "Glass", .004, (-.23, 0, 0))
    tube(group, "Diagnostic trace", [(-.042, -.026, .100), (-.025, -.025, .105), (-.013, -.023, .113),
                                     (.002, -.027, .098), (.014, -.025, .107), (.031, -.023, .113)], .0025, "Green")
    for x in (-.034, -.007, .020):
        box(group, "Diagnostic key", (x, -.030, .058), (.014, .010, .010), "Trim", .003)
    tube(group, "Looped probe lead", [(-.026, -.035, .035), (-.036, -.050, .016), (-.011, -.061, .009),
                                      (.033, -.060, .009), (.068, -.044, .010), (.078, -.016, .014),
                                      (.065, .006, .022)], .003, "Black", 2)
    tube(group, "Probe grip", [(.065, .006, .022), (.066, .041, .031)], .008, "Trim", 1)
    tube(group, "Probe tip", [(.066, .041, .031), (.066, .058, .035)], .0025, "Steel")


def radio_cradle(group):
    box(group, "Dual radio charger", (0, 0, .013), (.153, .108, .026), "Trim", .008)
    for x, height in ((-.039, .115), (.039, .095)):
        box(group, "Dock recess", (x, .007, .027), (.062, .064, .006), "Black", .006)
        box(group, "Handset body", (x, .007, .025 + height / 2), (.052, .040, height), "Body", .006)
        box(group, "Speaker face", (x, -.015, height * .71), (.037, .006, .035), "Black", .004)
        for z in (.062, .070, .078):
            box(group, "Speaker slot", (x, -.018, z), (.026, .002, .002), "Steel", .0006)
        box(group, "Channel window", (x, -.014, height + .006), (.025, .005, .012), "Glass", .002)
        box(group, "Push to talk", (x - .026, .008, .082), (.008, .020, .024), "Trim", .003)
        disc(group, "Tuning knob", (x + .012, .008, height + .029), .008, .010, "Black")
        tube(group, "Flexible whip", [(x - .013, .010, height + .024), (x - .014, .013, height + .091)],
             .0048, "Black", 1)
        disc(group, "Charge light", (x, -.039, .026), .004, .002, "Amber")


def control_pad(group):
    x, y = .091, .052
    drafts.loft(group, "Sloped console shell", [
        [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)],
        [(-x, -y, .015), (x, -y, .015), (x, y, .042), (-x, y, .042)]
    ], "Body")
    box(group, "Sloped keypad face", (0, 0, .029), (.170, .092, .005), "Trim", .004, (.254, 0, 0))
    disc(group, "Joystick boot", (-.055, .013, .037), .019, .010, "Black", angle=.254)
    tube(group, "Joystick stem", [(-.055, .013, .041), (-.060, .014, .064)], .004, "Steel")
    disc(group, "Joystick cap", (-.060, .014, .067), .011, .008, "Black", sides=16)
    disc(group, "Jog wheel", (.051, .014, .038), .022, .010, "Black", angle=.254, sides=24)
    disc(group, "Jog index mark", (.051, .022, .045), .0035, .003, "Steel", angle=.254)
    for index, x in enumerate((-.032, -.010, .012, .034)):
        box(group, "Camera select key", (x, -.028, .026), (.016, .017, .008),
            "Amber" if index == 0 else "Paper", .0025, (.254, 0, 0))


def sign_in_stand(group):
    box(group, "Weighted stand foot", (0, 0, .009), (.166, .134, .018), "Body", .008)
    box(group, "Rear riser", (0, .039, .037), (.123, .031, .059), "Body", .005)
    slope = .34
    box(group, "Sloped ledger platform", (-.007, 0, .054), (.140, .139, .012), "Body", .006, (slope, 0, 0))
    box(group, "Open ledger", (-.009, .000, .063), (.116, .111, .009), "Paper", .003, (slope, 0, 0))
    box(group, "Ledger spine", (-.009, .000, .068), (.003, .109, .003), "Ink", .001, (slope, 0, 0))
    for x in (-.037, .020):
        for y in (-.036, -.022, -.008, .006, .020):
            box(group, "Ruled signature line", (x, y, .0688 + .354 * y), (.044, .002, .0007),
                "Ink", rotation=(slope, 0, 0))
    box(group, "Ledger clip", (-.007, .045, .087), (.044, .017, .007), "Trim", .003, (slope, 0, 0))
    tube(group, "Tethered pen", [(.067, -.037, .035), (.067, .020, .056)], .0053, "Trim", 1)
    tube(group, "Coiled tether", [(.067, .019, .056), (.083, .030, .020), (.080, .054, .013),
                                  (.061, .058, .014), (.052, .052, .016)], .0021, "Black", 2)


def badge_printer(group):
    box(group, "Weighted foot", (-.034, .008, .009), (.120, .122, .018), "Trim", .008)
    box(group, "Rounded thermal printer", (-.034, .012, .054), (.125, .113, .086), "Body", .016)
    box(group, "Output slot", (-.034, -.046, .053), (.074, .013, .016), "Black", .004)
    box(group, "Printed badge", (-.034, -.061, .051), (.057, .038, .0032), "Paper", .002)
    box(group, "Badge header", (-.034, -.068, .053), (.045, .006, .0007), "Trim")
    box(group, "Indicator panel", (-.034, .008, .097), (.068, .030, .005), "Trim", .005)
    disc(group, "Ready lamp", (-.048, .007, .100), .006, .003, "Green")
    disc(group, "Advance button", (-.019, .007, .100), .008, .004, "Paper")
    box(group, "Shallow blank pass tray", (.065, .014, .009), (.064, .090, .018), "Trim", .005)
    for z in (.019, .023, .027):
        box(group, "Stacked blank badge", (.066, .012, z), (.050, .065, .005), "Paper", .003)


PROPS = (
    ("Staff", "Electronics Repair Mat", repair_mat, "365963", "ACA59B", "394B43", "C0A16E",
     "A low bench mat with an open drive and precision tools.", .320),
    ("Staff", "Diagnostics Dock", diagnostics_dock, "D1D7D9", "536A80", "42494B", "578278",
     "An upright instrument with a tilted display and a probe lead.", .231),
    ("Security", "Radio Charging Cradle", radio_cradle, "43494B", "7A8588", "59604E", "292F32",
     "Two handheld radios in a weighted desktop charger.", .261),
    ("Security", "CCTV Control Pad", control_pad, "DAD1B8", "414748", "41474B", "637F91",
     "A sloped camera controller with a joystick and jog wheel.", .231),
    ("Staff", "Visitor Sign-In Stand", sign_in_stand, "765039", "B09A6B", "C7AB7A", "E7DCC4",
     "A sloping visitor ledger with a tethered pen.", .222),
    ("Staff", "Badge Printer and Tray", badge_printer, "E8E6DB", "4E5B68", "414548", "A8705C",
     "A compact printer with an issued badge and a tray of blank passes.", .242),
)


def write_definition(package, name, asset, material, default, alternate, description, vertices):
    x = max(abs(v[0]) for v in vertices) + .001
    height = round(max(v[1] for v in vertices) + .001, 5)
    z = max(abs(v[2]) for v in vertices) + .001
    (package / f"{name}.tyd").write_text(f"""Furniture
{{
    Name EE_{asset.replace('_and_', '_And_').replace('_', '').replace('-', '')}
    Base "Table Cactus"
    Thumbnail Icons/{asset}.png
    Models
    [
        {{
            File Models/{asset}.obj
            Material {material}
            Position [ 0; 0; 0 ]
            Rotation [ 0; 0; 0 ]
            Scale [ 1; 1; 1 ]
        }}
    ]
    Furniture
    {{
        LocalizedName "{name}"
        ButtonDescription "{description}"
        Type "Desk Clutter"
        Category [ Office ]
        FunctionCategory Decoration
        UnlockYear 0
        Cost 10
        AirCleaning 0
        AuraValues [ -1; -1; -1 ]
        CapAura False
        Environment 1
        AcousticDampening 0
        Noisiness 0
        Wattage 0
        Water 0
        Gas 0
        Lighting 0
        CanAssign False
        CanRotate True
        Only180Rotation False
        SnapsTo [ OnTable; OnShelf ]
        SurfaceSnapRadius {hypot(x, z):.5f}
        Height1 0
        Height2 {height:.5f}
        BuildBoundary
        [
            [ {-x:.5f}; {-z:.5f} ]
            [ {x:.5f}; {-z:.5f} ]
            [ {x:.5f}; {z:.5f} ]
            [ {-x:.5f}; {z:.5f} ]
        ]
        ColorPrimaryEnabled True
        PrimaryColorName "Body"
        ColorPrimaryDefault "#{default[0]}"
        ColorSecondaryEnabled True
        SecondaryColorName "Trim"
        ColorSecondaryDefault "#{default[1]}"
        ColorTertiaryEnabled False
        AltStyles
        [
            {{ Color1 "#{alternate[0]}"; Color2 "#{alternate[1]}" }}
        ]
    }}
    BoxCollider
    {{
        center [ 0; {height / 2:.6f}; 0 ]
        size [ {x * 2:.5f}; {height:.5f}; {z * 2:.5f} ]
    }}
}}
""", encoding="utf-8")


PACKAGES = {area: FURNITURE / f"Enterprise Edition {area}" for area in ("Security", "Staff")}


def write_paint_palettes():
    paint_mask = {"Body": "FF0000", "Trim": "00FF00"}
    paint_order = {**FIXED_COLORS, "Body": None, "Trim": None}
    for package in PACKAGES.values():
        drafts.write_palette(package / "Textures/StationClutterPaint.png",
                             (paint_mask[name] if name in paint_mask else swatch[0]
                              for name, swatch in paint_order.items()))
        drafts.write_palette(package / "Textures/StationClutterExtra.png",
                             ("3700FF" if name in paint_mask else "1E0000" for name in paint_order))


def export_prop(package, title, model, body, trim, width, view=(.65, -1.85, 1.65), target=None,
                bottom_height=0):
    asset = title.replace(" ", "_")
    drafts.PALETTE = {**FIXED_COLORS, "Body": (body, .65, 0), "Trim": (trim, .52, 0)}
    drafts.create_palette()
    scene, group = drafts.create_asset(title, asset, model)
    drafts.export_asset(scene, group, asset, bottom_height=bottom_height)
    # Free the atlas names for the next scene while retaining this scene's own finishes.
    for name in drafts.PALETTE:
        drafts.MATERIALS[name].name = name + "." + asset
    obj = game_obj(drafts.EXPORTS / f"{asset}.obj")
    (package / "Models" / f"{asset}.obj").write_text(obj, encoding="utf-8")
    vertices = [tuple(map(float, line[2:].split())) for line in obj.splitlines() if line.startswith("v ")]
    target = target or (0, 0, max(v[1] for v in vertices) * .46)
    drafts.studio(scene, target, view, width, (192, 192))
    scene.cycles.samples = 16
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    for fixture in scene.collection.children[scene.name + " lighting"].objects:
        if fixture.type == "MESH":
            fixture.hide_render = True
    icon = f"Icons/{asset}.png"
    scene.render.filepath = str(package / icon)
    bpy.ops.render.render(write_still=True, scene=scene.name)
    scene.render.filepath = f"//../Furniture/{package.name}/{icon}"
    return asset, vertices


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    write_paint_palettes()
    with TemporaryDirectory(prefix="siee-station-clutter-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for area, title, model, body, trim, alt_body, alt_trim, description, width in PROPS:
            package = PACKAGES[area]
            asset, vertices = export_prop(package, title, model, body, trim, width)
            write_definition(package, title, asset, f"EE_{area}ClutterPaint", (body, trim),
                             (alt_body, alt_trim), description, vertices)
    bpy.context.window.scene = bpy.data.scenes[PROPS[0][1]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Station Clutter Drafts.blend"))


if __name__ == "__main__":
    build()
