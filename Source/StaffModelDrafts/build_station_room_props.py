"""Build the freestanding and wall-mounted station props with Blender 4.2."""

from math import pi
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube, write_paint_palettes


def rolling_parts_cart(group):
    for x in (-.256, .256):
        for y in (-.132, .132):
            box(group, "Cart frame upright", (x, y, .369), (.026, .028, .569), "Trim", .004)
            box(group, "Caster fork", (x, y, .067), (.031, .026, .062), "Steel", .003)
            disc(group, "Rubber wheel", (x, y, .034), .034, .023, "Black", angle=pi / 2, sides=20)
            disc(group, "Caster hub", (x, y - .012, .034), .014, .003, "Steel", angle=pi / 2)
    box(group, "Spare parts shelf", (0, 0, .177), (.558, .317, .035), "Body", .010)
    box(group, "Drawer lock housing", (0, 0, .430), (.574, .320, .254), "Body", .012)
    for z in (.350, .435, .519):
        box(group, "Inset drawer reveal", (0, -.162, z), (.518, .006, .076), "Black", .004)
        box(group, "Drawer front", (0, -.167, z), (.509, .011, .068), "Body", .004)
        box(group, "Recessed drawer pull", (0, -.177, z + .009), (.154, .014, .018), "Trim", .004)
    box(group, "Rubberized work tray", (0, 0, .579), (.581, .339, .035), "Trim", .008)
    box(group, "Top mat", (0, 0, .598), (.540, .300, .006), "Black", .006)
    tube(group, "Continuous push handle", [(.246, -.129, .589), (.329, -.129, .685),
         (.351, -.111, .716), (.351, .111, .716), (.329, .129, .685), (.246, .129, .589)],
         .013, "Trim", 2)
    for x, material in ((-.144, "Amber"), (.076, "Body")):
        box(group, "Stackable parts bin", (x, .032, .619), (.162, .166, .040), material, .006)
        box(group, "Inset bin bottom", (x, .032, .641), (.142, .146, .005), "Black", .004)
        for i in range(3):
            box(group, "Spare connector", (x + (i - 1) * .034, .031, .652),
                (.024, .081, .024), "Steel", .003)
    for x in (-.157, .159):
        box(group, "Lower spare hardware case", (x, .006, .231), (.185, .220, .075), "Black", .007)
        box(group, "Case label", (x, -.107, .232), (.088, .004, .024), "Paper", .001)


def security_key_cabinet(group):
    box(group, "Folded mounting back", (0, -.083, 0), (.374, .018, .459), "Body", .007)
    box(group, "Recessed door backing", (0, -.116, .009), (.339, .048, .408), "Black", .004)
    for x in (-.177, .177):
        box(group, "Steel jamb", (x, -.132, 0), (.030, .103, .461), "Body", .006)
    for z in (-.218, .218):
        box(group, "Folded top and sill", (0, -.132, z), (.382, .103, .026), "Body", .006)
    box(group, "Lock stile", (.123, -.178, 0), (.080, .021, .413), "Body", .006)
    box(group, "Inset door label", (.123, -.190, .132), (.044, .004, .062), "Paper", .002)
    for z in (.111, .128, .145):
        box(group, "Numbered key chart rule", (.123, -.193, z), (.031, .002, .002), "Ink")
    disc(group, "Fixed lock cylinder", (.127, -.195, -.044), .015, .015, "Trim", angle=pi / 2, sides=20)
    box(group, "Keyway", (.127, -.203, -.045), (.004, .002, .012), "Black", .001)
    for z in (-.116, .026, .168):
        box(group, "Key hook rail", (-.034, -.148, z), (.229, .021, .027), "Trim", .003)
        for i, x in enumerate((-.121, -.066, -.010, .043)):
            if z == .026 and i == 2:
                continue
            disc(group, "Key ring", (x, -.166, z - .023), .012, .004, "Steel", angle=pi / 2)
            box(group, "Colored key head", (x, -.168, z - .041), (.024, .010, .026),
                ("Amber", "Paper", "Body")[i % 3], .004)
            box(group, "Key blade", (x + .002, -.169, z - .067), (.011, .004, .030), "Steel", .001)
            box(group, "Cut teeth", (x + .009, -.169, z - .070), (.009, .004, .010), "Steel")


def reception_brochure_rack(group):
    box(group, "Weighted plinth", (0, .017, .028), (.438, .361, .056), "Trim", .016)
    for x in (-.195, .195):
        tube(group, "Raked side frame", [(x, .114, .052), (x, .114, .440),
             (x, .029, .932), (x, .017, 1.032)], .017, "Trim", 2)
        tube(group, "Plinth brace", [(x, -.104, .054), (x, .118, .373)], .012, "Trim", 1)
    box(group, "Header frame", (0, .020, 1.032), (.412, .047, .101), "Body", .010)
    box(group, "Inset directory header", (0, -.006, 1.032), (.315, .007, .052), "Paper", .003)
    box(group, "Header stripe", (0, -.010, 1.035), (.231, .003, .010), "Ink", .002)
    for row, (height, depth) in enumerate(((.378, .086), (.590, .054), (.802, .023))):
        box(group, "Tier backing", (0, depth, height + .066), (.375, .026, .207), "Body", .008, (-.20, 0, 0))
        box(group, "Folded literature lip", (0, depth - .071, height - .003), (.384, .023, .065), "Body", .005)
        box(group, "Tier shelf", (0, depth - .028, height - .022), (.380, .102, .025), "Body", .004)
        box(group, "Front trim strip", (0, depth - .084, height + .020), (.361, .005, .013), "Trim", .002)
        for col, x in enumerate((-.117, 0, .117)):
            cover = ("Board", "Ink", "Amber")[(row + col) % 3]
            h = .157 - .018 * ((row + 2 * col) % 3)
            box(group, "Folded brochures", (x, depth - .035, height + h * .46),
                (.101, .024, h), "Paper", .003, (-.20, 0, 0))
            box(group, "Colored brochure cover", (x, depth - .048, height + h * .46),
                (.095, .006, h - .010), cover, .002, (-.20, 0, 0))
            box(group, "Printed title stripe", (x, depth - .045, height + h * .71),
                (.064, .008, .018), "Paper", .001, (-.20, 0, 0))


PROPS = (
    ("Staff", "Rolling IT Parts Cart", rolling_parts_cart, ("6C8590", "394B51"), ("C8C9B9", "566559"), 70,
     "A castered parts cart with shallow tool drawers, a work tray, and spare hardware.",
     .99, (.85, -2.3, 1.4), None),
    ("Security", "Wall-Mounted Security Key Cabinet", security_key_cabinet, ("BDB6A2", "43494B"), ("536473", "ACB8B7"), 45,
     "A wall cabinet with numbered key rails and a fixed lock.", .63, (.60, -2.4, .84), (0, -.135, 0)),
    ("Staff", "Freestanding Reception Brochure Rack", reception_brochure_rack, ("765039", "A5926B"), ("E8E6DB", "4E5B68"), 55,
     "A narrow, three-tier floor stand with printed brochures.", 1.36, (.58, -2.6, 1.05), None),
)


def write_room_definition(area, title, asset, default, alternate, cost, description, vertices):
    wall = area == "Security"
    x, height, depth = list(zip(*vertices))
    x1, x2 = min(x) - .001, max(x) + .001
    y1, y2 = (min(height) - .001 if wall else 0), max(height) + .001
    z1, z2 = min(depth) - .001, max(depth) + .001
    boundary = f"""[
            [ {x1:.5f}; {z1:.5f} ]
            [ {x2:.5f}; {z1:.5f} ]
            [ {x2:.5f}; {z2:.5f} ]
            [ {x1:.5f}; {z2:.5f} ]
        ]"""
    placement = f"""        CustomHeight True
        WallHeight 1.45
        ValidHeights [ 1.65; 1.18 ]
        WallWidth {x2 - x1:.5f}
        PokesThroughWall False
        PunchHoleThroughWall False
        BlocksFloor False
        NavBoundary []""" if wall else f"""        CanRotate True
        Only180Rotation False
        OnXEdge False
        OnYEdge False
        NavBoundary {boundary}"""
    furniture_id = asset.replace("Wall-Mounted_", "").replace("Freestanding_", "").replace("_", "")
    (PACKAGES[area] / f"{title}.tyd").write_text(f"""Furniture
{{
    Name EE_{furniture_id}
    Base {('Painting' if wall else '"Floor Plant"')}
    Thumbnail Icons/{asset}.png
    Models
    [
        {{
            File Models/{asset}.obj
            Material EE_{area}ClutterPaint
            Position [ 0; 0; 0 ]
            Rotation [ 0; 0; 0 ]
            Scale [ 1; 1; 1 ]
        }}
    ]
    Furniture
    {{
        LocalizedName "{title}"
        ButtonDescription "{description}"
        Type "Office Room Clutter"
        Category [ Office ]
        FunctionCategory Decoration
        UnlockYear 0
        Cost {cost}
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
        ValidIndoors True
        ValidOutdoors False
        ValidOutside False
        Height1 {y1:.5f}
        Height2 {y2:.5f}
        BuildBoundary {boundary}
{placement}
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
        center [ {(x1 + x2) / 2:.6f}; {(y1 + y2) / 2:.6f}; {(z1 + z2) / 2:.6f} ]
        size [ {x2 - x1:.5f}; {y2 - y1:.5f}; {z2 - z1:.5f} ]
    }}
}}
""", encoding="utf-8")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    write_paint_palettes()
    with TemporaryDirectory(prefix="siee-station-room-props-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for area, title, model, default, alternate, cost, description, width, view, target in PROPS:
            asset, vertices = export_prop(PACKAGES[area], title, model, *default, width, view, target,
                                          bottom_height=-.231 if model is security_key_cabinet else 0)
            write_room_definition(area, title, asset, default, alternate, cost, description, vertices)
    bpy.context.window.scene = bpy.data.scenes[PROPS[0][1]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Station Room Props Drafts.blend"))


if __name__ == "__main__":
    build()
