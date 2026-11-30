"""Build the first office furniture review in Blender 4.2."""

import math
import struct
import sys
import zlib
from pathlib import Path

import bpy
from mathutils import Euler, Vector


SOURCE = Path(__file__).resolve().parent
REVIEW = SOURCE.parents[2] / "Resources" / "Research" / "office-model-review"
EXPORTS = SOURCE / "Exports"
RENDERS = REVIEW / ".renders"
ASSEMBLY = {
    "Tower_2000": (0.265, 0.072, 0),
    "Monitor_2000": (-0.144, 0.088, 0),
    "Keyboard_2000": (-0.114, -0.181, 0),
    "Mouse_2000": (0.175, -0.204, 0),
}
RGB_ASSEMBLY = {
    "Tower_RGB": (0.290, 0.080, 0),
    "Monitor_RGB": (-0.135, 0.092, 0),
    "Keyboard_RGB": (-0.114, -0.182, 0),
    "Mouse_RGB": (0.175, -0.204, 0),
}
POWER_OVERLAYS = {
    "Desktop_Communications_Hub": "Desktop_Communications_Hub_Light",
    "Ultrathin_Pen_Display": "Ultrathin_Pen_Display_Light",
    "Wireless_Earbuds_With_Charging_Case": "Wireless_Earbuds_With_Charging_Case_Light",
    "Illuminated_Tracing_Board": "Illuminated_Tracing_Board_Light",
    "Tilted_Pen_Display": "Tilted_Pen_Display_Light",
    "Desktop_Task_Display": "Desktop_Task_Display_Light",
    "Studio_Pen_Display": "Studio_Pen_Display_Light",
    "Wireless_Headphones_With_Charging_Cradle": "Wireless_Headphones_With_Charging_Cradle_Light",
    "Early_Terminal": "Early_Terminal_Indicator",
    "Tower_2000": "Tower_2000_Indicator",
    "Slim_Tower_2000": "Slim_Tower_2000_Indicator",
    "Black_Workstation_2000": "Black_Workstation_2000_Indicator",
    "Beige_Bay_Tower_2000": "Beige_Bay_Tower_2000_Indicator",
    "Aluminum_Tower_2000": "Aluminum_Tower_2000_Indicator",
    "Monitor_2000": "Monitor_2000_Display",
    "Flat_CRT_2000": "Flat_CRT_2000_Display",
    "Aluminum_LCD_2000": "Aluminum_LCD_2000_Display",
    "Portrait_LCD_2000": "Portrait_LCD_2000_Display",
    "Silver_Portrait_LCD_Pair_2000": "Silver_Portrait_LCD_Pair_2000_Display",
    "Computer_90s": "Computer_90s_Indicator",
    "Tower_RGB": "Tower_RGB_Lights",
    "Solid_Front_Tower_RGB": "Solid_Front_Tower_RGB_Lights",
    "Low_Cube_Tower_RGB": "Low_Cube_Tower_RGB_Lights",
    "Showcase_Tower_RGB": "Showcase_Tower_RGB_Lights",
    "Angular_Tower_RGB": "Angular_Tower_RGB_Lights",
    "Perforated_Tower_RGB": "Perforated_Tower_RGB_Lights",
    "Monitor_RGB": "Monitor_RGB_Display",
    "Curved_Ultrawide_RGB": "Curved_Ultrawide_RGB_Display",
    "Silver_Reference_RGB": "Silver_Reference_RGB_Display",
    "Hooded_Studio_RGB": "Hooded_Studio_RGB_Display",
    "Dual_Widescreens_RGB": "Dual_Widescreens_RGB_Display",
    "Stacked_Display_2030": "Stacked_Display_2030_Display",
    "Arm_Widescreen_2030": "Arm_Widescreen_2030_Display",
    "Low_Twin_Foot_Display_2030": "Low_Twin_Foot_Display_2030_Display",
    "Keyboard_RGB": "Keyboard_RGB_Light",
    "Full_Size_Mechanical_RGB": "Full_Size_Mechanical_RGB_Light",
    "Two_Piece_Split_RGB": "Two_Piece_Split_RGB_Light",
    "Compact_65_Mechanical_RGB": "Compact_65_Mechanical_RGB_Light",
    "Shortcut_Strip_Keyboard_2030": "Shortcut_Strip_Keyboard_2030_Light",
    "Left_Control_Deck_2030": "Left_Control_Deck_2030_Light",
    "Ergonomic_Keyboard_2030": "Ergonomic_Keyboard_2030_Light",
    "Mouse_RGB": "Mouse_RGB_Light",
    "Honeycomb_Mouse_RGB": "Honeycomb_Mouse_RGB_Light",
    "Aluminum_Trackpad_RGB": "Aluminum_Trackpad_RGB_Light",
    "MMO_Mouse_RGB": "MMO_Mouse_RGB_Light",
    "Low_Wedge_Mouse_2030": "Low_Wedge_Mouse_2030_Light",
    "Thumb_Trackball_2030": "Thumb_Trackball_2030_Light",
    "Round_Puck_Mouse_2030": "Round_Puck_Mouse_2030_Light",
    "Business_Notebook_1995": "Business_Notebook_1995_Light",
    "Trackball_Portable_1995": "Trackball_Portable_1995_Light",
    "Clamshell_Laptop_1995": "Clamshell_Laptop_1995_Light",
    "Widescreen_Laptop_2000": "Widescreen_Laptop_2000_Light",
    "Compact_Netbook_2000": "Compact_Netbook_2000_Light",
    "Silver_Wedge_Laptop_2000": "Silver_Wedge_Laptop_2000_Light",
    "Business_Ultrabook_RGB": "Business_Ultrabook_RGB_Light",
    "Rear_Vent_Workstation_RGB": "Rear_Vent_Workstation_RGB_Light",
    "Flat_Aluminum_Pro_RGB": "Flat_Aluminum_Pro_RGB_Light",
    "Tall_Screen_Ultrathin_2030": "Tall_Screen_Ultrathin_2030_Light",
    "Kickstand_Convertible_2030": "Kickstand_Convertible_2030_Light",
    "Low_Aluminum_Desktop_2030": "Low_Aluminum_Desktop_2030_Light",
    "Slim_Upright_2030": "Slim_Upright_2030_Light",
    "Sculpted_Workstation_2030": "Sculpted_Workstation_2030_Light",
}
SCREEN_EXPORTS = {
    "Early_Terminal": "Early_Terminal_CRT",
    "Computer_90s": "Computer_90s_CRT",
    "Business_Notebook_1995": "Laptop_LCD_1995_Panel",
    "Widescreen_Laptop_2000": "Widescreen_Laptop_2000_Panel",
    "Compact_Netbook_2000": "Compact_Netbook_2000_Panel",
    "Silver_Wedge_Laptop_2000": "Silver_Wedge_Laptop_2000_Panel",
    "Business_Ultrabook_RGB": "Business_Ultrabook_RGB_Panel",
    "Rear_Vent_Workstation_RGB": "Rear_Vent_Workstation_RGB_Panel",
    "Flat_Aluminum_Pro_RGB": "Flat_Aluminum_Pro_RGB_Panel",
    "Tall_Screen_Ultrathin_2030": "Tall_Screen_Ultrathin_2030_Panel",
    "Kickstand_Convertible_2030": "Kickstand_Convertible_2030_Panel",
    "Monitor_2000": "Monitor_2000_Panel",
    "Flat_CRT_2000": "Flat_CRT_2000_Panel",
    "Aluminum_LCD_2000": "Aluminum_LCD_2000_Panel",
    "Portrait_LCD_2000": "Portrait_LCD_2000_Panel",
    "Silver_Portrait_LCD_Pair_2000": "Silver_Portrait_LCD_Pair_2000_Panel",
    "Monitor_RGB": "Monitor_RGB_Panel",
    "Curved_Ultrawide_RGB": "Curved_Ultrawide_RGB_Panel",
    "Silver_Reference_RGB": "Silver_Reference_RGB_Panel",
    "Hooded_Studio_RGB": "Hooded_Studio_RGB_Panel",
    "Dual_Widescreens_RGB": "Dual_Widescreens_RGB_Panel",
    "Stacked_Display_2030": "Stacked_Display_2030_Panel",
    "Arm_Widescreen_2030": "Arm_Widescreen_2030_Panel",
    "Low_Twin_Foot_Display_2030": "Low_Twin_Foot_Display_2030_Panel",
}
STARTER_ACCESSORY_ICONS = (
    "Illuminated_Tracing_Board", "Padded_Studio_Headphones", "Graphing_Calculator", "Desktop_Digitizer",
    "Stacked_In_Out_Tray",
)
NINETIES_ACCESSORY_ICONS = (
    "Multiline_LCD_Phone", "Compact_Pen_Tablet", "Flip_Cover_Scientific_Calculator", "Upright_File_Sorter",
    "Wired_Headphones_On_Stand",
)
MODULAR_2000_ACCESSORY_ICONS = (
    "Call_Center_Handset", "Tilted_Pen_Display", "Programmable_Numeric_Pad", "Desktop_Task_Display",
    "Folding_Wired_Headphones",
)
RGB_ACCESSORY_ICONS = (
    "Conference_Speakerphone", "Studio_Pen_Display", "Round_Key_Desktop_Calculator", "Desktop_Kanban_Board",
    "Wireless_Headphones_With_Charging_Cradle",
)
ACCESSORY_2030_ICONS = (
    "Desktop_Communications_Hub", "Ultrathin_Pen_Display", "Thumbwheel_Calculator", "E_Paper_Task_Rail",
    "Wireless_Earbuds_With_Charging_Case",
)
ACCESSORY_ICONS = (
    *STARTER_ACCESSORY_ICONS, *NINETIES_ACCESSORY_ICONS, *MODULAR_2000_ACCESSORY_ICONS, *RGB_ACCESSORY_ICONS,
    *ACCESSORY_2030_ICONS,
)
STARTER_ACCESSORIES = (
    "Rotary_Phone", "Pushbutton_Phone", "Printing_Calculator", "Pocket_Calculator", "Wire_Inbox",
    *STARTER_ACCESSORY_ICONS,
)
STARTER_STYLES = ("Compact_All_In_One", "Upright_Desktop", "Boxy_Terminal", "Horizontal_Office_PC", "Keyboard_Wedge")
NINETIES_STYLES = ("Beige_Minitower_90s", "Graphite_Workstation_90s", "Aqua_All_In_One_90s")
LAPTOP_1995_STYLES = ("Business_Notebook_1995", "Trackball_Portable_1995", "Clamshell_Laptop_1995")
LAPTOP_1995_LID = ((0, 0.100, 0.163), math.radians(-14))
LAPTOP_2000_STYLES = ("Widescreen_Laptop_2000", "Compact_Netbook_2000", "Silver_Wedge_Laptop_2000")
LAPTOP_RGB_STYLES = ("Business_Ultrabook_RGB", "Rear_Vent_Workstation_RGB", "Flat_Aluminum_Pro_RGB")
LAPTOP_2030_STYLES = ("Tall_Screen_Ultrathin_2030", "Kickstand_Convertible_2030")
TOWER_2000_STYLES = ("Slim_Tower_2000", "Black_Workstation_2000", "Beige_Bay_Tower_2000", "Aluminum_Tower_2000")
TOWER_RGB_STYLES = (
    "Solid_Front_Tower_RGB", "Low_Cube_Tower_RGB", "Showcase_Tower_RGB", "Angular_Tower_RGB", "Perforated_Tower_RGB",
)
MONITOR_2000_STYLES = ("Flat_CRT_2000", "Aluminum_LCD_2000", "Portrait_LCD_2000", "Silver_Portrait_LCD_Pair_2000")
MONITOR_RGB_STYLES = ("Curved_Ultrawide_RGB", "Silver_Reference_RGB", "Hooded_Studio_RGB", "Dual_Widescreens_RGB")
MONITOR_2030_STYLES = ("Stacked_Display_2030", "Arm_Widescreen_2030", "Low_Twin_Foot_Display_2030")
KEYBOARD_2000_STYLES = ("Ergonomic_Keyboard_2000", "Aluminum_Keyboard_2000", "Compact_Keyboard_2000")
KEYBOARD_RGB_STYLES = ("Full_Size_Mechanical_RGB", "Two_Piece_Split_RGB", "Compact_65_Mechanical_RGB")
KEYBOARD_2030_STYLES = ("Shortcut_Strip_Keyboard_2030", "Left_Control_Deck_2030", "Ergonomic_Keyboard_2030")
MOUSE_2000_STYLES = ("Trackball_2000", "Vertical_Mouse_2000", "Oval_Mouse_2000")
MOUSE_RGB_STYLES = ("Honeycomb_Mouse_RGB", "Aluminum_Trackpad_RGB", "MMO_Mouse_RGB")
MOUSE_2030_STYLES = ("Low_Wedge_Mouse_2030", "Thumb_Trackball_2030", "Round_Puck_Mouse_2030")
TOWER_2030_STYLES = ("Low_Aluminum_Desktop_2030", "Slim_Upright_2030", "Sculpted_Workstation_2030")
NINETIES_CRT_FACE = ((-0.021, -0.065, 0.332), math.radians(-6))
NINETIES_KEYBOARD_FRAME = ((-0.021, -0.226, 0.014), math.radians(3))
PALETTE = {
    "Warm ivory": ("D2C4A3", 0.74, 0),
    "Sand plastic": ("A2997D", 0.74, 0),
    "Tobacco trim": ("67563D", 0.66, 0),
    "Dark tobacco": ("393124", 0.72, 0),
    "Tan keys": ("BAA581", 0.74, 0),
    "Muted ochre": ("C58945", 0.67, 0),
    "Showcase glass": ("8291A6", 0.19, 0),
    "Terminal green": ("AFD07B", 0.43, 0.28),
    "Graphite plastic": ("323942", 0.62, 0),
    "Charcoal metal": ("444D58", 0.56, 0),
    "Silver plastic": ("9C9EA0", 0.52, 0),
    "Light silver": ("B9C0C4", 0.5, 0),
    "Black rubber": ("202730", 0.79, 0),
    "Trackball burgundy": ("92364B", 0.28, 0),
    "Pointing stick red": ("C33837", 0.68, 0),
    "Indicator mint": ("88C7AB", 0.48, 0.2),
    "Oak laminate": ("9B6E46", 0.64, 0),
    "Oak edge": ("755130", 0.68, 0),
    "Oak face": ("AE8255", 0.63, 0),
    "Dull bronze": ("554D41", 0.57, 0),
    "Off-white laminate": ("DBDDDA", 0.6, 0),
    "Laminate edge": ("B4BBB8", 0.63, 0),
    "Bench frame": ("52626A", 0.57, 0),
    "Neutral stage": ("A7AFB1", 0.82, 0),
    "CRT phosphor": ("253C29", 0.31, 0.08),
    "90s beige": ("CBBFA5", 0.73, 0),
    "90s shadow": ("A2977E", 0.67, 0),
    "90s keys": ("D7CDB8", 0.73, 0),
    "RGB case": ("292D36", 0.62, 0),
    "RGB trim": ("464B57", 0.55, 0),
    "RGB cyan": ("59DCF3", 0.46, 0.42),
    "RGB violet": ("C687F0", 0.48, 0.42),
    "Frosted mouse plastic": ("CDDCE7", 0.27, 0),
    "Oxblood plastic": ("904434", 0.48, 0),
    "Oxblood shadow": ("603027", 0.58, 0),
    "Sage plastic": ("9EA88A", 0.61, 0),
    "Sage shadow": ("646E59", 0.63, 0),
    "Paper": ("ECE4CF", 0.87, 0),
    "Paper ink": ("5A605D", 0.78, 0),
    "Navy plastic": ("374850", 0.62, 0),
    "LCD olive": ("9DA990", 0.72, 0),
    "Wire steel": ("454B4B", 0.49, 0),
    "Drawer hardware": ("554D41", 0.57, 0),
    "Ivory dial": ("D2C4A3", 0.74, 0),
    "Fixed tobacco": ("67563D", 0.66, 0),
    "Fixed silver": ("9C9EA0", 0.52, 0),
    "Graphite detail": ("323942", 0.62, 0),
    "Charcoal key well": ("444D58", 0.56, 0),
    "Dark keyboard shell": ("323942", 0.62, 0),
    "90s dark detail": ("A2977E", 0.67, 0),
    "RGB case detail": ("292D36", 0.62, 0),
    "RGB trim detail": ("464B57", 0.55, 0),
    "Muted red control": ("904434", 0.48, 0),
    "Olive display ink": ("646E59", 0.63, 0),
    "Workstation case": ("4D4C48", 0.69, 0),
    "Workstation trim": ("3C3D3C", 0.67, 0),
    "Workstation keys": ("5C6472", 0.73, 0),
    "Aqua plastic": ("429EAA", 0.37, 0),
    "Aqua casing rim": ("286F7D", 0.54, 0),
    "Frosted ivory": ("D5E2DC", 0.67, 0),
    "CRT inner shield": ("617F80", 0.68, 0),
    "Beige drive fascia": ("D8CCB2", 0.74, 0),
    "Brushed aluminum": ("BDC3C9", 0.43, 0),
    "Perforated aluminum": ("869299", 0.51, 0),
}
PAINT_SWATCHES = {
    "Warm ivory": "FF0000",
    "Sand plastic": "C50000",
    "Tobacco trim": "00FF00",
    "Charcoal metal": "FF0000",
    "Graphite plastic": "00FF00",
    "Silver plastic": "FF0000",
    "Dark keyboard shell": "580000",
    "Off-white laminate": "FF0000",
    "Laminate edge": "D40000",
    "Bench frame": "00FF00",
    "90s beige": "FF0000",
    "90s shadow": "00FF00",
    "RGB case": "FF0000",
    "RGB trim": "00FF00",
    "Oxblood plastic": "FF0000",
    "Oxblood shadow": "AA0000",
    "Sage plastic": "FF0000",
    "Sage shadow": "A40000",
    "Oak laminate": "E30000",
    "Oak edge": "AB0000",
    "Oak face": "FF0000",
    "Dull bronze": "00FF00",
    "Navy plastic": "FF0000",
    "Wire steel": "FF0000",
    "Workstation case": "600000",
    "Workstation trim": "005600",
    "Beige drive fascia": "00FF00",
    "Brushed aluminum": "FF0000",
    "Perforated aluminum": "00FF00",
}
MATERIALS = {}


def linear(value):
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def rgb(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))


def create_palette():
    for name, (hex_color, roughness, emission) in PALETTE.items():
        color = (*map(linear, rgb(hex_color)), 1)
        material = bpy.data.materials.new(name)
        material.diffuse_color = color
        material.use_nodes = True
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = roughness
        opacity = {"Aqua plastic": 0.47, "Frosted mouse plastic": 0.60, "Showcase glass": 0.28}.get(name)
        if opacity is not None:
            shader.inputs["Alpha"].default_value = opacity
        shader.inputs["Emission Color"].default_value = color
        shader.inputs["Emission Strength"].default_value = emission
        MATERIALS[name] = material


def write_palette(path, swatches):
    """Write an 8 by 8 grid of solid swatches matching the exported UVs."""
    size = 128
    swatch_size = size // 8
    colors = [bytes.fromhex(swatch) for swatch in swatches]
    if len(colors) > 64:
        raise ValueError("The office palette holds 64 swatches.")
    colors.extend([bytes((64, 64, 64))] * (64 - len(colors)))
    data = bytearray()
    for row in range(size):
        atlas_row = 7 - row // swatch_size
        data.append(0)
        for col in range(size):
            data.extend(colors[atlas_row * 8 + col // swatch_size])
    write_rgb_png(path, size, size, data)


def write_office_palettes():
    write_palette(EXPORTS / "OfficeDraftPalette.png", (spec[0] for spec in PALETTE.values()))
    write_palette(EXPORTS / "OfficePaintPalette.png",
                  (PAINT_SWATCHES.get(name, spec[0]) for name, spec in PALETTE.items()))
    # The extra map keeps uncoded swatches fixed. Each paint swatch uses native RGB mapping.
    write_palette(EXPORTS / "OfficePaintExtra.png",
                  ("1E00FF" if name in PAINT_SWATCHES else "1E0000" for name in PALETTE))


def write_rgb_png(path, width, height, data):
    def chunk(tag, value):
        return (struct.pack(">I", len(value)) + tag + value
                + struct.pack(">I", zlib.crc32(tag + value) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(data)) + chunk(b"IEND", b""))


def create_terminal_crt(path):
    commands = (
        (25, (37, 58, 23)),
        (42, (24, 28, 48, 23)),
        (59, (42, 21, 42, 23)),
        (76, (17, 32)),
    )
    blocks = []
    for top, spans in commands:
        left = 29
        for span in spans:
            blocks.append((left, top, span, 3, PALETTE["Terminal green"][0]))
            left += span + 8
    create_screen_material(path, "Textured CRT phosphor", PALETTE["CRT phosphor"][0], blocks, height=128)


def create_screen_material(path, name, background, blocks, height=256, width=256):
    rows = [bytearray(bytes.fromhex(background) * width) for _ in range(height)]
    for left, top, span, thickness, color in blocks:
        for row in rows[top:top + thickness]:
            row[left * 3:(left + span) * 3] = bytes.fromhex(color) * span
    write_rgb_png(path, width, height, b"".join(b"\x00" + row for row in rows))

    material = bpy.data.materials.new(name)
    material.diffuse_color = (*map(linear, rgb(background)), 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.24
    shader.inputs["Emission Strength"].default_value = 0.65
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(path))
    texture.image.pack()
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Emission Color"])
    MATERIALS[material.name] = material


def create_portrait_desktop(path):
    blocks = [
        (0, 0, 192, 8, "2B292C"), (6, 3, 30, 1, "615C64"),
        (0, 8, 192, 10, "232226"), (10, 8, 49, 9, "343136"),
        (14, 12, 31, 1, "77727A"), (65, 12, 26, 1, "514D55"),
        (0, 18, 10, 173, "252426"), (21, 18, 1, 173, "262527"),
        (170, 18, 22, 173, "222123"), (170, 18, 1, 173, "2B292C"),
        (0, 191, 192, 1, "4A444A"), (0, 192, 192, 59, "272529"),
        (8, 196, 25, 1, "676169"), (41, 196, 23, 1, "514C55"),
        (0, 251, 192, 2, "1A6381"), (0, 253, 192, 3, "173C51"),
        (6, 252, 21, 1, "8BA0B1"), (150, 252, 34, 1, "7996AA"),
    ]
    code_lines = (
        (0, 26, 31, 17), (0, 20, 57, 21), (0, 29, 14, 0), (1, 35, 50, 17),
        (1, 18, 37, 36), (2, 22, 38, 13), (2, 21, 22, 40), (1, 10, 0, 0),
        (0, 4, 0, 0), (0, 0, 0, 0), (0, 34, 22, 32), (1, 28, 56, 16),
        (1, 25, 20, 0), (2, 34, 20, 32), (2, 22, 40, 16), (2, 26, 12, 27),
        (1, 23, 17, 0), (0, 4, 0, 0), (0, 0, 0, 0), (0, 21, 39, 20),
        (1, 29, 37, 35), (1, 38, 17, 10), (1, 15, 0, 0), (0, 4, 0, 0),
    )
    syntax = ("697A95", "8B8789", "6D8C75", "9D7C5E", "89758F")
    for index, (indent, *segments) in enumerate(code_lines):
        top = 25 + index * 6
        blocks.append((13, top, 4, 1, "4B4850"))
        left = 26 + indent * 7
        for token, length in enumerate(segments):
            if not length:
                continue
            color = syntax[(index + token) % len(syntax)]
            # Break the tokens into small strokes so the screen reads as text at desk scale.
            for column in range(0, length, 3):
                blocks.append((left + column, top, min(2, length - column), 1, color))
                if (column // 3 + index) % 3:
                    blocks.append((left + column, top + 1, 1, 1, color))
            left += length + 4
        if any(segments):
            blocks.append((174 + indent, 24 + index * 2, sum(segments) // 11, 1, "47464D"))
    for index, length in enumerate((55, 74, 42, 63, 33)):
        top = 207 + index * 5
        for column in range(0, length, 4):
            blocks.append((8 + column, top, 2, 1, "524F55"))
    create_screen_material(path, "Portrait code window", "1C1D1D", blocks, width=192)


def mesh_object(group, name, vertices, faces, material, location=(0, 0, 0), rotation=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(MATERIALS[material])
    obj = bpy.data.objects.new(name, mesh)
    group.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def box(group, name, position, dimensions, material, bevel=0, rotation=(0, 0, 0)):
    x, y, z = (side / 2 for side in dimensions)
    vertices = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
                (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    obj = mesh_object(group, name, vertices, faces, material, position, rotation)
    if bevel:
        edge = obj.modifiers.new("Single-segment bevel", "BEVEL")
        edge.width = bevel
        edge.segments = 1
        edge.limit_method = "ANGLE"
        edge.harden_normals = True
    return obj


def ring(width, front, back, corner, height):
    half = width / 2
    return [(-half + corner, front, height), (half - corner, front, height),
            (half, front + corner, height), (half, back - corner, height),
            (half - corner, back, height), (-half + corner, back, height),
            (-half, back - corner, height), (-half, front + corner, height)]


def loft(group, name, rings, material, cap_start=True, cap_end=True):
    count = len(rings[0])
    vertices = [point for layer in rings for point in layer]
    faces = [tuple(reversed(range(count)))] if cap_start else []
    for layer in range(len(rings) - 1):
        lower = layer * count
        upper = lower + count
        for idx in range(count):
            next_idx = (idx + 1) % count
            faces.append((lower + idx, lower + next_idx, upper + next_idx, upper + idx))
    if cap_end:
        faces.append(tuple(range(len(vertices) - count, len(vertices))))
    return mesh_object(group, name, vertices, faces, material)


def framed_box(group, name, frame, offset, dimensions, material, bevel=0):
    position, angle = frame
    rotation = Euler(angle if isinstance(angle, tuple) else (angle, 0, 0))
    center = Vector(position) + rotation.to_matrix() @ Vector(offset)
    return box(group, name, center, dimensions, material, bevel, rotation)


def key_grid(group, frame, name, rows, center_x, center_y, pitch_x, pitch_y, material, key_z, depth):
    for row_idx, row in enumerate(rows):
        for col_idx, width_in_cells in row:
            framed_box(
                group, name,
                frame,
                (center_x + col_idx * pitch_x, center_y - row_idx * pitch_y, key_z),
                (pitch_x * width_in_cells - 0.0018, pitch_y - 0.0018, depth),
                material,
            )


def tube(group, name, points, radius, material, bevel_resolution=0):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = bevel_resolution
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, position in zip(spline.points, points):
        point.co = (*position, 1)
    curve.materials.append(MATERIALS[material])
    obj = bpy.data.objects.new(name, curve)
    group.objects.link(obj)
    return obj


def cable(group, name, points):
    return tube(group, name, points, 0.0015, "Black rubber")


def marker(group, name, location, rotation=0):
    obj = bpy.data.objects.new(name, None)
    group.objects.link(obj)
    obj.empty_display_type = "ARROWS"
    obj.empty_display_size = 0.055
    obj.show_in_front = True
    obj.location = location
    obj.rotation_euler.z = rotation
    return obj


def build_terminal(group):
    loft(group, "CRT housing", [
        ring(0.405, -0.106, 0.237, 0.020, 0.034),
        ring(0.445, -0.110, 0.243, 0.022, 0.063),
        ring(0.437, -0.033, 0.222, 0.032, 0.372),
        ring(0.392, -0.009, 0.203, 0.027, 0.396),
    ], "Warm ivory")
    loft(group, "Integrated keyboard housing", [
        ring(0.398, -0.292, 0.179, 0.021, 0.000),
        ring(0.447, -0.300, 0.199, 0.024, 0.023),
        ring(0.441, -0.287, 0.188, 0.023, 0.050),
    ], "Tobacco trim")
    deck = ((0, -0.167, 0.069), math.radians(8))
    framed_box(group, "Keyboard surround", deck, (0, 0, 0), (0.413, 0.231, 0.033), "Warm ivory", 0.009)
    framed_box(group, "Recessed keyboard well", deck, (0, 0.005, 0.016), (0.374, 0.155, 0.004), "Dark tobacco", 0.003)

    body = [[(index, 1) for index in range(12)] for _ in range(3)]
    body.append([(0, 1), (1, 1), (2, 1), (5.5, 6), (9, 1), (10, 1), (11, 1)])
    key_grid(group, deck, "Terminal key", body, -0.163, 0.055, 0.0248, 0.030, "Tan keys", 0.021, 0.0045)
    key_grid(group, deck, "Control key", [[(0, 1), (1, 1)], [(0, 1), (1, 1)]],
             0.133, -0.005, 0.022, 0.030, "Muted ochre", 0.021, 0.0045)

    screen = ((0, -0.064, 0.224), math.radians(-15.5))
    framed_box(group, "Raised CRT mask", screen, (0, -0.017, 0), (0.379, 0.035, 0.287), "Tobacco trim", 0.017)
    framed_box(group, "Inset dark surround", screen, (0, -0.036, 0.003), (0.326, 0.013, 0.252), "Dark tobacco", 0.009)
    curved_crt(group, screen, 0.312, 0.234, "Textured CRT phosphor", (0.36, 0.28), -0.04)
    for index in range(4):
        box(group, "Top vent", (0.049, 0.088 + index * 0.024, 0.396),
            (0.209, 0.007, 0.002), "Sand plastic", 0.0005)
    display_panel(group, "Power light", screen, (0.167, -0.038, -0.128), (0.012, 0.004, 0.006), "Muted ochre")
    marker(group, "Desk placement origin", (0, 0, 0))


def starter_crt_surround(group, compact):
    # All starter styles keep the same live CRT and pilot light so native
    # mesh replacements only touch the paintable housing.
    screen = ((0, -0.064, 0.224), math.radians(-15.5))
    width = 0.355 if compact else 0.388
    framed_box(group, "CRT faceplate", screen, (0, -0.016, 0), (width, 0.035, 0.301),
               "Warm ivory", 0.012)
    framed_box(group, "Recessed CRT surround", screen, (0, -0.035, 0.003),
               (0.328, 0.013, 0.248), "Sand plastic", 0.008)


def starter_keyboard(group, width, material, extended=False, y=-0.218):
    frame = ((0, y, 0.019), math.radians(5))
    framed_box(group, "Detached keyboard shell", frame, (0, 0, 0), (width, 0.150, 0.026),
               material, 0.006)
    framed_box(group, "Recessed key bed", frame, (0, 0.006, 0.013), (width - 0.028, 0.108, 0.003),
               "Fixed tobacco", 0.002)
    columns = 12 if extended else 11
    rows = [[(index, 1) for index in range(columns)] for _ in range(3)]
    rows.append([(0, 1), (1, 1), (4.5, 5), (8, 1), (9, 1), (10, 1)])
    offset = -0.181 if extended else -0.124
    key_grid(group, frame, "Main key", rows, offset, 0.046, 0.0225, 0.024, "90s keys", 0.018, 0.004)
    if extended:
        key_grid(group, frame, "Numeric key", [[(0, 1), (1, 1), (2, 1)]] * 4,
                 0.115, 0.046, 0.0225, 0.024, "90s keys", 0.018, 0.004)


def build_compact_all_in_one(group):
    loft(group, "Tall compact computer shell", [
        ring(0.339, -0.111, 0.201, 0.014, 0.000),
        ring(0.369, -0.113, 0.212, 0.017, 0.023),
        ring(0.369, -0.021, 0.201, 0.022, 0.377),
        ring(0.338, -0.021, 0.182, 0.019, 0.407),
    ], "Warm ivory")
    starter_crt_surround(group, compact=True)
    box(group, "Inset plinth", (0, 0.048, 0.007), (0.309, 0.273, 0.014),
        "Tobacco trim", 0.004)
    box(group, "Floppy drive face", (0.068, -0.106, 0.063), (0.159, 0.013, 0.031),
        "Sand plastic", 0.004)
    box(group, "Floppy drive slot", (0.065, -0.114, 0.065), (0.122, 0.004, 0.006),
        "Dark tobacco", 0.001)
    box(group, "Drive eject button", (0.137, -0.115, 0.054), (0.010, 0.005, 0.006),
        "Fixed tobacco", 0.001)
    box(group, "Inset top carrying grip", (0, 0.146, 0.407), (0.113, 0.032, 0.002),
        "Tobacco trim", 0.001)
    for index in range(5):
        box(group, "Rear cooling vent", (0, 0.208 - index * 0.003, 0.284 + index * 0.017),
            (0.156, 0.004, 0.005), "Fixed tobacco", 0.001)
    starter_keyboard(group, 0.306, "Warm ivory")
    box(group, "Single-button mouse", (0.224, -0.223, 0.014), (0.061, 0.095, 0.028),
        "Warm ivory", 0.009)
    box(group, "Mouse button seam", (0.224, -0.226, 0.028), (0.043, 0.003, 0.002),
        "Fixed tobacco", 0.0005)
    cable(group, "Mouse lead", [(0.224, -0.175, 0.011), (0.219, -0.132, 0.005),
                                 (0.195, -0.106, 0.004), (0.164, -0.097, 0.006)])


def build_upright_desktop(group):
    loft(group, "Separate full-depth monitor", [
        ring(0.373, -0.099, 0.225, 0.017, 0.073),
        ring(0.382, -0.095, 0.225, 0.019, 0.092),
        ring(0.375, -0.022, 0.208, 0.021, 0.371),
        ring(0.338, -0.018, 0.191, 0.020, 0.391),
    ], "Warm ivory")
    starter_crt_surround(group, compact=False)
    box(group, "Monitor foot", (0, 0.058, 0.015), (0.264, 0.228, 0.030), "Tobacco trim", 0.009)
    box(group, "Monitor pedestal", (0, 0.062, 0.052), (0.180, 0.152, 0.056), "Warm ivory", 0.008)

    tower_x = 0.293
    box(group, "Upright metal case", (tower_x, 0.027, 0.179), (0.147, 0.360, 0.342),
        "Warm ivory", 0.008)
    box(group, "Low stabilizing plinth", (tower_x, 0.027, 0.010), (0.160, 0.340, 0.020),
        "Tobacco trim", 0.004)
    box(group, "Dark drive panel", (tower_x, -0.155, 0.262), (0.131, 0.013, 0.137),
        "Tobacco trim", 0.004)
    for height in (0.297, 0.253):
        box(group, "Full-height floppy drive", (tower_x, -0.165, height), (0.113, 0.012, 0.038),
            "Sand plastic", 0.002)
        box(group, "Floppy opening", (tower_x, -0.172, height + 0.007), (0.094, 0.004, 0.005),
            "Dark tobacco", 0.001)
        box(group, "Drive latch", (tower_x + 0.031, -0.174, height - 0.003), (0.010, 0.007, 0.018),
            "Fixed tobacco", 0.001)
    box(group, "Case power rocker", (tower_x + 0.039, -0.158, 0.168), (0.020, 0.010, 0.021),
        "Muted red control", 0.002)
    for index in range(6):
        box(group, "Lower intake vent", (tower_x - 0.049 + index * 0.019, -0.154, 0.092),
            (0.004, 0.004, 0.061), "Fixed tobacco", 0.001)
    starter_keyboard(group, 0.413, "Warm ivory", extended=True)
    cable(group, "Keyboard lead", [(0.004, -0.143, 0.017), (0.012, -0.116, 0.005),
                                    (0.038, -0.099, 0.005), (0.061, -0.060, 0.006)])


def build_boxy_terminal(group):
    loft(group, "Broad terminal cabinet", [
        ring(0.431, -0.083, 0.216, 0.021, 0.031),
        ring(0.445, -0.098, 0.239, 0.015, 0.056),
        ring(0.445, -0.029, 0.239, 0.015, 0.372),
        ring(0.416, -0.016, 0.221, 0.017, 0.402),
    ], "Warm ivory")
    box(group, "Low rubber pedestal", (0, 0.082, 0.018), (0.357, 0.257, 0.036), "Tobacco trim", 0.005)
    screen = ((0, -0.064, 0.224), math.radians(-15.5))
    framed_box(group, "Full-width dark display fascia", screen, (0, -0.010, 0),
               (0.424, 0.040, 0.314), "Tobacco trim", 0.009)
    framed_box(group, "Deep CRT mask", screen, (0, -0.033, 0.003),
               (0.342, 0.016, 0.255), "Dark tobacco", 0.009)
    box(group, "Brightness knob", (-0.185, -0.110, 0.106), (0.015, 0.012, 0.015),
        "Sand plastic", 0.004)
    for index in range(6):
        box(group, "Hood exhaust slot", (0, 0.087 + index * 0.020, 0.402),
            (0.194, 0.007, 0.0015), "Fixed tobacco", 0.0005)
    starter_keyboard(group, 0.413, "Tobacco trim", extended=True)
    box(group, "Keyboard top stripe", (0, -0.152, 0.041), (0.337, 0.011, 0.004), "Warm ivory", 0.002)
    cable(group, "Terminal keyboard lead", [(-0.090, -0.145, 0.015), (-0.103, -0.129, 0.006),
                                             (-0.118, -0.102, 0.006), (-0.125, -0.061, 0.011)])


def build_horizontal_office_pc(group):
    box(group, "Wide metal desktop chassis", (0.032, 0.063, 0.049), (0.493, 0.364, 0.068),
        "Warm ivory", 0.005)
    box(group, "Chassis lower rail", (0.032, 0.063, 0.012), (0.482, 0.357, 0.024),
        "Tobacco trim", 0.004)
    box(group, "Dual-drive fascia", (-0.047, -0.119, 0.051), (0.295, 0.012, 0.051),
        "Tobacco trim", 0.003)
    for drive_x in (-0.120, 0.026):
        box(group, "Floppy drive surround", (drive_x, -0.127, 0.051), (0.126, 0.008, 0.041),
            "Sand plastic", 0.003)
        box(group, "Floppy drive slot", (drive_x, -0.133, 0.061), (0.105, 0.004, 0.006),
            "Dark tobacco", 0.001)
        box(group, "Floppy drive latch", (drive_x + 0.037, -0.137, 0.048), (0.012, 0.008, 0.023),
            "Fixed tobacco", 0.001)
    box(group, "Recessed front vent panel", (0.164, -0.120, 0.050), (0.094, 0.009, 0.044),
        "Sand plastic", 0.003)
    for index in range(5):
        box(group, "Horizontal chassis vent grille", (0.132 + index * 0.015, -0.126, 0.050),
            (0.005, 0.003, 0.030), "Fixed tobacco", 0.0005)
    box(group, "Front reset button", (0.240, -0.122, 0.051), (0.014, 0.008, 0.013),
        "Muted red control", 0.002)

    box(group, "Monitor swivel plate", (0, 0.083, 0.091), (0.241, 0.187, 0.017),
        "Tobacco trim", 0.005)
    loft(group, "Low monitor enclosure", [
        ring(0.362, -0.087, 0.210, 0.015, 0.096),
        ring(0.379, -0.089, 0.222, 0.016, 0.112),
        ring(0.379, -0.030, 0.207, 0.015, 0.352),
        ring(0.348, -0.020, 0.188, 0.015, 0.368),
    ], "Warm ivory")
    starter_crt_surround(group, compact=False)
    starter_keyboard(group, 0.413, "Warm ivory", extended=True, y=-0.237)
    cable(group, "Keyboard lead", [(0.172, -0.163, 0.017), (0.177, -0.144, 0.005),
                                    (0.181, -0.118, 0.007)])


def build_keyboard_wedge(group):
    loft(group, "Keyboard computer lower shell", [
        ring(0.411, -0.296, -0.089, 0.013, 0.000),
        ring(0.437, -0.305, -0.083, 0.014, 0.015),
    ], "Tobacco trim")
    loft(group, "Sloping integrated keyboard cabinet", [
        ring(0.437, -0.305, -0.083, 0.014, 0.015),
        [(x, y, 0.024 + (y + 0.299) * 0.23) for x, y, _ in ring(0.430, -0.299, -0.084, 0.012, 0)],
    ], "Warm ivory")
    deck = ((0, -0.211, 0.0455), math.radians(13))
    framed_box(group, "Recessed keyboard well", deck, (0, 0, 0), (0.367, 0.108, 0.005),
               "Dark tobacco", 0.003)
    rows = [[(index, 1) for index in range(14)] for _ in range(3)]
    rows.append([(0, 1), (1, 1), (2, 1), (6, 6), (10, 1), (11, 1), (12, 1), (13, 1)])
    key_grid(group, deck, "Integrated keyboard key", rows, -0.164, 0.033, 0.025, 0.022,
             "Tan keys", 0.005, 0.005)
    framed_box(group, "Power badge", deck, (-0.177, 0.067, 0.001), (0.034, 0.012, 0.0035),
               "Muted ochre", 0.001)
    for index in range(5):
        framed_box(group, "Deck cooling slot", deck, (0.121, 0.060 + index * 0.0062, 0.001),
                   (0.106, 0.003, 0.002), "Fixed tobacco", 0.0005)

    box(group, "Monitor foot", (0, 0.080, 0.024), (0.275, 0.229, 0.048), "Tobacco trim", 0.009)
    box(group, "Monitor neck", (0, 0.084, 0.066), (0.196, 0.147, 0.039), "Warm ivory", 0.007)
    loft(group, "Separate tapered CRT monitor", [
        ring(0.353, -0.100, 0.221, 0.021, 0.082),
        ring(0.363, -0.096, 0.226, 0.019, 0.099),
        ring(0.347, -0.024, 0.196, 0.023, 0.362),
        ring(0.301, -0.011, 0.170, 0.021, 0.383),
    ], "Warm ivory")
    starter_crt_surround(group, compact=True)

    drive_x = 0.274
    box(group, "External floppy drive", (drive_x, 0.030, 0.042), (0.151, 0.204, 0.075),
        "Warm ivory", 0.006)
    box(group, "Floppy drive base", (drive_x, 0.030, 0.005), (0.145, 0.194, 0.010),
        "Tobacco trim", 0.002)
    box(group, "Dark floppy drive face", (drive_x, -0.072, 0.042), (0.141, 0.013, 0.059),
        "Tobacco trim", 0.002)
    box(group, "Floppy slot", (drive_x, -0.081, 0.052), (0.111, 0.004, 0.008),
        "Dark tobacco", 0.001)
    box(group, "Floppy drive latch", (drive_x + 0.041, -0.083, 0.036), (0.021, 0.006, 0.023),
        "Sand plastic", 0.002)
    cable(group, "Floppy ribbon cable", [(0.273, 0.134, 0.018), (0.241, 0.168, 0.006),
                                         (0.170, 0.143, 0.006), (0.192, -0.077, 0.016)])


def curved_crt(group, frame, width, height, material, reflection_curvature, reflection_pitch=0, face_bulge=0.009):
    columns, rows = 11, 9
    vertices, faces, coordinates, normals = [], [], [], []
    horizontal, vertical = reflection_curvature
    for row in range(rows):
        v = row / (rows - 1)
        z = 2 * v - 1
        for col in range(columns):
            u = col / (columns - 1)
            x = 2 * u - 1
            corner = (x * z) ** 4
            bulge = face_bulge * (1 - 0.50 * x * x - 0.50 * z * z)
            vertices.append((width / 2 * x * (1 - 0.035 * corner), -0.0445 - bulge,
                             0.003 + height / 2 * z * (1 - 0.055 * corner)))
            coordinates.append((u, v))
            # Give the shallow mesh the specular response of thicker CRT glass.
            # The face can stay inside its bezel while moving highlights track across it.
            normal = Vector((horizontal * x, -1, vertical * z + reflection_pitch))
            normals.append(normal.normalized())
            if row < rows - 1 and col < columns - 1:
                start = row * columns + col
                faces.append((start, start + 1, start + columns + 1, start + columns))
    position, angle = frame
    rotation = Euler((angle, 0, 0)).to_matrix()
    glass = mesh_object(group, "Curved CRT glass", [rotation @ Vector(point) for point in vertices],
                        faces, material, position)
    glass["export_part"] = "screen"
    uv = glass.data.uv_layers.new(name="CRT screen")
    for face in glass.data.polygons:
        face.use_smooth = True
        for loop in face.loop_indices:
            uv.data[loop].uv = coordinates[glass.data.loops[loop].vertex_index]
    # Split Blender's normal fans before setting the same authored normal on
    # every corner at a vertex. This keeps the highlight continuous in the OBJ.
    glass.data.edges.foreach_set("use_edge_sharp", [True] * len(glass.data.edges))
    glass.data.normals_split_custom_set_from_vertices([rotation @ normal for normal in normals])


def display_panel(group, name, frame, offset, size, material):
    overlay = framed_box(group, name, frame, offset, size, material)
    overlay["export_part"] = "powered"


def flat_screen(group, frame, depth, width, height, material, center_z=0, part="screen"):
    position, angle = frame
    rotation = angle if isinstance(angle, tuple) else (angle, 0, 0)
    left, right = -width / 2, width / 2
    bottom, top = center_z - height / 2, center_z + height / 2
    panel = mesh_object(group, "LCD panel",
                        [(left, depth, bottom), (right, depth, bottom),
                         (right, depth, top), (left, depth, top)],
                        [(0, 1, 2, 3)], material, position, rotation)
    panel["export_part"] = part
    uv = panel.data.uv_layers.new(name="LCD screen")
    for loop, coordinate in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop.uv = coordinate


def build_tower(group):
    box(group, "Chassis", (0, 0.005, 0.188), (0.185, 0.350, 0.354), "Charcoal metal", 0.007)
    loft(group, "Rounded front fascia", [
        ring(0.166, -0.181, -0.153, 0.009, 0.017),
        ring(0.184, -0.197, -0.152, 0.009, 0.029),
        ring(0.184, -0.204, -0.149, 0.009, 0.308),
        ring(0.170, -0.187, -0.146, 0.008, 0.363),
    ], "Graphite plastic")
    box(group, "Optical drive surround", (0, -0.199, 0.271), (0.138, 0.014, 0.127), "Black rubber", 0.003)
    for index, height in enumerate((0.315, 0.284, 0.252)):
        box(group, "Drive bay", (0, -0.208, height), (0.124, 0.006, 0.025),
            "Fixed silver" if index == 0 else "Graphite plastic", 0.001)
    box(group, "Optical tray seam", (-0.006, -0.212, 0.318), (0.092, 0.001, 0.0023), "Black rubber")
    box(group, "Power button", (0.044, -0.206, 0.186), (0.020, 0.010, 0.019), "Light silver", 0.003)
    indicator = box(group, "Indicator", (-0.011, -0.207, 0.187), (0.018, 0.003, 0.005), "Indicator mint", 0.001)
    indicator["export_part"] = "powered"
    for index in range(6):
        box(group, "Intake slot", (0, -0.204, 0.055 + index * 0.014),
            (0.104 - index * 0.005, 0.004, 0.0043), "Black rubber")
    for x in (-0.058, 0.058):
        for y in (-0.114, 0.117):
            box(group, "Rubber foot", (x, y, 0.006), (0.034, 0.038, 0.012), "Black rubber", 0.0018)
    for index in range(4):
        box(group, "Side vent", (0.093, 0.076, 0.084 + index * 0.014),
            (0.003, 0.106, 0.005), "Graphite detail")
    marker(group, "Tower floor or desk origin", (0, 0, 0))


def build_slim_tower(group):
    box(group, "Slim silver chassis", (0, 0.037, 0.147), (0.106, 0.271, 0.270),
        "Silver plastic", 0.009)
    box(group, "Low stabilizing foot", (0, 0.039, 0.008), (0.112, 0.254, 0.016),
        "Graphite plastic", 0.005)
    loft(group, "Shallow dark faceplate", [
        ring(0.085, -0.118, -0.087, 0.008, 0.024),
        ring(0.104, -0.126, -0.086, 0.009, 0.041),
        ring(0.104, -0.126, -0.086, 0.009, 0.253),
        ring(0.087, -0.115, -0.087, 0.007, 0.272),
    ], "Graphite plastic")
    box(group, "Recessed vertical optical bezel", (-0.019, -0.127, 0.196), (0.039, 0.008, 0.107),
        "Black rubber", 0.003)
    box(group, "Slim optical tray", (-0.019, -0.132, 0.196), (0.031, 0.003, 0.093),
        "Silver plastic", 0.002)
    box(group, "Vertical tray seam", (-0.026, -0.134, 0.201), (0.0025, 0.001, 0.073),
        "Graphite detail")
    box(group, "Flush power button", (0.025, -0.130, 0.218), (0.016, 0.007, 0.016),
        "Fixed silver", 0.003)
    display_panel(group, "Slim tower status lamp", ((0, 0, 0), 0), (0.025, -0.131, 0.196),
                  (0.009, 0.003, 0.003), "Indicator mint")
    box(group, "Lower intake insert", (0, -0.127, 0.090), (0.081, 0.005, 0.076), "Silver plastic", 0.004)
    for index in range(5):
        box(group, "Lower face grille slot", (0, -0.130, 0.062 + index * 0.013),
            (0.064, 0.002, 0.004), "Black rubber", 0.0008)
    for index in range(5):
        box(group, "Rear cooling slot", (0.053, 0.111, 0.095 + index * 0.025),
            (0.002, 0.068, 0.004), "Graphite detail")


def build_black_workstation(group):
    # Offset the wide case within the shared tower mount to clear the mouse.
    x = 0.059
    box(group, "Wide matte black chassis", (x, 0.016, 0.232), (0.217, 0.378, 0.422), "RGB case", 0.010)
    loft(group, "Squared workstation front", [
        ring(0.199, -0.186, -0.157, 0.012, 0.025),
        ring(0.222, -0.195, -0.154, 0.013, 0.047),
        ring(0.222, -0.195, -0.154, 0.013, 0.409),
        ring(0.197, -0.184, -0.156, 0.011, 0.443),
    ], "RGB trim").location.x = x
    for y in (-0.119, 0.136):
        box(group, "Wide rubber foot", (x, y, 0.011), (0.217, 0.058, 0.022), "Black rubber", 0.004)
    box(group, "Recessed optical bay stack", (x, -0.196, 0.345), (0.183, 0.012, 0.119),
        "Black rubber", 0.004)
    for height in (0.378, 0.346, 0.314):
        box(group, "Wide drive-bay plate", (x, -0.204, height), (0.164, 0.006, 0.026),
            "RGB case", 0.002)
    box(group, "Optical tray seam", (x - 0.010, -0.208, 0.381), (0.132, 0.002, 0.003), "Graphite detail")
    box(group, "Eject switch", (x + 0.068, -0.208, 0.373), (0.013, 0.003, 0.005), "Fixed silver", 0.001)
    box(group, "Round power switch mount", (x + 0.060, -0.199, 0.261), (0.029, 0.009, 0.029),
        "RGB case", 0.006)
    display_panel(group, "Workstation status lamp", ((0, 0, 0), 0), (x + 0.019, -0.199, 0.260),
                  (0.014, 0.003, 0.004), "Indicator mint")
    box(group, "Lower intake well", (x, -0.197, 0.135), (0.176, 0.009, 0.184), "Black rubber", 0.006)
    for index in range(9):
        box(group, "Wide horizontal vent louver", (x, -0.203, 0.063 + index * 0.018),
            (0.157, 0.004, 0.007), "RGB trim", 0.001)
    box(group, "Inset side plate", (x + 0.108, 0.057, 0.230), (0.004, 0.233, 0.337), "RGB case", 0.004)
    for index in range(5):
        box(group, "Side exhaust vent", (x + 0.111, 0.099, 0.099 + index * 0.016),
            (0.003, 0.129, 0.006), "Graphite detail")


def build_beige_bay_tower(group):
    x = 0.047
    box(group, "Deep folded steel chassis", (x, 0.016, 0.203), (0.202, 0.374, 0.374), "90s beige", 0.008)
    loft(group, "Beige drive fascia", [
        ring(0.179, -0.183, -0.145, 0.018, 0.018),
        ring(0.202, -0.202, -0.145, 0.012, 0.044),
        ring(0.202, -0.202, -0.145, 0.012, 0.360),
        ring(0.183, -0.184, -0.145, 0.012, 0.393),
    ], "Beige drive fascia").location.x = x
    for y in (-0.118, 0.133):
        box(group, "Case foot", (x, y, 0.009), (0.164, 0.045, 0.018), "Black rubber", 0.003)

    box(group, "Exposed drive bay recess", (x, -0.203, 0.300), (0.166, 0.009, 0.130),
        "Dark tobacco", 0.003)
    for height in (0.346, 0.307):
        box(group, "Exposed optical drive", (x, -0.209, height), (0.155, 0.005, 0.027), "90s keys", 0.0015)
        box(group, "Optical tray seam", (x - 0.010, -0.212, height + 0.003),
            (0.112, 0.002, 0.003), "Dark tobacco")
        box(group, "Eject switch", (x + 0.061, -0.212, height - 0.006),
            (0.012, 0.002, 0.005), "90s shadow", 0.001)
    box(group, "Floppy drive face", (x, -0.209, 0.265), (0.155, 0.005, 0.024), "Beige drive fascia", 0.002)
    box(group, "Diskette slot", (x - 0.009, -0.212, 0.267), (0.091, 0.002, 0.005), "Dark tobacco", 0.001)
    box(group, "Diskette eject button", (x + 0.051, -0.213, 0.261),
        (0.016, 0.002, 0.009), "90s shadow", 0.001)

    box(group, "Dark lower intake", (x, -0.204, 0.083), (0.146, 0.006, 0.081), "90s dark detail", 0.009)
    for index in range(7):
        box(group, "Upright intake rib", (x - 0.057 + index * 0.019, -0.208, 0.083),
            (0.008, 0.003, 0.061), "Beige drive fascia", 0.002)
    box(group, "Raised power switch", (x, -0.204, 0.182), (0.030, 0.012, 0.027), "90s keys", 0.006)
    display_panel(group, "Beige tower status lamp", ((0, 0, 0), 0), (x + 0.041, -0.205, 0.183),
                  (0.011, 0.003, 0.004), "Indicator mint")
    for index in range(5):
        box(group, "Side vent stamping", (x + 0.101, 0.076, 0.067 + index * 0.020),
            (0.002, 0.104, 0.005), "90s dark detail")


def build_aluminum_tower(group):
    x = 0.055
    box(group, "Brushed aluminum enclosure", (x, 0.018, 0.210), (0.205, 0.367, 0.350),
        "Brushed aluminum", 0.009)
    box(group, "Inset perforated face", (x, -0.168, 0.208), (0.185, 0.011, 0.322),
        "Perforated aluminum", 0.004)
    for y in (-0.137, 0.150):
        for side in (-1, 1):
            post_x = x + side * 0.086
            box(group, "Carry handle upright", (post_x, y, 0.400), (0.027, 0.040, 0.067),
                "Brushed aluminum", 0.006)
            box(group, "Raised chassis foot", (post_x, y, 0.027), (0.023, 0.041, 0.037),
                "Brushed aluminum", 0.005)
        box(group, "Rounded carry handle", (x, y, 0.435), (0.214, 0.040, 0.017),
            "Brushed aluminum", 0.007)
        box(group, "Low aluminum runner", (x, y, 0.009), (0.213, 0.046, 0.018),
            "Brushed aluminum", 0.005)

    vertices, perforations = [], []
    for row in range(11):
        for column in range(8):
            hole_x = x + (column - 3.6 + 0.22 * (row % 2)) * 0.019
            hole_z = 0.070 + row * 0.018
            start = len(vertices)
            for point in range(6):
                angle = point * math.tau / 6
                vertices.append((hole_x + math.cos(angle) * 0.0043, -0.1745, hole_z + math.sin(angle) * 0.0043))
            perforations.append(tuple(range(start, start + 6)))
    mesh_object(group, "Staggered face perforations", vertices, perforations, "Graphite detail")

    box(group, "Inset optical strip", (x, -0.176, 0.335), (0.158, 0.009, 0.024),
        "Brushed aluminum", 0.004)
    box(group, "Optical tray edge", (x, -0.181, 0.335), (0.119, 0.002, 0.003), "Graphite detail")
    box(group, "Front port strip", (x + 0.026, -0.175, 0.297), (0.084, 0.006, 0.019),
        "Brushed aluminum", 0.003)
    for offset in (0.017, 0.044):
        box(group, "Front port opening", (x + offset, -0.179, 0.297), (0.017, 0.002, 0.008),
            "Black rubber", 0.001)
    box(group, "Recessed power button", (x - 0.048, -0.175, 0.295), (0.020, 0.004, 0.018),
        "Fixed silver", 0.004)
    display_panel(group, "Aluminum tower status lamp", ((0, 0, 0), 0), (x - 0.072, -0.175, 0.295),
                  (0.006, 0.002, 0.004), "Indicator mint")
    box(group, "Inset side access panel", (x + 0.103, 0.021, 0.209),
        (0.003, 0.295, 0.291), "Brushed aluminum", 0.004)
    box(group, "Side panel latch", (x + 0.105, 0.134, 0.327),
        (0.004, 0.041, 0.012), "Perforated aluminum", 0.003)


def build_monitor(group):
    box(group, "Low stand", (0, 0.005, 0.014), (0.260, 0.181, 0.028), "Graphite plastic", 0.013)
    box(group, "Support column", (0, 0.047, 0.122), (0.073, 0.055, 0.208), "Fixed silver", 0.007)
    display = ((0, 0, 0.324), math.radians(-5))
    framed_box(group, "Rear display housing", display, (0, 0.030, 0), (0.4968, 0.035, 0.3576), "Graphite detail", 0.010)
    framed_box(group, "Thick silver bezel", display, (0, 0.001, 0), (0.522, 0.038, 0.3744), "Silver plastic", 0.008)
    framed_box(group, "Black inset", display, (0, -0.020, 0), (0.456, 0.007, 0.3396), "Black rubber", 0.004)
    flat_screen(group, display, -0.024, 0.4356, 0.3267, "2000 desktop image")
    for idx in range(4):
        framed_box(group, "Display button", display, (0.144 + idx * 0.020, -0.022, -0.174),
                   (0.010, 0.004, 0.004), "Graphite detail", 0.0005)
    display_panel(group, "Display power light", display, (0.123, -0.021, -0.174),
                  (0.007, 0.002, 0.005), "Indicator mint")
    marker(group, "Monitor base origin", (0, 0, 0))


def build_flat_crt_monitor(group):
    box(group, "Low swivel base", (0, 0.058, 0.025), (0.310, 0.243, 0.050), "90s shadow", 0.021)
    box(group, "Swivel pivot", (0, 0.068, 0.065), (0.205, 0.172, 0.047), "90s dark detail", 0.011)
    loft(group, "Tapered tube housing", [
        ring(0.397, -0.026, 0.203, 0.031, 0.078),
        ring(0.488, -0.048, 0.246, 0.031, 0.116),
        ring(0.482, -0.039, 0.248, 0.035, 0.341),
        ring(0.404, -0.019, 0.185, 0.025, 0.446),
    ], "90s beige")
    display = ((0, -0.033, 0.273), math.radians(-3))
    framed_box(group, "Squared CRT bezel", display, (0, 0, 0), (0.506, 0.052, 0.386), "90s beige", 0.013)
    framed_box(group, "Recessed tube mask", display, (0, -0.029, 0.013),
               (0.450, 0.019, 0.335), "90s dark detail", 0.011)
    glass_frame = ((0, -0.0323, 0.283), display[1])
    curved_crt(group, glass_frame, 0.426, 0.3195, "2000 desktop image", (0.21, 0.19), -0.02,
               face_bulge=0.0025)
    for index in range(6):
        box(group, "Top cooling slot", (0.026 * (index - 2.5), 0.087, 0.447),
            (0.012, 0.076, 0.002), "90s dark detail", 0.001)
    for index in range(3):
        framed_box(group, "CRT adjustment button", display, (0.132 + 0.020 * index, -0.027, -0.168),
                   (0.012, 0.006, 0.006), "90s shadow", 0.001)
    display_panel(group, "CRT power light", display, (0.197, -0.028, -0.168),
                  (0.007, 0.004, 0.006), "Indicator mint")


def build_aluminum_monitor(group):
    x = -0.015
    support_outline = [(-0.080, 0), (0.112, 0), (0.118, 0.013), (0.065, 0.164),
                       (0.049, 0.174), (0.039, 0.156), (0.084, 0.016), (-0.083, 0.013)]
    count = len(support_outline)
    sides = [(index, (index + 1) % count, (index + 1) % count + count, index + count)
             for index in range(count)]
    mesh_object(group, "Angled aluminum foot",
                [(x + side, y, z) for side in (-0.086, 0.086) for y, z in support_outline],
                [tuple(reversed(range(count))), tuple(range(count, 2 * count)), *sides], "Perforated aluminum")
    display = ((x, -0.012, 0.283), math.radians(-6))
    framed_box(group, "Aluminum display back", display, (0, 0.021, 0),
               (0.527, 0.040, 0.330), "Brushed aluminum", 0.011)
    framed_box(group, "Narrow aluminum bezel", display, (0, -0.004, 0),
               (0.537, 0.025, 0.342), "Brushed aluminum", 0.006)
    framed_box(group, "Black panel gasket", display, (0, -0.017, 0.004),
               (0.506, 0.004, 0.318), "Black rubber", 0.003)
    flat_screen(group, display, -0.020, 0.500, 0.3125, "2000 desktop image", center_z=0.004)
    framed_box(group, "Side power switch", display, (-0.267, 0, -0.138),
               (0.005, 0.012, 0.016), "Graphite detail", 0.001)
    display_panel(group, "White standby light", display, (-0.241, -0.017, -0.163),
                  (0.008, 0.003, 0.004), "Light silver")


def build_portrait_monitor(group):
    loft(group, "Weighted swivel base", [
        ring(0.234, -0.064, 0.094, 0.026, 0),
        ring(0.252, -0.076, 0.105, 0.028, 0.010),
        ring(0.226, -0.065, 0.094, 0.024, 0.023),
    ], "Graphite plastic")
    box(group, "Height-adjustable pedestal", (0, 0.064, 0.156), (0.060, 0.054, 0.271),
        "Perforated aluminum", 0.007, (math.radians(-7), 0, 0))
    box(group, "Square pivot block", (0, 0.049, 0.312), (0.102, 0.083, 0.093), "Graphite detail", 0.009)
    display = ((0, -0.009, 0.331), math.radians(-5))
    framed_box(group, "Tapered rear cover", display, (0, 0.026, 0),
               (0.338, 0.051, 0.439), "Charcoal metal", 0.014)
    framed_box(group, "Graphite portrait frame", display, (0, -0.003, 0),
               (0.367, 0.034, 0.470), "Charcoal metal", 0.008)
    framed_box(group, "Recessed portrait gasket", display, (0, -0.021, 0.003),
               (0.325, 0.008, 0.430), "Black rubber", 0.004)
    flat_screen(group, display, -0.026, 0.315, 0.420, "Portrait code window", center_z=0.003)
    for index in range(3):
        framed_box(group, "Side bezel key", display, (-0.172, -0.021, -0.150 + 0.020 * index),
                   (0.006, 0.004, 0.010), "Graphite detail", 0.001)
    display_panel(group, "Portrait power light", display, (-0.169, -0.022, -0.211),
                  (0.006, 0.004, 0.005), "Indicator mint")


def create_portrait_build_queue(path):
    blocks = [
        (0, 0, 192, 12, "35445A"), (7, 4, 59, 3, "A7B6C2"),
        (0, 12, 192, 16, "343A43"), (8, 17, 33, 4, "8494A2"), (50, 17, 32, 4, "667685"),
        (7, 37, 178, 27, "2B3641"), (14, 43, 54, 3, "A2ABB3"), (14, 51, 154, 5, "48535E"),
        (14, 51, 100, 5, "6B9C88"), (7, 72, 178, 16, "37414D"),
        (14, 78, 54, 3, "A2ABB3"), (137, 78, 37, 3, "8494A2"),
        (7, 197, 178, 48, "202630"), (14, 203, 39, 3, "8D9BA7"),
        (0, 250, 192, 6, "3E5970"),
    ]
    for index, (width, status) in enumerate(((74, "729E88"), (56, "729E88"), (85, "A8996C"),
                                              (61, "647C8E"), (69, "647C8E"), (51, "647C8E"))):
        top = 89 + index * 17
        blocks.extend(((7, top, 178, 16, "303943" if index % 2 else "29323D"),
                       (14, top + 5, width, 3, "9BA8B5"), (139, top + 5, 32, 5, status)))
    for index, width in enumerate((113, 130, 87, 105, 73)):
        blocks.append((14, 213 + index * 5, width, 1, "687279"))
    create_screen_material(path, "Portrait build queue", "242C37", blocks, width=192, height=256)


def build_silver_portrait_pair(group):
    main_x = .061
    main = ((main_x, .113, .338), math.radians(-5))
    box(group, "Silver LCD rounded stand foot", (main_x, .144, .012),
        (.208, .135, .024), "Graphite plastic", .013)
    box(group, "Silver LCD stand neck", (main_x, .169, .115),
        (.059, .048, .205), "Fixed silver", .007)
    framed_box(group, "Silver LCD rear enclosure", main, (0, .029, 0),
               (.408, .035, .311), "Graphite detail", .012)
    framed_box(group, "Thick silver 4:3 frame", main, (0, 0, 0),
               (.430, .037, .334), "Silver plastic", .008)
    framed_box(group, "Silver LCD dark panel recess", main, (0, -.020, 0),
               (.392, .007, .295), "Black rubber", .004)
    flat_screen(group, main, -.024, .376, .282, "2000 desktop image")
    for index in range(3):
        framed_box(group, "Silver LCD control", main, (.133 + .018 * index, -.022, -.157),
                   (.009, .005, .004), "Graphite detail", .001)
    display_panel(group, "Silver LCD pilot light", main, (.111, -.023, -.157),
                  (.006, .002, .004), "Indicator mint")

    portrait_x = -.282
    portrait = ((portrait_x, .126, .294), (math.radians(-4), 0, math.radians(9)))
    box(group, "Portrait oval-edged swivel foot", (portrait_x, .155, .011),
        (.150, .127, .022), "RGB trim detail", .016)
    box(group, "Portrait pivot stand", (portrait_x, .174, .138), (.038, .034, .237),
        "RGB trim detail", .005)
    framed_box(group, "Portrait rear hinge block", portrait, (0, .048, -.011),
               (.067, .041, .060), "Graphite detail", .006)
    framed_box(group, "Portrait rear enclosure", portrait, (0, .025, 0),
               (.211, .038, .283), "Graphite detail", .008)
    framed_box(group, "Graphite portrait frame", portrait, (0, 0, 0),
               (.223, .029, .302), "RGB trim detail", .005)
    framed_box(group, "Portrait dark panel gasket", portrait, (0, -.015, .003),
               (.205, .005, .275), "Black rubber", .002)
    flat_screen(group, portrait, -.018, .195, .260, "Portrait build queue", .003)
    flat_screen(group, portrait, -.020, .195, .260, "Portrait build queue", .003, part="upper_screen")
    display_panel(group, "Portrait LCD pilot light", portrait, (.081, -.016, -.141),
                  (.005, .0028, .004), "Indicator mint")


def full_size_keycaps(group, frame, material, key_z, depth, row_pitch):
    functions = [(0, 1)] + [(index + 0.35 * (1 + index // 4), 1) for index in range(2, 12)]
    key_grid(group, frame, "Function key", [functions], -0.192, row_pitch * 2.85, 0.0172, 0.010,
             material, key_z, depth)
    keys = [
        [(index, 1) for index in range(12)] + [(12.5, 2)],
        [(0.25, 1.5)] + [(index + 0.5, 1) for index in range(1, 12)] + [(13, 1)],
        [(0.5, 2)] + [(index + 1, 1) for index in range(1, 11)] + [(12.5, 2)],
        [(0.75, 2.5)] + [(index + 1.5, 1) for index in range(1, 10)] + [(12.25, 2.5)],
        [(0.25, 1.5), (1.75, 1.5), (3.25, 1.5), (7, 6), (10.75, 1.5), (12.5, 2)],
    ]
    row_top = row_pitch * 1.8
    key_grid(group, frame, "Main key", keys, -0.192, row_top, 0.0172, row_pitch, material, key_z, depth)
    key_grid(group, frame, "Navigation key",
             [[(0, 1), (1, 1), (2, 1)], [(0, 1), (1, 1), (2, 1)], [], [(1, 1)], [(0, 1), (1, 1), (2, 1)]],
             0.059, row_top, 0.016, row_pitch, material, key_z, depth)
    pad = [[(0, 1), (1, 1), (2, 1), (3, 1)]] * 4 + [[(0.5, 2), (2, 1), (3, 1)]]
    key_grid(group, frame, "Number pad key", pad, 0.139, row_top, 0.017, row_pitch, material, key_z, depth)


def build_keyboard(group):
    frame = ((0, 0, 0.009), math.radians(1.8))
    framed_box(group, "Keyboard shell", frame, (0, 0, 0), (0.428, 0.155, 0.013), "Dark keyboard shell", 0.004)
    framed_box(group, "Inset silver deck", frame, (0, 0, 0.006),
               (0.418, 0.146, 0.004), "Silver plastic", 0.003)
    framed_box(group, "Main key well", frame, (-0.082, -0.0035, 0.0082),
               (0.244, 0.110, 0.0006), "Charcoal key well", 0.00025)
    framed_box(group, "Number pad well", frame, (0.166, -0.0035, 0.0082),
               (0.072, 0.110, 0.0006), "Charcoal key well", 0.00025)
    full_size_keycaps(group, frame, "Graphite detail", 0.0098, 0.0032, 0.020)
    for x in (0.144, 0.161, 0.178):
        framed_box(group, "Lock indicator", frame, (x, 0.059, 0.0082),
                   (0.004, 0.0022, 0.0008), "Dark tobacco")
    for x in (-0.162, 0.162):
        box(group, "Keyboard rubber foot", (x, 0.059, 0.0025),
            (0.022, 0.020, 0.005), "Black rubber", 0.001)
    cable(group, "Keyboard cable", [(-0.10, 0.074, 0.011), (-0.10, 0.091, 0.008),
                                    (-0.09, 0.109, 0.005), (-0.070, 0.126, 0.003),
                                    (-0.035, 0.139, 0.002)])
    marker(group, "Keyboard base origin", (0, 0, 0))


def build_ergonomic_keyboard(group):
    footprint = [(-0.205, -0.086), (-0.153, -0.106), (-0.071, -0.115), (0.012, -0.106),
                 (0.096, -0.100), (0.187, -0.097), (0.214, -0.077), (0.219, 0.053),
                 (0.201, 0.073), (0.086, 0.080), (-0.082, 0.091), (-0.195, 0.078),
                 (-0.219, 0.057), (-0.222, -0.065)]
    loft(group, "Contoured ergonomic shell", [
        [(x * scale, y * scale, height) for x, y in footprint]
        for scale, height in ((0.94, 0), (1, 0.007), (0.97, 0.017))
    ], "Charcoal metal")
    wrist_rest = [(-0.199, -0.079), (-0.148, -0.100), (-0.071, -0.108), (0.013, -0.098),
                  (0.184, -0.090), (0.206, -0.072), (0.198, -0.058), (0.090, -0.056),
                  (0.021, -0.064), (-0.079, -0.074), (-0.164, -0.066), (-0.204, -0.062)]
    loft(group, "Padded wrist rest", [
        [(x * scale, -0.080 + (y + 0.080) * scale, height) for x, y in wrist_rest]
        for scale, height in ((1, 0.016), (0.95, 0.021))
    ], "Black rubber")
    six_keys = [(index, 1) for index in range(6)]
    left_rows = [six_keys, six_keys, [(0.25, 1.5), (2, 1), (3, 1), (4, 1), (5, 1)],
                 [(0.25, 1.5), (1.75, 1.5), (3, 1), (4, 1), (5, 1)],
                 [(0, 1), (1, 1), (3.5, 4)]]
    right_rows = [six_keys, six_keys, [(0, 1), (1, 1), (2, 1), (3, 1), (4.5, 2)],
                  [(0, 1), (1, 1), (2, 1), (4, 3)], [(1, 3), (3, 1), (4, 1), (5, 1)]]
    for side, x, rows in ((-1, -0.142, left_rows), (1, -0.003, right_rows)):
        frame = ((x, 0.011, 0.0185), (0, math.radians(side * 2.5), math.radians(-side * 12)))
        framed_box(group, "Angled key well", frame, (0, -0.004, 0),
                   (0.115, 0.116, 0.004), "Charcoal key well", 0.0015)
        key_grid(group, frame, "Angled key", rows, -0.0425, 0.026, 0.017, 0.019,
                 "Workstation keys", 0.003, 0.0032)
        key_grid(group, frame, "Angled function key", [[(0, 1), (1, 1), (2, 1), (3.2, 1), (4.2, 1), (5.2, 1)]],
                 -0.0425, 0.048, 0.016, 0.010, "Graphite detail", 0.003, 0.0032)
    frame = ((0, 0, 0.018), 0)
    framed_box(group, "Navigation and number pad well", frame, (0.140, 0.002, 0),
               (0.134, 0.110, 0.004), "Charcoal key well", 0.0015)
    nav_rows = [[(0, 1), (1, 1), (2, 1)]] * 2 + [[], [(1, 1)], [(0, 1), (1, 1), (2, 1)]]
    key_grid(group, frame, "Navigation key", nav_rows, 0.086, 0.038, 0.015, 0.018,
             "Workstation keys", 0.003, 0.0032)
    pad_rows = [[(0, 1), (1, 1), (2, 1), (3, 1)]] * 4 + [[(0.5, 2), (2, 1), (3, 1)]]
    key_grid(group, frame, "Number pad key", pad_rows, 0.146, 0.038, 0.017, 0.018,
             "Workstation keys", 0.003, 0.0032)
    for x in (0.102, 0.118, 0.134):
        box(group, "Multimedia button", (x, 0.063, 0.017), (0.010, 0.006, 0.004), "Fixed silver", 0.001)
    cable(group, "Keyboard cable", [(-0.077, 0.082, 0.010), (-0.076, 0.099, 0.006),
                                    (-0.063, 0.112, 0.003), (-0.048, 0.123, 0.002)])


def build_aluminum_keyboard(group):
    frame = ((0, 0, 0.0048), math.radians(1.2))
    framed_box(group, "Thin aluminum case", frame, (0, 0, 0),
               (0.416, 0.124, 0.007), "Brushed aluminum", 0.002)
    framed_box(group, "Recessed silver deck", frame, (0, 0, 0.0038),
               (0.402, 0.105, 0.001), "Fixed silver", 0.0004)
    full_size_keycaps(group, frame, "Frosted ivory", 0.0054, 0.0024, 0.016)
    for x in (-0.150, 0.150):
        box(group, "Low rubber foot", (x, 0.043, 0.0008), (0.015, 0.010, 0.0016), "Black rubber", 0.0004)
    cable(group, "Keyboard cable", [(0.002, 0.060, 0.006), (0.004, 0.079, 0.005),
                                    (0.016, 0.096, 0.003), (0.037, 0.104, 0.002)])


def build_compact_keyboard(group):
    loft(group, "Compact chamfered shell", [
        ring(0.283, -0.073, 0.058, 0.011, 0),
        ring(0.303, -0.079, 0.067, 0.012, 0.006),
        ring(0.295, -0.075, 0.063, 0.012, 0.012),
    ], "Charcoal metal")
    frame = ((0, 0, 0.012), 0)
    framed_box(group, "Inset key deck", frame, (0, 0.001, 0),
               (0.284, 0.116, 0.002), "RGB case detail", 0.0007)
    key_material = "Graphite detail"
    key_grid(group, frame, "Compact function key", [[(0, 1), *((index + index // 4 * 0.23, 1)
               for index in range(1, 13)), (14.1, 1)]], -0.124, 0.052, 0.0175, 0.009,
             key_material, 0.0024, 0.003)

    rows = [
        [(index, 1) for index in range(13)] + [(13.5, 2)],
        [(0.25, 1.5), *((index + 0.5, 1) for index in range(1, 13)), (13.65, 1.3)],
        [(0.5, 2), (1.7, 1), (2.8, 1), (3.9, 1), (5, 1),
         *((index, 1) for index in range(8, 13)), (13.6, 1.8)],
        [(0.75, 2.5), *((index + 0.5, 1) for index in range(2, 12) if index != 6),
         (12.55, 1.1), (13.6, 0.9)],
        [(0, 1), (1.1, 1), (2.2, 1), (5.65, 5.8), (9.1, 1), (10.2, 1), (11.35, 1),
         (12.6, 0.9), (13.6, 0.9), (14.6, 0.9)],
    ]
    first_key, top_row, pitch = -0.124, 0.034, 0.0175
    key_grid(group, frame, "Compact typing key", rows, first_key, top_row, pitch, pitch,
             key_material, 0.0024, 0.003)
    # Leave a socket between the G, H and B caps for the pointing stick.
    home_row = top_row - 2 * pitch
    for index in (6, 7):
        framed_box(group, "Key beside pointing stick", frame, (first_key + index * pitch, home_row + 0.001, 0.0024),
                   (0.0106, 0.012, 0.003), key_material)
    stick_x = first_key + 6.5 * pitch
    framed_box(group, "Key below pointing stick", frame, (stick_x, home_row - pitch - 0.0015, 0.0024),
               (0.0157, 0.0106, 0.003), key_material)
    disc(group, "Red pointing stick", (stick_x, home_row - pitch / 2, 0.0157),
         0.0049, 0.0050, "Pointing stick red", sides=10)

    button_y = -0.059
    framed_box(group, "Pointing button recess", frame, (stick_x, button_y, 0.0004),
               (0.139, 0.021, 0.002), "Black rubber", 0.0006)
    for x, width in ((-0.043, 0.049), (0, 0.023), (0.043, 0.049)):
        framed_box(group, "Pointing stick button", frame, (stick_x + x, button_y, 0.0022),
                   (width, 0.015, 0.003), key_material, 0.001)
    cable(group, "Keyboard cable", [(-0.076, 0.063, 0.008), (-0.079, 0.081, 0.006),
                                    (-0.072, 0.099, 0.004), (-0.052, 0.116, 0.002)])


def build_mouse(group):
    perimeter = [(0.017, -0.053), (0.027, -0.037), (0.031, -0.012), (0.032, 0.020),
                 (0.023, 0.046), (0.009, 0.055), (-0.012, 0.055), (-0.025, 0.043),
                 (-0.031, 0.020), (-0.031, -0.017), (-0.026, -0.040), (-0.016, -0.053)]

    def layer(scale, height, offset=0):
        return [(x * scale, y * scale + offset, height) for x, y in perimeter]

    loft(group, "Mouse base", [layer(0.90, 0), layer(1, 0.008), layer(0.98, 0.014)], "Black rubber")
    loft(group, "Mouse top shell", [layer(0.98, 0.013), layer(0.90, 0.026, 0.004),
                                    layer(0.57, 0.035, 0.007)], "Silver plastic")
    box(group, "Button division", (0, 0.037, 0.026), (0.002, 0.029, 0.005), "Black rubber",
        rotation=(math.radians(-20), 0, 0))
    box(group, "Scroll wheel", (0, 0.030, 0.0325), (0.008, 0.013, 0.008), "Graphite detail", 0.002)
    cable(group, "Mouse cable", [(0, 0.051, 0.009), (0.003, 0.057, 0.007),
                                 (-0.015, 0.058, 0.004), (-0.035, 0.055, 0.002)])
    marker(group, "Mouse base origin", (0, 0, 0))


def build_trackball(group):
    loft(group, "Rubber footing", [
        ring(0.090, -0.098, 0.003, 0.013, 0),
        ring(0.099, -0.101, 0.007, 0.014, 0.005),
    ], "Black rubber")
    loft(group, "Low trackball housing", [
        ring(0.102, -0.101, 0.009, 0.014, 0.004),
        ring(0.100, -0.099, 0.008, 0.014, 0.012),
        ring(0.094, -0.095, 0.005, 0.015, 0.015),
    ], "Charcoal metal")
    ball_y = -0.046
    disc(group, "Trackball socket rim", (0, ball_y, 0.015), 0.029, 0.005, "Fixed silver", sides=16)
    disc(group, "Recessed ball seat", (0, ball_y, 0.018), 0.0265, 0.003, "Black rubber", sides=16)
    radius, sides = 0.0245, 16
    rings = []
    for latitude in (0, 20, 40, 60, 78, 88):
        angle = math.radians(latitude)
        height = 0.016 + radius * math.sin(angle)
        ring_radius = radius * math.cos(angle)
        rings.append([(ring_radius * math.cos(2 * math.pi * index / sides),
                       ball_y + ring_radius * math.sin(2 * math.pi * index / sides), height)
                      for index in range(sides)])
    ball = loft(group, "Burgundy trackball", rings, "Trackball burgundy")
    for face in ball.data.polygons:
        face.use_smooth = True
    for x in (-0.035, 0.035):
        for y in (-0.071, -0.023):
            box(group, "Trackball button", (x, y, 0.016), (0.021, 0.032, 0.004),
                "Graphite detail", 0.0017)
    cable(group, "Trackball cable", [(0.010, 0.008, 0.008), (-0.002, 0.011, 0.005),
                                    (-0.020, 0.014, 0.003), (-0.047, 0.016, 0.002)])


def build_vertical_mouse(group):
    outline = [(-0.022, -0.090), (0.009, -0.092), (0.027, -0.082), (0.033, -0.055),
               (0.032, -0.026), (0.024, -0.006), (0.008, 0.009), (-0.013, 0.008),
               (-0.029, -0.008), (-0.034, -0.035), (-0.033, -0.067)]

    def contour(scale, height, lean=0, rear_offset=0):
        center_y = -0.040
        return [(x * scale + lean, center_y + (y - center_y) * scale + rear_offset, height)
                for x, y in outline]

    loft(group, "Vertical mouse sole", [contour(0.91, 0), contour(1.02, 0.007), contour(0.99, 0.011)],
         "Black rubber")
    loft(group, "Upright mouse shell", [contour(0.99, 0.009), contour(0.91, 0.030, 0.001),
                                         contour(0.74, 0.056, 0.006, -0.002),
                                         contour(0.50, 0.071, 0.008, -0.005),
                                         contour(0.25, 0.074, 0.008, -0.006)], "Silver plastic")
    thumb = [(-0.033, -0.077), (-0.022, -0.072), (-0.014, -0.048), (-0.020, -0.026),
             (-0.031, -0.020), (-0.041, -0.035), (-0.042, -0.061)]
    loft(group, "Scooped thumb shelf", [
        [(x, y, 0.006) for x, y in thumb],
        [(x + 0.002, -0.047 + (y + 0.047) * 0.93, 0.011 + (x + 0.042) * 0.39)
         for x, y in thumb],
    ], "Graphite detail")

    button_frame = ((0.030, -0.039, 0.046), (0, math.radians(80), 0))
    framed_box(group, "Slanted switch face", button_frame, (0, 0, 0),
               (0.036, 0.037, 0.003), "Graphite detail", 0.0014)
    for side in (-1, 1):
        framed_box(group, "Vertical click paddle", button_frame, (side * 0.011, 0, 0.002),
                   (0.011, 0.029, 0.0025), "Workstation keys", 0.0012)
    framed_box(group, "Vertical scroll wheel", button_frame, (0, 0.003, 0.004),
               (0.008, 0.012, 0.006), "Black rubber", 0.0017)
    cable(group, "Vertical mouse cable", [(0.001, 0.008, 0.007), (-0.013, 0.012, 0.005),
                                         (-0.029, 0.014, 0.003), (-0.043, 0.016, 0.002)])


def build_oval_mouse(group):
    center_y = -0.043
    angles = [2 * math.pi * index / 20 for index in range(20)]

    def oval_layers(profile):
        return [[(width * math.cos(angle), center_y + length * math.sin(angle), height)
                 for angle in angles] for width, length, height in profile]

    loft(group, "Low rubber sole", oval_layers([
        (0.025, 0.040, 0), (0.029, 0.044, 0.004), (0.027, 0.042, 0.007),
    ]), "Black rubber")
    cap = loft(group, "Continuous graphite click surface", oval_layers([
        (0.026, 0.042, 0.005), (0.029, 0.045, 0.013), (0.0275, 0.043, 0.022),
        (0.022, 0.036, 0.030), (0.014, 0.023, 0.0335), (0.005, 0.008, 0.034),
    ]), "Charcoal metal")
    rim = loft(group, "Translucent molded rim", oval_layers([
        (0.028, 0.042, 0.004), (0.035, 0.048, 0.007), (0.038, 0.052, 0.012),
        (0.036, 0.050, 0.019), (0.032, 0.046, 0.024), (0.0234, 0.0375, 0.027),
    ]), "Frosted mouse plastic", cap_start=False, cap_end=False)
    rim["export_part"] = "oval_mouse_rim"
    for mesh in (cap, rim):
        for face in mesh.data.polygons:
            face.use_smooth = True
    cable(group, "Oval mouse cable", [(0, 0.007, 0.009), (-0.006, 0.012, 0.005),
                                    (-0.019, 0.015, 0.003), (-0.038, 0.016, 0.002)])


def build_90s_computer(group):
    box(group, "Horizontal desktop case", (-0.018, 0.070, 0.053), (0.430, 0.338, 0.090), "90s beige", 0.010)
    box(group, "Desktop lower trim", (-0.018, 0.070, 0.010), (0.410, 0.321, 0.020), "90s shadow", 0.005)
    box(group, "Recessed drive panel", (-0.018, -0.099, 0.060), (0.400, 0.012, 0.062), "90s shadow", 0.003)
    box(group, "Optical drawer", (-0.101, -0.107, 0.069), (0.146, 0.008, 0.025), "90s beige", 0.001)
    box(group, "Optical seam", (-0.111, -0.112, 0.071), (0.102, 0.001, 0.002), "Dark tobacco")
    box(group, "Floppy slot", (0.068, -0.107, 0.070), (0.085, 0.003, 0.007), "Dark tobacco", 0.001)
    box(group, "Power switch", (0.145, -0.107, 0.061), (0.021, 0.006, 0.019), "90s keys", 0.002)
    display_panel(group, "Desktop power lamp", ((0, 0, 0), 0), (0.115, -0.107, 0.061),
                  (0.010, 0.003, 0.004), "Indicator mint")
    for index in range(5):
        box(group, "Front case vent", (0.018 + 0.024 * index, -0.106, 0.039),
            (0.018, 0.002, 0.004), "Dark tobacco")

    box(group, "CRT swivel base", (-0.021, 0.069, 0.133), (0.254, 0.192, 0.070), "90s shadow", 0.012)
    loft(group, "CRT rear housing", [
        ring(0.374, -0.100, 0.228, 0.031, 0.156),
        ring(0.405, -0.104, 0.241, 0.023, 0.185),
        ring(0.404, -0.074, 0.220, 0.025, 0.462),
        ring(0.372, -0.061, 0.195, 0.026, 0.495),
    ], "90s beige").location.x = -0.021
    face = NINETIES_CRT_FACE
    framed_box(group, "Pale CRT bezel", face, (0, -0.016, 0), (0.420, 0.040, 0.326), "90s beige", 0.012)
    framed_box(group, "CRT inner mask", face, (0, -0.036, 0.003),
               (0.372, 0.013, 0.282), "90s shadow", 0.009)
    curved_crt(group, face, 0.352, 0.264, "90s desktop phosphor", (1.2, 1.05))
    for index in range(5):
        box(group, "Rear top cooling slot", (-0.022, 0.049 + 0.023 * index, 0.495),
            (0.174, 0.006, 0.002), "90s dark detail")
    framed_box(group, "Monitor switch", face, (0.166, -0.035, -0.147),
               (0.023, 0.004, 0.009), "90s dark detail", 0.002)
    build_90s_keyboard(group, "90s beige", "90s shadow", "90s keys")
    build_90s_mouse(group, "90s beige", "90s shadow", "90s dark detail")
    placeholder = box(group, "Empty shell for opaque styles", (0, 0, 0.0001),
                      (0.0002, 0.0002, 0.0002), "Aqua plastic")
    placeholder["export_part"] = "empty_shell"


def build_90s_keyboard(group, shell, trim, keycaps, wrist_rest=False):
    keys = NINETIES_KEYBOARD_FRAME
    framed_box(group, "Keyboard shell", keys, (0, 0, 0), (0.402, 0.141, 0.022), shell, 0.005)
    framed_box(group, "Recessed key bed", keys, (0, 0, 0.011),
               (0.378, 0.119, 0.0026), trim, 0.002)
    build_90s_full_key_layout(group, keys, keycaps, 0.014)
    if wrist_rest:
        box(group, "Rounded keyboard wrist rest", (-0.021, -0.292, 0.007), (0.397, 0.048, 0.014),
            "Graphite detail", 0.006)


def build_90s_full_key_layout(group, keys, keycaps, key_z):
    main_rows = [[(i, 1) for i in range(12)] for _ in range(4)]
    main_rows.append([(0, 1), (1, 1), (2, 1), (5.5, 6), (9, 1), (10, 1), (11, 1)])
    # The typing block and number pad set the outer edges of the centered layout.
    key_grid(group, keys, "Main key", main_rows, -0.163575, 0.040, 0.0182, 0.020, keycaps, key_z, 0.0045)
    key_grid(group, keys, "Navigation key", [[(0, 1), (1, 1)], [(0, 1), (1, 1)], [], [(0.5, 1)], [(0, 1), (1, 1)]],
             0.068425, 0.040, 0.015, 0.020, keycaps, key_z, 0.0045)
    key_grid(group, keys, "Number pad", [[(0, 1), (1, 1), (2, 1)]] * 5,
             0.126425, 0.040, 0.0185, 0.020, keycaps, key_z, 0.0045)


def build_90s_compact_keyboard(group):
    keys = NINETIES_KEYBOARD_FRAME
    framed_box(group, "Rounded compact keyboard shell", keys, (0, 0, 0),
               (0.327, 0.149, 0.023), "90s beige", 0.010)
    framed_box(group, "Compact recessed key bed", keys, (0, 0, 0.012),
               (0.303, 0.128, 0.0026), "90s shadow", 0.004)
    main_rows = [[(index, 1) for index in range(12)] for _ in range(3)]
    main_rows.append([(0, 1), (1, 1), (2, 1), (5.5, 6), (9, 1), (10, 1), (11, 1)])
    key_grid(group, keys, "Compact main key", main_rows, -0.132, 0.023, 0.0184, 0.022,
             "90s keys", 0.015, 0.0045)
    function_row = [[(index, 1) for index in (0, 1.5, 2.5, 3.5, 4.5, 6, 7, 8, 9, 10.5, 11.5, 12.5, 13.5)]]
    key_grid(group, keys, "Compact function key", function_row, -0.132, 0.047, 0.0184, 0.014,
             "Workstation keys", 0.015, 0.0045)
    navigation = [[(1, 1), (2, 1)], [(1, 1), (2, 1)], [(1, 1)], [(0, 1), (1, 1), (2, 1)]]
    key_grid(group, keys, "Compact navigation key", navigation, 0.0952, 0.023, 0.0184, 0.022,
             "90s keys", 0.015, 0.0045)


def build_90s_mouse(group, shell, trim, seam):
    box(group, "Ball mouse base", (0.252, -0.230, 0.008), (0.058, 0.094, 0.016), trim, 0.007)
    box(group, "Ball mouse body", (0.252, -0.233, 0.019), (0.056, 0.090, 0.020), shell, 0.008)
    box(group, "Two-button split", (0.252, -0.207, 0.029), (0.003, 0.034, 0.002), seam)
    cable(group, "Ball mouse lead", [(0.252, -0.185, 0.010), (0.253, -0.164, 0.005),
                                     (0.241, -0.134, 0.003), (0.218, -0.106, 0.002)])


def build_90s_minitower(group):
    x = 0.303
    box(group, "Slim steel minitower", (x, 0.055, 0.216), (0.153, 0.342, 0.411), "90s beige", 0.009)
    box(group, "Minitower plinth", (x, 0.054, 0.010), (0.161, 0.312, 0.020), "90s shadow", 0.005)
    loft(group, "Rounded molded front", [
        ring(0.140, -0.141, -0.103, 0.009, 0.030),
        ring(0.150, -0.148, -0.100, 0.010, 0.064),
        ring(0.150, -0.151, -0.100, 0.010, 0.390),
        ring(0.132, -0.130, -0.101, 0.008, 0.416),
    ], "90s beige").location.x = x
    box(group, "Recessed drive stack", (x, -0.151, 0.338), (0.119, 0.008, 0.104), "90s shadow", 0.003)
    box(group, "CD tray", (x, -0.158, 0.370), (0.111, 0.007, 0.027), "90s beige", 0.002)
    box(group, "CD tray line", (x - 0.008, -0.162, 0.373), (0.087, 0.002, 0.0025), "Graphite detail")
    box(group, "Empty drive bay cover", (x, -0.156, 0.335), (0.110, 0.005, 0.023), "90s beige", 0.002)
    box(group, "Floppy panel", (x, -0.157, 0.303), (0.097, 0.006, 0.021), "90s beige", 0.002)
    box(group, "3.5-inch floppy slot", (x - 0.006, -0.161, 0.305), (0.075, 0.002, 0.005), "Graphite detail")
    box(group, "Cream power button", (x, -0.152, 0.227), (0.026, 0.010, 0.026), "90s shadow", 0.006)
    for index in range(6):
        box(group, "Tall front cooling grille", (x - 0.047 + index * 0.019, -0.149, 0.128),
            (0.007, 0.003, 0.094), "90s shadow", 0.002)
    for index in range(5):
        box(group, "Side cooling slot", (x + 0.077, 0.138, 0.254 + index * 0.021),
            (0.002, 0.097, 0.006), "90s dark detail", 0.0005)

    box(group, "Broad desktop monitor foot", (-0.021, 0.061, 0.026), (0.286, 0.246, 0.052),
        "90s shadow", 0.012)
    box(group, "Monitor pedestal", (-0.021, 0.055, 0.096), (0.194, 0.159, 0.108), "90s beige", 0.014)
    box(group, "Front indicator control strip", (0.060, -0.093, 0.062), (0.157, 0.023, 0.035),
        "90s shadow", 0.006)
    box(group, "Pivot seam", (-0.021, 0.055, 0.145), (0.232, 0.177, 0.033), "90s shadow", 0.010)
    loft(group, "Separate tapered CRT housing", [
        ring(0.374, -0.104, 0.219, 0.024, 0.155),
        ring(0.398, -0.104, 0.237, 0.024, 0.183),
        ring(0.396, -0.066, 0.202, 0.028, 0.463),
        ring(0.357, -0.057, 0.170, 0.027, 0.491),
    ], "90s beige").location.x = -0.021
    framed_box(group, "Chamfered monitor bezel", NINETIES_CRT_FACE, (0, -0.016, 0),
               (0.410, 0.040, 0.324), "90s beige", 0.011)
    framed_box(group, "Inset CRT mask", NINETIES_CRT_FACE, (0, -0.036, 0.003),
               (0.372, 0.013, 0.282), "90s shadow", 0.009)
    build_90s_compact_keyboard(group)
    build_90s_mouse(group, "90s beige", "90s shadow", "90s dark detail")


def build_graphite_workstation(group):
    case, trim = "Workstation case", "Workstation trim"
    box(group, "Broad workstation chassis", (-0.003, 0.075, 0.063), (0.537, 0.329, 0.108), case, 0.011)
    box(group, "Thick graphite lower bumper", (-0.003, 0.064, 0.014), (0.545, 0.346, 0.028),
        "Graphite detail", 0.007)
    box(group, "Graphite front fascia", (-0.003, -0.090, 0.064), (0.510, 0.021, 0.080),
        "Graphite detail", 0.008)
    box(group, "Inset drive module", (-0.146, -0.125, 0.067), (0.184, 0.013, 0.064),
        trim, 0.005)
    box(group, "Wide drive door", (-0.148, -0.133, 0.078), (0.161, 0.008, 0.025),
        "Charcoal key well", 0.003)
    box(group, "Disk slot", (-0.152, -0.138, 0.054), (0.109, 0.002, 0.005), "Black rubber")
    for index in range(6):
        box(group, "Wide horizontal intake grille", (0.028, -0.101, 0.044 + index * 0.008),
            (0.127, 0.006, 0.0035), trim, 0.001)
    box(group, "Power lamp recess", (0.115, -0.106, 0.061), (0.018, 0.002, 0.011), "Black rubber")
    box(group, "Front power key", (0.189, -0.126, 0.061), (0.027, 0.009, 0.022),
        "Charcoal key well", 0.003)
    for index in range(5):
        box(group, "Case side vent", (0.266, 0.066 + index * 0.027, 0.066),
            (0.003, 0.007, 0.040), "Graphite detail", 0.0005)

    box(group, "Wide monitor pivot", (-0.021, 0.075, 0.142), (0.303, 0.198, 0.050), trim, 0.010)
    loft(group, "Wide shouldered monitor housing", [
        ring(0.423, -0.105, 0.216, 0.034, 0.160),
        ring(0.466, -0.105, 0.234, 0.027, 0.188),
        ring(0.464, -0.064, 0.221, 0.030, 0.462),
        ring(0.420, -0.054, 0.186, 0.031, 0.499),
    ], case).location.x = -0.021
    framed_box(group, "Graphite wide bezel", NINETIES_CRT_FACE, (0, -0.016, 0),
               (0.481, 0.043, 0.338), "Graphite detail", 0.013)
    framed_box(group, "Recessed CRT mask", NINETIES_CRT_FACE, (0, -0.037, 0.003),
               (0.372, 0.012, 0.282), trim, 0.008)
    for side in (-1, 1):
        framed_box(group, "Monitor side grille", NINETIES_CRT_FACE, (side * 0.207, -0.039, -0.016),
                   (0.026, 0.007, 0.150), "Charcoal key well", 0.003)
        for index in range(6):
            framed_box(group, "Side grille slot", NINETIES_CRT_FACE, (side * 0.207, -0.043, -0.066 + index * 0.019),
                       (0.017, 0.002, 0.003), "Black rubber")
    build_90s_keyboard(group, case, trim, "Workstation keys", wrist_rest=True)
    build_90s_mouse(group, case, trim, "Graphite detail")


def aqua_case_ring(width, y, base, top):
    center_z = (base + top) / 2
    height = (top - base) / 2
    ring_points = []
    for index in range(20):
        theta = index * math.tau / 20
        x, z = math.cos(theta), -math.sin(theta)
        ring_points.append((-0.021 + width / 2 * math.copysign(abs(x) ** 0.58, x), y,
                            center_z + height * math.copysign(abs(z) ** 0.62, z)))
    return ring_points


def aqua_fascia_ring(y, width, height, corner):
    half_width, half_height = width / 2, height / 2
    quadrant = [(half_width, 0), (half_width, -half_height * 0.54),
                (half_width, -half_height + corner), (half_width - corner, -half_height),
                (half_width * 0.54, -half_height)]
    lower_half = quadrant + [(0, -half_height)] + [(-x, z) for x, z in reversed(quadrant[1:])]
    outline = lower_half + [(-x, -z) for x, z in lower_half]
    position, angle = NINETIES_CRT_FACE
    rotation = Euler((angle, 0, 0)).to_matrix()
    return [Vector(position) + rotation @ Vector((x, y, z - 0.005)) for x, z in outline]


def build_aqua_all_in_one(group):
    seam = aqua_fascia_ring(0.0065, 0.419, 0.337, 0.021)
    loft(group, "Rounded light CRT fascia", [
        aqua_fascia_ring(-0.0365, 0.394, 0.312, 0.017),
        aqua_fascia_ring(-0.020, 0.419, 0.337, 0.021),
        seam,
    ], "90s beige")
    shell = loft(group, "Rounded translucent polycarbonate enclosure", [
        seam,
        aqua_fascia_ring(0.039, 0.445, 0.348, 0.029),
        aqua_case_ring(0.453, 0.073, 0.071, 0.497),
        aqua_case_ring(0.404, 0.139, 0.091, 0.458),
        aqua_case_ring(0.309, 0.211, 0.132, 0.411),
        aqua_case_ring(0.195, 0.244, 0.190, 0.356),
    ], "Aqua plastic", cap_start=False)
    shell["export_part"] = "aqua_shell"
    for face in shell.data.polygons:
        face.use_smooth = len(face.vertices) == 4

    loft(group, "Internal CRT shield", [
        aqua_case_ring(0.364, -0.061, 0.150, 0.458),
        aqua_case_ring(0.344, 0.016, 0.142, 0.441),
        aqua_case_ring(0.242, 0.101, 0.169, 0.386),
        aqua_case_ring(0.093, 0.197, 0.207, 0.310),
    ], "CRT inner shield")
    box(group, "Electronics tray behind the shell", (-0.021, 0.045, 0.143), (0.261, 0.193, 0.030),
        "Aqua casing rim", 0.010)
    box(group, "Rear CRT shield under the plastic", (-0.021, 0.218, 0.274), (0.136, 0.024, 0.099),
        "CRT inner shield", 0.010)
    for index in range(5):
        box(group, "Rear cooling rib under the plastic", (-0.021, 0.231, 0.245 + index * 0.013),
            (0.108 - abs(index - 2) * 0.010, 0.005, 0.004), "Frosted ivory", 0.001)
    for index in range(5):
        box(group, "Shield cooling rib", (-0.021, -0.001 + index * 0.024, 0.378 - index * 0.013),
            (0.224 - index * 0.020, 0.007, 0.009), "Frosted ivory", 0.001)
    # The two support blocks leave a clear opening under the grip.
    for x in (-0.070, 0.028):
        box(group, "Carry handle post", (x, 0.185, 0.428), (0.024, 0.041, 0.061), "Aqua casing rim", 0.008)
    box(group, "Rounded carry grip", (-0.021, 0.185, 0.461), (0.124, 0.041, 0.031), "Aqua casing rim", 0.013)

    loft(group, "Curved integrated drive housing", [
        ring(0.327, -0.109, 0.114, 0.038, 0.000),
        ring(0.386, -0.099, 0.169, 0.047, 0.024),
        ring(0.417, -0.100, 0.170, 0.050, 0.098),
        ring(0.439, -0.115, 0.147, 0.067, 0.183),
        ring(0.421, -0.080, 0.125, 0.057, 0.206),
    ], "90s beige").location.x = -0.021
    framed_box(group, "Frosted chamfer around the glass", NINETIES_CRT_FACE, (0, -0.036, 0.003),
               (0.377, 0.013, 0.286), "Frosted ivory", 0.011)
    box(group, "Disc slot surround", (-0.028, -0.118, 0.116), (0.156, 0.035, 0.020), "90s shadow", 0.005)
    box(group, "Slot-loading optical drive", (-0.028, -0.137, 0.116), (0.130, 0.004, 0.005), "Aqua casing rim", 0.002)
    box(group, "Inset status lamp strip", (0.115, -0.105, 0.061), (0.029, 0.003, 0.014), "90s shadow", 0.003)
    for x in (-0.156, 0.111):
        speaker = disc(group, "Round speaker grille", (x, -0.108, 0.144), 0.020, 0.022,
                       "90s shadow", angle=math.pi / 2, sides=14)
        for index in range(3):
            box(group, "Speaker grille bar", (speaker.location.x, -0.120, 0.134 + index * 0.009),
                (0.022, 0.002, 0.0025), "Aqua casing rim")

    frame = NINETIES_KEYBOARD_FRAME
    framed_box(group, "Aqua keyboard rim", frame, (0, 0, 0), (0.388, 0.147, 0.021),
               "Aqua casing rim", 0.010)
    framed_box(group, "Rounded keyboard deck", frame, (0, 0, 0.008), (0.376, 0.136, 0.012),
               "90s beige", 0.005)
    framed_box(group, "Centered key lining", frame, (0, 0, 0.014),
               (0.359, 0.115, 0.003), "90s shadow", 0.003)
    build_90s_full_key_layout(group, frame, "Frosted ivory", 0.017)
    disc(group, "Aqua puck mouse base", (0.223, -0.222, 0.009), 0.034, 0.018, "Aqua casing rim", sides=16)
    disc(group, "Single-button puck mouse top", (0.223, -0.222, 0.020), 0.031, 0.008, "Frosted ivory", sides=16)
    box(group, "Mouse button seam", (0.223, -0.204, 0.024), (0.032, 0.002, 0.002), "90s dark detail")
    cable(group, "Puck mouse lead", [(0.223, -0.188, 0.011), (0.215, -0.161, 0.006),
                                     (0.199, -0.120, 0.005), (0.146, -0.075, 0.034)])


def front_ring(group, name, center, radius, thickness, material, powered=False):
    segments = 16
    cx, y, cz = center
    vertices = [(cx + r * math.cos(i * math.tau / segments), y, cz + r * math.sin(i * math.tau / segments))
                for r in (radius, radius - thickness) for i in range(segments)]
    faces = [(i, (i + 1) % segments, segments + (i + 1) % segments, segments + i)
             for i in range(segments)]
    obj = mesh_object(group, name, vertices, faces, material)
    if powered:
        obj["export_part"] = "powered"


def build_rgb_tower(group):
    box(group, "Compact steel chassis", (0, 0.015, 0.199), (0.192, 0.344, 0.374), "RGB case", 0.010)
    loft(group, "Chamfered front frame", [
        ring(0.170, -0.180, -0.149, 0.012, 0.026),
        ring(0.204, -0.190, -0.145, 0.015, 0.049),
        ring(0.204, -0.190, -0.145, 0.015, 0.347),
        ring(0.172, -0.177, -0.148, 0.011, 0.375),
    ], "RGB trim")
    box(group, "Recessed mesh face", (0, -0.190, 0.206), (0.164, 0.004, 0.295), "Black rubber", 0.006)
    for height, color in ((0.275, "RGB cyan"), (0.129, "RGB violet")):
        front_ring(group, "Fan shroud", (0, -0.193, height), 0.062, 0.011, "RGB trim")
        front_ring(group, "Lit fan rim", (0, -0.194, height), 0.055, 0.004, color, powered=True)
        box(group, "Fan hub", (0, -0.192, height), (0.028, 0.003, 0.028), "RGB case detail", 0.007)
    for x in (-0.072, 0.072):
        for index in range(12):
            box(group, "Mesh side aperture", (x, -0.192, 0.067 + index * 0.025),
                (0.008, 0.001, 0.010), "RGB trim")
    for x in (-0.058, 0.058):
        for y in (-0.102, 0.130):
            box(group, "Tapered foot", (x, y, 0.007), (0.050, 0.049, 0.014), "Black rubber", 0.003)
    for index in range(5):
        box(group, "Top exhaust", (0, 0.042 + 0.019 * index, 0.386),
            (0.140, 0.006, 0.0015), "RGB trim detail")
    box(group, "Top power switch", (0.040, -0.120, 0.388), (0.021, 0.019, 0.005), "RGB trim detail", 0.002)
    box(group, "Top connectors", (-0.036, -0.117, 0.387), (0.036, 0.009, 0.003), "Black rubber", 0.001)


def build_rgb_office_tower(group):
    box(group, "Closed graphite chassis", (0.008, 0.011, 0.233), (0.201, 0.363, 0.432), "RGB case", 0.008)
    box(group, "Full-height solid front", (0.008, -0.177, 0.232), (0.176, 0.028, 0.406), "RGB trim", 0.008)
    for side in (-1, 1):
        x = 0.008 + side * 0.090
        box(group, "Recessed front intake channel", (x, -0.174, 0.229), (0.012, 0.014, 0.364),
            "Black rubber", 0.002)
        for index in range(10):
            box(group, "Intake channel rib", (x, -0.182, 0.067 + index * 0.035),
                (0.009, 0.002, 0.003), "RGB trim detail")
    box(group, "Inset top I/O panel", (0.008, -0.137, 0.448), (0.113, 0.035, 0.003), "Black rubber", 0.001)
    for x in (-0.032, -0.009):
        box(group, "Top USB port", (x, -0.138, 0.450), (0.013, 0.007, 0.002), "RGB trim detail", 0.0008)
    box(group, "Top power button", (0.044, -0.138, 0.450), (0.019, 0.019, 0.002), "Fixed silver", 0.001)
    box(group, "Power light recess", (0.059, -0.191, 0.396), (0.019, 0.003, 0.008), "Black rubber", 0.001)
    display_panel(group, "White power light", ((0, 0, 0), 0), (0.059, -0.193, 0.396),
                  (0.012, 0.002, 0.0035), "Light silver")
    for x in (-0.055, 0.071):
        for y in (-0.113, 0.128):
            box(group, "Low case foot", (x, y, 0.010), (0.043, 0.041, 0.020), "Black rubber", 0.003)


def build_rgb_cube_tower(group):
    x = 0.064
    box(group, "Wide low chassis", (x, 0.012, 0.133), (0.294, 0.350, 0.240), "RGB case", 0.013)
    loft(group, "Broad beveled intake surround", [
        ring(0.291, -0.182, -0.156, 0.012, 0.025),
        ring(0.310, -0.193, -0.151, 0.015, 0.042),
        ring(0.310, -0.193, -0.151, 0.015, 0.212),
        ring(0.288, -0.181, -0.152, 0.012, 0.235),
    ], "RGB trim").location.x = x
    box(group, "Single-fan grille", (x, -0.193, 0.130), (0.267, 0.003, 0.180), "Black rubber", 0.007)
    front_ring(group, "Large intake frame", (x, -0.195, 0.130), 0.082, 0.010, "RGB trim detail")
    for index in range(7):
        angle = index * math.tau / 7
        blade = [(x + radius * math.cos(angle + turn), -0.195, 0.130 + radius * math.sin(angle + turn))
                 for radius, turn in ((0.020, 0), (0.068, 0.29), (0.068, 0.72), (0.020, 0.43))]
        mesh_object(group, "Intake fan blade", blade, [(0, 1, 2, 3)], "RGB trim detail")
    box(group, "Wide fan hub", (x, -0.196, 0.130), (0.036, 0.005, 0.036), "Graphite detail", 0.011)
    front_ring(group, "Single blue intake light", (x, -0.197, 0.130), 0.076, 0.003,
               "RGB cyan", powered=True)
    box(group, "Inset roof grille", (x, 0.055, 0.253), (0.238, 0.184, 0.003), "Black rubber", 0.003)
    for row in range(8):
        for column in (-1, 1):
            box(group, "Roof grille bar", (x + column * 0.054, -0.023 + row * 0.022, 0.2545),
                (0.096, 0.007, 0.002), "RGB trim detail", 0.001)
    for offset in (-0.092, 0.092):
        for y in (-0.111, 0.128):
            box(group, "Broad rubber foot", (x + offset, y, 0.008), (0.060, 0.057, 0.016),
                "Black rubber", 0.003)
    box(group, "Top power button", (x + 0.093, -0.120, 0.253), (0.027, 0.021, 0.003), "RGB trim detail", 0.001)
    for port_x in (x - 0.079, x - 0.053):
        box(group, "Top port", (port_x, -0.120, 0.253), (0.014, 0.008, 0.003), "Black rubber", 0.001)


def build_rgb_showcase_tower(group):
    x = 0.049
    box(group, "Raised lower frame", (x, -0.001, 0.037), (0.266, 0.376, 0.042), "RGB case", 0.007)
    box(group, "Flat showcase roof", (x, -0.001, 0.414), (0.266, 0.376, 0.036), "RGB case", 0.006)
    box(group, "Solid right cable-side cover", (0.174, -0.001, 0.225), (0.016, 0.375, 0.348), "RGB trim", 0.003)
    box(group, "Rear frame", (x, 0.179, 0.226), (0.238, 0.016, 0.348), "RGB case", 0.003)
    for post_x, post_y in ((0.169, -0.178), (-0.078, -0.180), (-0.078, 0.178)):
        box(group, "Window corner post", (post_x, post_y, 0.225), (0.012, 0.015, 0.347), "RGB case", 0.0018)
    for level in (0.063, 0.392):
        box(group, "Front glazing rail", (x, -0.183, level), (0.240, 0.010, 0.012), "RGB trim", 0.0014)
        box(group, "Left glazing rail", (-0.081, 0, level), (0.010, 0.345, 0.012), "RGB trim", 0.0014)
    panes = mesh_object(group, "Front and left smoked panes", [
        (-0.073, -0.186, 0.068), (0.164, -0.186, 0.068), (0.164, -0.186, 0.387), (-0.073, -0.186, 0.387),
        (-0.084, -0.173, 0.068), (-0.084, 0.172, 0.068), (-0.084, 0.172, 0.387), (-0.084, -0.173, 0.387),
    ], [(0, 1, 2, 3), (4, 7, 6, 5)], "Showcase glass")
    panes["export_part"] = "showcase_glass"

    box(group, "Right-hand motherboard tray", (0.153, 0.030, 0.237), (0.014, 0.238, 0.265), "Graphite detail", 0.005)
    box(group, "Low power-supply shroud", (0.062, 0.041, 0.080), (0.177, 0.244, 0.040), "Black rubber", 0.005)
    box(group, "CPU cooler block", (0.117, 0.020, 0.274), (0.060, 0.070, 0.078), "RGB trim detail", 0.005)
    box(group, "Cooler face", (0.086, 0.020, 0.274), (0.004, 0.049, 0.052), "Graphite detail", 0.004)
    for y in (-0.075, -0.056):
        box(group, "Memory heat spreader", (0.133, y, 0.282), (0.026, 0.012, 0.104), "Fixed silver", 0.002)
        display_panel(group, "Memory light", ((0, 0, 0), 0), (0.118, y, 0.317),
                      (0.005, 0.008, 0.029), "RGB violet")
    box(group, "Horizontal graphics card", (0.046, -0.004, 0.163), (0.193, 0.225, 0.038), "Graphite detail", 0.005)
    box(group, "Graphics card side plate", (-0.053, -0.004, 0.165), (0.008, 0.214, 0.027), "RGB trim detail", 0.004)
    display_panel(group, "Graphics card light", ((0, 0, 0), 0), (-0.058, -0.041, 0.168),
                  (0.003, 0.103, 0.005), "RGB cyan")
    display_panel(group, "Front interior light", ((0, 0, 0), 0), (-0.067, -0.168, 0.229),
                  (0.005, 0.005, 0.172), "RGB violet")
    for level in (0.214, 0.323):
        box(group, "Rear exhaust fan", (0.043, 0.167, level), (0.080, 0.016, 0.080), "Black rubber", 0.010)
        box(group, "Exhaust fan hub", (0.043, 0.156, level), (0.034, 0.008, 0.034), "Graphite detail", 0.008)
    for line in range(7):
        box(group, "Roof exhaust slot", (x, 0.017 + line * 0.020, 0.432), (0.175, 0.008, 0.002), "RGB trim detail")
    box(group, "Roof I/O inset", (x - 0.032, -0.141, 0.432), (0.090, 0.022, 0.002), "Black rubber", 0.002)
    for port_x in (-0.011, 0.014, 0.041):
        box(group, "Roof port and button", (port_x, -0.141, 0.433), (0.013, 0.012, 0.002), "RGB trim detail", 0.001)
    for side in (-1, 1):
        for y in (-0.116, 0.124):
            box(group, "Showcase rubber foot", (x + side * 0.096, y, 0.010), (0.043, 0.050, 0.020), "Black rubber", 0.003)


def build_rgb_angular_tower(group):
    x = 0.030
    loft(group, "Tall faceted chassis", [
        ring(0.183, -0.148, 0.150, 0.018, 0.020),
        ring(0.224, -0.197, 0.190, 0.027, 0.070),
        ring(0.231, -0.203, 0.198, 0.030, 0.296),
        ring(0.212, -0.183, 0.190, 0.024, 0.466),
        ring(0.167, -0.113, 0.163, 0.020, 0.521),
    ], "RGB case").location.x = x

    lower = [(-0.088, -0.202, 0.083), (0.080, -0.202, 0.086), (0.095, -0.207, 0.276),
             (-0.095, -0.206, 0.225)]
    upper = [(-0.095, -0.211, 0.233), (0.095, -0.212, 0.284), (0.086, -0.195, 0.432),
             (-0.058, -0.195, 0.453)]
    for name, panel in (("Lower angled intake shield", lower), ("Upper raked faceplate", upper)):
        vertices = [(x + px, y + depth, z) for depth in (0, 0.011) for px, y, z in panel]
        sides = [((index + 1) % 4, index, index + 4, (index + 1) % 4 + 4) for index in range(4)]
        mesh_object(group, name, vertices, [(0, 1, 2, 3), (7, 6, 5, 4), *sides], "RGB trim")
    for index in range(5):
        box(group, "Lower intake slot", (x + 0.012, -0.205, 0.109 + index * 0.022),
            (0.112, 0.003, 0.008), "Black rubber", 0.001)
    for side in (-1, 1):
        for z in (0.323, 0.353, 0.383):
            box(group, "Shoulder vent", (x + side * 0.093, -0.191, z), (0.012, 0.006, 0.014),
                "Black rubber", 0.001)
    beam(group, "Diagonal amber seam", (x - 0.078, -0.213, 0.231), (x + 0.082, -0.214, 0.274),
         (0.003, 0.006), "Muted ochre")["export_part"] = "powered"
    box(group, "Crown I/O recess", (x + 0.019, -0.074, 0.521), (0.083, 0.032, 0.003), "Black rubber", 0.003)
    for port_x in (x - 0.002, x + 0.020, x + 0.041):
        box(group, "Crown connector", (port_x, -0.074, 0.523), (0.012, 0.011, 0.002), "RGB trim detail", 0.001)
    for level in range(6):
        box(group, "Rear roof vent", (x, 0.006 + level * 0.018, 0.522), (0.109, 0.006, 0.003), "Black rubber")
    for side in (-1, 1):
        for y in (-0.107, 0.119):
            box(group, "Raked chassis foot", (x + side * 0.060, y, 0.011), (0.046, 0.059, 0.022),
                "Black rubber", 0.004)


def build_rgb_perforated_tower(group):
    x = 0.052
    box(group, "Rounded aluminum shell", (x, 0.011, 0.258), (0.244, 0.360, 0.426),
        "Brushed aluminum", 0.013)
    box(group, "Dark intake cavity", (x, -0.180, 0.264), (0.218, 0.018, 0.365), "Black rubber", 0.005)
    for side in (-1, 1):
        box(group, "Rounded front edge", (x + side * 0.114, -0.177, 0.263),
            (0.018, 0.043, 0.393), "Brushed aluminum", 0.008)
    for z in (0.079, 0.448):
        box(group, "Rounded front cap", (x, -0.177, z), (0.224, 0.043, 0.027), "Brushed aluminum", 0.008)

    pitch_x, pitch_z = 0.028, 0.027
    left, right = x - 0.106, x + 0.106
    vertices, faces = [], []
    for row in range(13):
        z = 0.264 + (row - 6) * pitch_z
        cells = 7 - row % 2
        for column in range(cells):
            hole_x = x + (column - (cells - 1) / 2) * pitch_x
            cell_left = left if column == 0 else hole_x - pitch_x / 2
            cell_right = right if column == cells - 1 else hole_x + pitch_x / 2
            top, bottom = z + pitch_z / 2, z - pitch_z / 2
            outer = [(cell_right, z), (cell_right, top), (hole_x, top), (cell_left, top),
                     (cell_left, z), (cell_left, bottom), (hole_x, bottom), (cell_right, bottom)]
            start = len(vertices)
            vertices.extend((px, -0.195, pz) for px, pz in outer)
            for radius, depth in ((0.0097, -0.195), (0.0086, -0.191)):
                vertices.extend((hole_x + radius * math.cos(index * math.tau / 8), depth,
                                 z + radius * math.sin(index * math.tau / 8)) for index in range(8))
            for index in range(8):
                following = (index + 1) % 8
                faces.append((start + index, start + following, start + following + 8, start + index + 8))
                faces.append((start + index + 8, start + following + 8, start + following + 16, start + index + 16))
    panel = mesh_object(group, "Staggered chamfered vent openings", vertices, faces, "Perforated aluminum")
    panel.data.materials.append(MATERIALS["Fixed silver"])
    for face in panel.data.polygons:
        face.material_index = face.index % 2

    handle_profile = [(-0.101, 0.451), (-0.101, 0.482), (-0.098, 0.493), (-0.090, 0.501), (-0.079, 0.504),
                      (0.079, 0.504), (0.090, 0.501), (0.098, 0.493), (0.101, 0.482), (0.101, 0.451)]
    for y in (-0.127, 0.136):
        tube(group, "Rounded carry rail", [(x + dx, y, z) for dx, z in handle_profile],
             0.0085, "Light silver", bevel_resolution=1)
        for dx in (-0.101, 0.101):
            disc(group, "Raised silver foot", (x + dx, y, 0.026), 0.013, 0.040, "Light silver", sides=8)
            disc(group, "Rubber foot pad", (x + dx, y, 0.004), 0.015, 0.008, "Black rubber", sides=8)

    box(group, "Flush roof access latch", (x, 0.052, 0.472), (0.046, 0.027, 0.005), "Perforated aluminum", 0.003)
    box(group, "Top I/O recess", (x, -0.085, 0.472), (0.099, 0.027, 0.003), "Graphite detail", 0.002)
    for offset in (-0.030, -0.008):
        box(group, "Top USB opening", (x + offset, -0.085, 0.474), (0.013, 0.007, 0.0018), "Black rubber", 0.0008)
    disc(group, "Flush power button", (x + 0.025, -0.085, 0.474), 0.007, 0.0025, "Light silver", sides=12)
    display_panel(group, "Small white power light", ((0, 0, 0), 0), (x + 0.043, -0.085, 0.4745),
                  (0.005, 0.004, 0.0018), "Light silver")


def build_low_aluminum_desktop(group):
    x = 0.045
    box(group, "Recessed graphite desktop foot", (x, 0.010, 0.009),
        (0.218, 0.196, 0.018), "Black rubber", 0.017)
    box(group, "Recessed cooling band", (x, 0.010, 0.025),
        (0.247, 0.231, 0.033), "Perforated aluminum", 0.019)
    box(group, "Low rounded aluminum enclosure", (x, 0.010, 0.079),
        (0.270, 0.254, 0.090), "Brushed aluminum", 0.015)
    for offset in (-0.076, -0.031, 0.054):
        width = 0.051 if offset > 0 else 0.020
        box(group, "Recessed front port", (x + offset, -0.1175, 0.060),
            (width, 0.003, 0.007), "Black rubber", 0.0015)
    box(group, "Rear air outlet", (x, 0.138, 0.074), (0.196, 0.003, 0.044), "Black rubber", 0.004)
    for index in range(10):
        box(group, "Rear vent rib", (x + (index - 4.5) * 0.018, 0.140, 0.074),
            (0.003, 0.002, 0.034), "Perforated aluminum", 0.0008)
    display_panel(group, "Soft desktop status light", ((0, 0, 0), 0), (x + 0.103, -0.118, 0.060),
                  (0.005, 0.002, 0.004), "Light silver")


def build_slim_upright_2030(group):
    x = 0.038
    box(group, "Rubber base pad", (x, 0.012, 0.006), (0.143, 0.221, 0.012), "Black rubber", 0.008)
    box(group, "Wide weighted pedestal", (x, 0.012, 0.022), (0.161, 0.244, 0.026), "RGB trim", 0.010)
    box(group, "Book-shaped folded shell", (x, 0.008, 0.237), (0.107, 0.268, 0.414), "RGB case", 0.014)
    box(group, "Spine-side shoulder", (x + 0.046, 0.009, 0.233),
        (0.016, 0.245, 0.389), "RGB trim", 0.006)
    # Follow the rounded corner with a cooling strip that reads from the front and above.
    spine = x + 0.026
    channel = [(-0.127, 0.091), (-0.127, 0.425), (-0.123, 0.434), (-0.114, 0.445), (0.112, 0.445)]
    vertices = [(spine + side * 0.012, y, z) for y, z in channel for side in (-1, 1)]
    slot = mesh_object(group, "Continuous wraparound vent", vertices,
                       [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(channel) - 1)], "Black rubber")
    shell = slot.modifiers.new("Cooling strip thickness", "SOLIDIFY")
    shell.thickness = 0.002
    for z in (0.184, 0.230, 0.276, 0.322, 0.368, 0.414):
        box(group, "Front spine vent ribs", (spine, -0.129, z), (0.021, 0.003, 0.003), "RGB trim detail")
    for y in (-0.087, -0.048, -0.009, 0.030, 0.069, 0.108):
        box(group, "Roof spine vent ribs", (spine, y, 0.446), (0.021, 0.003, 0.003), "RGB trim detail")
    for z in (0.079, 0.105):
        box(group, "Vertical front I/O port", (x - 0.019, -0.128, z),
            (0.008, 0.003, 0.014), "Black rubber", 0.0015)
    display_panel(group, "Slim upright status light", ((0, 0, 0), 0), (x - 0.019, -0.129, 0.150),
                  (0.005, 0.002, 0.016), "Indicator mint")


def build_sculpted_workstation_2030(group):
    x = 0.045
    box(group, "Wide recessed plinth", (x, 0.005, 0.020),
        (0.222, 0.305, 0.028), "RGB trim", 0.012)
    for side in (-1, 1):
        box(group, "Isolating rubber runner", (x + side * 0.076, 0.006, 0.005),
            (0.029, 0.270, 0.010), "Black rubber", 0.004)

    box(group, "Recessed cooling core", (x, 0.008, 0.215),
        (0.169, 0.319, 0.365), "Black rubber", 0.015)
    shoulders = [
        (0.034, 0.072, -0.143, 0.152, 0.017, 0.072),
        (0.060, 0.100, -0.165, 0.174, 0.020, 0.079),
        (0.275, 0.104, -0.170, 0.179, 0.025, 0.079),
        (0.356, 0.098, -0.165, 0.172, 0.026, 0.077),
        (0.399, 0.076, -0.151, 0.152, 0.025, 0.073),
        (0.420, 0.049, -0.128, 0.128, 0.019, 0.068),
    ]
    for side in (-1, 1):
        contours = [
            [(px + x + side * offset, y, z) for px, y, z in ring(width, front, back, corner, height)]
            for height, width, front, back, corner, offset in shoulders
        ]
        loft(group, "Rounded workstation shoulder", contours, "RGB case")

    for index in range(11):
        box(group, "Front cooling louver", (x, -0.153, 0.098 + index * 0.025),
            (0.050, 0.005, 0.007), "RGB trim", 0.0013)
    for index in range(10):
        box(group, "Roof cooling louver", (x, -0.126 + index * 0.028, 0.3985),
            (0.050, 0.008, 0.004), "RGB trim", 0.0013)
    box(group, "Front control inset", (x, -0.153, 0.059), (0.054, 0.004, 0.035), "Graphite detail", 0.003)
    for dx in (-0.013, 0.013):
        box(group, "Front workstation port", (x + dx, -0.155, 0.059),
            (0.016, 0.003, 0.007), "Black rubber", 0.0012)
    box(group, "Rear recessed connection panel", (x, 0.168, 0.142),
        (0.051, 0.005, 0.112), "Graphite detail", 0.004)
    for z in (0.125, 0.148, 0.171):
        box(group, "Rear workstation port", (x, 0.171, z), (0.031, 0.002, 0.010), "Black rubber", 0.0015)
    display_panel(group, "Low white workstation indicator", ((0, 0, 0), 0), (x, -0.155, 0.040),
                  (0.024, 0.002, 0.004), "Light silver")


def build_rgb_monitor(group):
    for direction in (-1, 1):
        beam(group, "Angled stand foot", (0.015 * direction, 0.038, 0.028),
             (0.130 * direction, -0.070, 0.012), (0.025, 0.019), "RGB trim")
        box(group, "Stand pad", (0.130 * direction, -0.070, 0.005),
            (0.027, 0.026, 0.010), "Black rubber", 0.002)
    box(group, "Inward raked support", (0, 0.051, 0.116), (0.053, 0.054, 0.219), "RGB trim", 0.008,
        rotation=(math.radians(8), 0, 0))
    face = ((0, 0.008, 0.316), math.radians(-3))
    framed_box(group, "Slim widescreen housing", face, (0, 0.009, 0),
               (0.602, 0.029, 0.355), "RGB case", 0.005)
    framed_box(group, "Rear electronics bulge", face, (0, 0.031, -0.027),
               (0.412, 0.021, 0.200), "RGB trim detail", 0.006)
    flat_screen(group, face, -0.006, 0.576, 0.324, "RGB desktop image", 0.003)
    display_panel(group, "Display pilot light", face, (0.266, -0.0066, -0.168),
                  (0.006, 0.0018, 0.004), "Indicator mint")


def build_rgb_ultrawide(group):
    # Offset the longer panel away from the tower while keeping the common snap.
    x, z = -0.065, 0.339
    segments = 14
    width, height = 0.710, 0.318
    panel_width = 0.682
    panel_height = panel_width * 9 / 21

    def point(u, v, span, rise, depth):
        dx = span * (u - 0.5)
        return (x + dx, depth - 0.047 * (2 * dx / width) ** 2, z + rise * (v - 0.5))

    uvs = [(i / segments, v) for v in (0, 1) for i in range(segments + 1)]
    row = segments + 1
    strips = [(i, i + 1, row + i + 1, row + i) for i in range(segments)]
    perimeter = [*range(row), *range(2 * row - 1, row - 1, -1)]
    front = [point(u, v, width, height, -0.038) for u, v in uvs]
    aperture = [point(u, v, panel_width, panel_height, -0.038) for u, v in uvs]
    rear = [point(u, v, width, height, -0.008) for u, v in uvs]
    rim_start, rear_start = len(uvs), 2 * len(uvs)
    faces = []
    for index, start in enumerate(perimeter):
        end = perimeter[(index + 1) % len(perimeter)]
        faces.append((start, end, end + rim_start, start + rim_start))
        faces.append((start, start + rear_start, end + rear_start, end))
    faces.extend(tuple(index + rear_start for index in reversed(strip)) for strip in strips)
    enclosure = mesh_object(group, "Curved screen housing", front + aperture + rear, faces, "RGB case")
    for face in enclosure.data.polygons:
        face.use_smooth = face.index >= 2 * len(perimeter)

    panel = mesh_object(group, "Curved LCD panel",
                        [point(u, v, panel_width, panel_height, -0.037) for u, v in uvs],
                        strips, "RGB desktop image")
    panel["export_part"] = "screen"
    texture = panel.data.uv_layers.new(name="Ultrawide LCD screen")
    for face in panel.data.polygons:
        face.use_smooth = True
        for index in face.loop_indices:
            texture.data[index].uv = uvs[panel.data.loops[index].vertex_index]

    box(group, "Broad stand foot", (x, 0.009, 0.010), (0.260, 0.171, 0.020), "RGB trim", 0.009)
    box(group, "Low stand riser", (x, 0.048, 0.106), (0.073, 0.046, 0.184), "RGB trim", 0.005)
    box(group, "Rear mount cover", (x, 0.011, 0.286), (0.176, 0.039, 0.168), "RGB case", 0.010)
    beam(group, "Screen support joint", (x, 0.048, 0.159), (x, 0.026, 0.254), (0.058, 0.036), "RGB trim")
    led_x = 0.252
    led_y = point(0.5 + led_x / width, 0, width, height, -0.039)[1]
    display_panel(group, "Ultrawide power light", ((x, 0, z), 0),
                  (led_x, led_y, -0.153), (0.009, 0.004, 0.003), "Indicator mint")


def build_rgb_reference_monitor(group):
    x = -0.034
    face = ((x, -0.008, 0.368), 0)
    box(group, "Silver stand plinth", (x, 0.008, 0.013), (0.184, 0.218, 0.026), "Perforated aluminum", 0.012)
    box(group, "Stand plinth insert", (x, 0.034, 0.024), (0.156, 0.150, 0.007), "Perforated aluminum", 0.006)
    box(group, "Wide hinged stand", (x, 0.060, 0.164), (0.084, 0.048, 0.276),
        "Perforated aluminum", 0.009, rotation=(math.radians(-1.7), 0, 0))
    disc(group, "Round tilt joint", (x, 0.048, 0.325), 0.055, 0.049, "Light silver", math.pi / 2, sides=16)
    framed_box(group, "Deep machined aluminum housing", face, (0, 0.029, 0),
               (0.623, 0.065, 0.365), "Brushed aluminum", 0.012)
    framed_box(group, "Dark display gasket", face, (0, -0.004, 0),
               (0.604, 0.008, 0.346), "Black rubber", 0.004)
    flat_screen(group, face, -0.009, 0.590, 0.332, "RGB desktop image")
    framed_box(group, "Recessed rear vent field", face, (0, 0.062, 0),
               (0.516, 0.009, 0.269), "Fixed silver", 0.004)
    for row in range(7):
        for column in range(12 - row % 2):
            dx = (column - (11 - row % 2) / 2) * 0.041
            dz = (row - 3) * 0.035
            if abs(dx) < 0.065 and abs(dz + 0.043) < 0.065:
                continue
            disc(group, "Rear vent recess", (x + dx, 0.059, 0.368 + dz), 0.0085, 0.0024,
                 "Graphite detail", math.pi / 2, sides=8)
    display_panel(group, "Reference display power light", face, (0.273, -0.0085, -0.171),
                  (0.005, 0.002, 0.003), "Light silver")


def build_rgb_studio_monitor(group):
    x = -0.020
    face = ((x, -0.014, 0.359), 0)
    framed_box(group, "Graphite studio display housing", face, (0, 0.024, 0),
               (0.548, 0.062, 0.356), "RGB case", 0.007)
    framed_box(group, "Matte display gasket", face, (0, -0.006, 0),
               (0.530, 0.005, 0.335), "Black rubber", 0.002)
    flat_screen(group, face, -0.010, 0.516, 0.3225, "RGB desktop image")

    # The side panels taper toward the controls so the screen remains legible from above.
    hood_points = [
        (-0.272, -0.018, 0.536), (0.272, -0.018, 0.536),
        (-0.280, -0.101, 0.529), (0.280, -0.101, 0.529),
        (-0.272, -0.018, 0.201), (0.272, -0.018, 0.201),
        (-0.280, -0.052, 0.212), (0.280, -0.052, 0.212),
    ]
    hood = mesh_object(group, "Wraparound glare hood", hood_points,
                       [(0, 2, 3, 1), (0, 4, 6, 2), (1, 3, 7, 5)], "RGB case", (x, 0, 0))
    hood.data.materials.append(MATERIALS["Black rubber"])
    shell = hood.modifiers.new("Matte-lined hood walls", "SOLIDIFY")
    shell.thickness = 0.007
    shell.offset = 0
    shell.material_offset = 1

    box(group, "Wide rounded rectangular stand foot", (x, 0.002, 0.011), (0.228, 0.188, 0.022),
        "RGB trim", 0.014)
    box(group, "Square stand post", (x, 0.060, 0.139), (0.065, 0.048, 0.242), "RGB trim", 0.006)
    box(group, "Projection hinge block", (x, 0.047, 0.262), (0.137, 0.070, 0.077), "RGB trim", 0.008)
    for dx in (-0.137, 0.137):
        box(group, "Upper rear cooling slot", (x + dx, 0.042, 0.479), (0.155, 0.004, 0.009),
            "Black rubber", 0.001)
    for dx in (0.159, 0.179, 0.199, 0.219):
        framed_box(group, "Calibration control", face, (dx, -0.008, -0.169),
                   (0.011, 0.004, 0.006), "RGB trim detail", 0.001)
    display_panel(group, "Studio monitor power light", face, (0.244, -0.010, -0.169),
                  (0.006, 0.002, 0.004), "Indicator mint")


def build_rgb_dual_widescreens(group):
    # Keep the full assembly behind the tower, with a common monitor snap.
    center = -.032
    box(group, "Weighted shared crossbar foot", (center, .258, .012), (.256, .092, .024), "RGB trim", .009)
    box(group, "Dual arm post", (center, .273, .142), (.046, .034, .250), "RGB trim", .006)
    for side in (-1, 1):
        x = center + side * .205
        elbow = center + side * .114
        frame = ((x, .240, .371), (-.035, 0, -side * math.radians(7.5)))
        framed_box(group, "Matching slim widescreen shell", frame, (0, .009, 0),
                   (.397, .025, .229), "RGB case", .005)
        framed_box(group, "Rear electronics housing", frame, (0, .024, -.013),
                   (.233, .012, .119), "RGB trim detail", .004)
        framed_box(group, "Mounting plate", frame, (0, .035, -.011),
                   (.062, .021, .050), "RGB trim", .004)
        beam(group, "Dual arm inner link", (center, .273, .257), (elbow, .286, .339),
             (.029, .018), "RGB trim")
        beam(group, "Dual arm outer link", (elbow, .286, .339), (x, .274, .36),
             (.026, .017), "RGB trim")
        disc(group, "Articulated hinge cap", (elbow, .295, .339), .017, .009,
             "Graphite detail", math.pi / 2)
        flat_screen(group, frame, -.0048, .379, .2131875, "RGB desktop image", .0015)
        if side == -1:
            flat_screen(group, frame, -.007, .379, .2131875, "Stacked display activity", .0015,
                        part="upper_screen")
        display_panel(group, "Widescreen power indicator", frame, (.173, -.0052, -.109),
                      (.006, .002, .003), "Indicator mint")


def build_stacked_display_2030(group):
    x = -0.019
    box(group, "Shared wide weighted foot", (x, 0.026, 0.012), (0.235, 0.201, 0.024),
        "RGB trim", 0.011)
    box(group, "Tall shared support column", (x, 0.082, 0.285), (0.056, 0.045, 0.532),
        "RGB trim", 0.007)
    lower = ((x, -0.005, 0.260), math.radians(-4))
    upper = ((x, 0.019, 0.548), math.radians(10))
    for frame in (lower, upper):
        framed_box(group, "Slim stacked display housing", frame, (0, 0.008, 0),
                   (0.462, 0.028, 0.268), "RGB case", 0.005)
        framed_box(group, "Rounded rear electronics cover", frame, (0, 0.024, 0),
                   (0.300, 0.019, 0.148), "RGB case", 0.005)
        framed_box(group, "Tilt pivot joint", frame, (0, 0.049, 0),
                   (0.087, 0.051, 0.064), "RGB trim", 0.007)
        flat_screen(group, frame, -0.0065, 0.444, 0.24975, "RGB desktop image")
    flat_screen(group, upper, -0.0085, 0.444, 0.24975, "Stacked display activity", part="upper_screen")
    display_panel(group, "Shared stacked display status light", lower, (0.206, -0.007, -0.129),
                  (0.006, 0.0018, 0.004), "Indicator mint")


def build_arm_widescreen_2030(group):
    face = ((-0.024, 0.006, 0.352), math.radians(-4))
    framed_box(group, "Thin suspended widescreen", face, (0, 0.006, 0),
               (0.617, 0.022, 0.348), "Brushed aluminum", 0.004)
    framed_box(group, "Narrow dark bezel", face, (0, -0.005, 0),
               (0.606, 0.003, 0.335), "Black rubber", 0.0012)
    flat_screen(group, face, -0.0070, 0.590, 0.331875, "RGB desktop image")
    framed_box(group, "Shallow VESA mounting block", face, (0, 0.029, 0),
               (0.088, 0.030, 0.081), "Perforated aluminum", 0.005)

    base = (-0.197, 0.062, 0.030)
    shoulder = (-0.198, 0.071, 0.082)
    elbow = (-0.247, 0.133, 0.192)
    wrist = (-0.043, 0.075, 0.329)
    box(group, "Offset arm counterweight foot", (base[0], 0.057, 0.012), (0.232, 0.187, 0.024),
        "Perforated aluminum", 0.012)
    disc(group, "Base swivel", base, 0.036, 0.026, "RGB trim detail", sides=12)
    beam(group, "Short arm pedestal", base, shoulder, (0.043, 0.038), "Perforated aluminum")
    beam(group, "Lower swing arm", shoulder, elbow, (0.035, 0.031), "Perforated aluminum")
    beam(group, "Upper cantilever arm", elbow, wrist, (0.031, 0.030), "Perforated aluminum")
    beam(group, "Wrist to display mount", wrist, (-0.024, 0.030, 0.352),
         (0.029, 0.028), "Perforated aluminum")
    for position in (shoulder, elbow, wrist):
        disc(group, "Visible arm hinge cap", position, 0.025, 0.023, "Light silver", sides=10)
    display_panel(group, "Widescreen power indicator", face, (0.282, -0.0069, -0.171),
                  (0.006, 0.0018, 0.004), "Light silver")


def build_low_twin_foot_display_2030(group):
    x = -0.025
    face = ((x, 0.022, 0.230), math.radians(-6))
    framed_box(group, "Low widescreen housing", face, (0, 0.015, 0),
               (0.612, 0.042, 0.364), "RGB case", 0.006)
    framed_box(group, "Thin inset bezel gasket", face, (0, -0.007, 0.002),
               (0.596, 0.006, 0.345), "Black rubber", 0.002)
    flat_screen(group, face, -0.0108, 0.582, 0.327375, "RGB desktop image", center_z=0.002)
    framed_box(group, "Recessed back electronics cover", face, (0, 0.039, -0.031),
               (0.431, 0.022, 0.205), "RGB case", 0.007)
    framed_box(group, "Rear cooling seam", face, (0, 0.051, 0.025),
               (0.355, 0.004, 0.008), "RGB trim detail", 0.002)

    for side in (-1, 1):
        foot_x = x + side * 0.232
        box(group, "Low foot rubber sole", (foot_x, 0.002, 0.0035), (0.079, 0.141, 0.007),
            "Black rubber", 0.006)
        plinth = loft(group, "Broad low display foot", [
            ring(0.078, -0.069, 0.073, 0.012, 0.004),
            ring(0.082, -0.071, 0.075, 0.014, 0.010),
            ring(0.070, -0.057, 0.069, 0.011, 0.017),
        ], "Perforated aluminum")
        plinth.location.x = foot_x
        beam(group, "Short sloped foot bracket", (foot_x, 0.032, 0.014),
             (x + side * 0.218, 0.023, 0.066), (0.042, 0.032), "Perforated aluminum")

    display_panel(group, "Twin-foot display status pin", face, (0.278, -0.008, -0.174),
                  (0.006, 0.0022, 0.003), "Indicator mint")


def build_rgb_keyboard(group):
    frame = ((0, 0, 0.009), math.radians(1.4))
    framed_box(group, "Compact keyboard case", frame, (0, 0, 0), (0.342, 0.137, 0.013), "RGB case", 0.004)
    framed_box(group, "Dark key plate", frame, (0, 0, 0.007), (0.328, 0.125, 0.005), "RGB trim detail", 0.0025)
    functions = [(i + 0.28 * (i // 4), 1) for i in range(12)]
    key_grid(group, frame, "Function keys", [functions], -0.152, 0.052, 0.0182, 0.009,
             "RGB case detail", 0.0115, 0.0034)
    main_rows = [[(i, 1) for i in range(12)] for _ in range(4)]
    main_rows.append([(0, 1), (1, 1), (2, 1), (5.5, 6), (9, 1), (10, 1), (11, 1)])
    key_grid(group, frame, "Main keys", main_rows, -0.152, 0.033, 0.0182, 0.019,
             "RGB case detail", 0.0115, 0.0034)
    key_grid(group, frame, "Navigation and arrow keys",
             [[(0, 1), (1, 1), (2, 1)], [(0, 1), (1, 1), (2, 1)], [], [(1, 1)], [(0, 1), (1, 1), (2, 1)]],
             0.103, 0.033, 0.0184, 0.019, "RGB case detail", 0.0115, 0.0034)
    display_panel(group, "Left keyboard light bar", frame, (-0.085, -0.068, 0.001),
                  (0.150, 0.002, 0.0024), "RGB cyan")
    display_panel(group, "Right keyboard light bar", frame, (0.085, -0.068, 0.001),
                  (0.150, 0.002, 0.0024), "RGB violet")


def build_rgb_mechanical_keyboard(group):
    frame = ((0, 0, 0.011), math.radians(2))
    framed_box(group, "Sculpted full-width mechanical case", frame, (0, 0, 0),
               (0.434, 0.157, 0.016), "RGB case", 0.005)
    framed_box(group, "Recessed keyboard deck", frame, (0, -0.001, 0.008),
               (0.414, 0.140, 0.004), "Graphite detail", 0.003)
    full_size_keycaps(group, frame, "Workstation keys", 0.013, 0.006, 0.019)
    disc(group, "Volume encoder", (0.183, 0.059, 0.024),
         0.010, 0.008, "Fixed silver", sides=12)
    for x in (-0.170, 0.170):
        box(group, "Rubber support foot", (x, 0.055, 0.003),
            (0.024, 0.022, 0.006), "Black rubber", 0.002)
    for x, length, material in ((-0.108, 0.184, "RGB cyan"), (0.112, 0.172, "RGB violet")):
        display_panel(group, "Mechanical front light", frame, (x, -0.0775, -0.0005),
                      (length, 0.004, 0.0032), material)


def build_rgb_split_keyboard(group):
    shell_outline = [(-0.069, -0.038), (-0.050, -0.054), (-0.019, -0.066),
                     (0.051, -0.066), (0.072, -0.053), (0.072, 0.054),
                     (0.063, 0.063), (-0.060, 0.063), (-0.072, 0.054)]
    column_keys = [(column, 1) for column in range(6)]
    for side, light in ((-1, "RGB cyan"), (1, "RGB violet")):
        frame = ((side * 0.101, 0, 0), (0, 0, math.radians(side * 13)))
        outline = shell_outline if side == -1 else [(-x, y) for x, y in reversed(shell_outline)]
        pod = loft(group, "Independent split keyboard housing", [
            [(x * scale, y * scale, height) for x, y in outline]
            for scale, height in ((0.93, 0), (1, 0.006), (0.97, 0.015))
        ], "RGB case")
        pod.location, pod.rotation_euler = frame
        framed_box(group, "Inset split keyboard plate", frame, (0, 0.013, 0.015),
                   (0.128, 0.087, 0.003), "Charcoal key well", 0.0015)
        key_grid(group, frame, "Column-layout key", [column_keys] * 4, -0.048, 0.042,
                 0.0192, 0.018, "Workstation keys", 0.020, 0.005)
        for index in range(3):
            framed_box(group, "Inner thumb key", frame, (-side * (0.015 + index * 0.019), -0.038 - index * 0.004, 0.018),
                       (0.016, 0.018, 0.005), "Fixed silver" if index == 1 else "Workstation keys", 0.001)
        display_panel(group, "Split keyboard status strip", frame, (-side * 0.015, -0.064, 0.009),
                      (0.047, 0.003, 0.0025), light)


def build_rgb_compact_mechanical_keyboard(group):
    frame = ((0, 0, 0.0085), math.radians(1.2))
    framed_box(group, "Compact mechanical shell", frame, (0, 0, 0),
               (0.292, 0.106, 0.014), "RGB case", 0.004)
    framed_box(group, "Inset switch plate", frame, (0, 0, 0.0075),
               (0.279, 0.093, 0.003), "Charcoal key well", 0.002)

    # The nav keys share the main block. The lower rows also make room for the arrow cluster.
    rows = (
        (1,) * 13 + (2, 1),
        (1.5,) + (1,) * 12 + (1.5, 1),
        (1.75,) + (1,) * 11 + (2.25, 1),
        (2.25,) + (1,) * 10 + (1.75, 1, 1),
        (1.25, 1.25, 1.25, 6.25, 1, 1, 1, 1, 1, 1),
    )
    pitch = 0.017
    for row_index, widths in enumerate(rows):
        edge = -sum(widths) * pitch / 2
        for column, width in enumerate(widths):
            material = "Frosted ivory"
            if row_index == 0 and column == 0:
                material = "Muted red control"
            elif (row_index == 3 and column == len(widths) - 2) or (row_index == 4 and column >= 7):
                material = "Graphite detail"
            elif column == len(widths) - 1 or width != 1:
                material = "Light silver" if width < 6 else "Frosted ivory"
            framed_box(group, "Compact 65% keycap", frame,
                       (edge + width * pitch / 2, 0.035 - row_index * 0.0175, 0.011),
                       (width * pitch - 0.0018, 0.0157, 0.0048), material)
            edge += width * pitch

    display_panel(group, "Compact cyan front light", frame, (0, -0.0538, 0),
                  (0.164, 0.003, 0.0024), "RGB cyan")


def keyboard_2030_typing_keys(group, frame, center, pitch, height, thickness, material):
    rows = (
        (1,) * 13 + (2, 1),
        (1.5,) + (1,) * 12 + (1.5, 1),
        (1.75,) + (1,) * 11 + (2.25, 1),
        (2.25,) + (1,) * 10 + (1.75, 1, 1),
        (1.25, 1.25, 1.25, 6.25, 1, 1, 1, 1, 1, 1),
    )
    for index, widths in enumerate(rows):
        edge = center[0] - sum(widths) * pitch[0] / 2
        for width in widths:
            framed_box(group, "Shallow typing key", frame,
                       (edge + width * pitch[0] / 2, center[1] - index * pitch[1], height),
                       (width * pitch[0] - 0.0018, pitch[1] - 0.0018, thickness), material)
            edge += width * pitch[0]


def build_shortcut_strip_keyboard_2030(group):
    frame = ((0, 0, 0.0078), math.radians(1.3))
    framed_box(group, "Shallow aluminum shell", frame, (0, 0, 0),
               (0.378, 0.128, 0.0125), "Brushed aluminum", 0.004)
    framed_box(group, "Recessed keyboard deck", frame, (0, -0.012, 0.0068),
               (0.356, 0.094, 0.0018), "Fixed silver", 0.0015)
    keyboard_2030_typing_keys(group, frame, (0, 0.022), (0.0214, 0.0182), 0.0090, 0.0026, "Frosted ivory")
    framed_box(group, "Full-width glass shortcut strip", frame, (0, 0.046, 0.007),
               (0.354, 0.019, 0.003), "RGB trim", 0.0025)
    for index in range(10):
        x = (index - 4.5) * 0.031
        display_panel(group, "Shortcut strip icon", frame, (x, 0.046, 0.0088),
                      (0.011, 0.004, 0.0008), "Indicator mint" if index in (0, 9) else "Light silver")
    for x in (-0.154, 0.154):
        box(group, "Thin rubber rail", (x, -0.021, 0.002),
            (0.033, 0.067, 0.004), "Black rubber", 0.0018)


def build_left_control_deck_2030(group):
    frame = ((0, 0, 0.0105), math.radians(1.2))
    framed_box(group, "Left control deck keyboard shell", frame, (0, 0, 0),
               (0.430, 0.146, 0.017), "RGB case", 0.005)
    framed_box(group, "Offset typing well", frame, (0.059, 0, 0.0088),
               (0.297, 0.108, 0.0026), "Charcoal key well", 0.002)
    keyboard_2030_typing_keys(group, frame, (0.059, 0.041), (0.0175, 0.0205), 0.0120, 0.0040, "Workstation keys")
    framed_box(group, "Inset panel for left controls", frame, (-0.150, 0, 0.009),
               (0.102, 0.125, 0.0048), "RGB trim", 0.004)
    for x in (-0.177, -0.124):
        disc(group, "Metal control dial", (x, 0.035, 0.028),
             0.015, 0.013, "Fixed silver", sides=12)
        framed_box(group, "Dark dial index", frame, (x, 0.043, 0.023),
                   (0.003, 0.005, 0.0018), "Graphite detail", 0.0005)
    for row in range(3):
        for column in range(3):
            x = -0.177 + column * 0.027
            y = 0.005 - row * 0.021
            framed_box(group, "Square left macro button", frame, (x, y, 0.0135),
                       (0.018, 0.016, 0.005), "Graphite detail", 0.0017)
            if row == 0 or column == 1:
                display_panel(group, "Macro key status mark", frame, (x, y, 0.0162),
                              (0.007, 0.003, 0.0007), "RGB violet" if column == 1 else "Indicator mint")
    for x in (-0.161, 0.159):
        box(group, "Control deck rubber foot", (x, 0.043, 0.0025),
            (0.042, 0.026, 0.005), "Black rubber", 0.001)


def build_ergonomic_keyboard_2030(group):
    outline = [(-0.192, -0.071), (-0.112, -0.074), (-0.055, -0.066), (0, -0.044),
               (0.055, -0.066), (0.112, -0.074), (0.192, -0.071), (0.208, -0.055),
               (0.196, 0.045), (0.179, 0.065), (0.108, 0.073), (0, 0.061),
               (-0.108, 0.073), (-0.179, 0.065), (-0.196, 0.045), (-0.208, -0.055)]
    loft(group, "Continuous sculpted shell", [
        [(x * scale, y * scale, height) for x, y in outline]
        for scale, height in ((0.94, 0), (1, 0.006), (0.98, 0.012))
    ], "Sage plastic")

    seven_keys = [(column, 1) for column in range(7)]
    for side in (-1, 1):
        frame = ((side * 0.098, 0.016, 0.018),
                 (0, math.radians(side * 7), math.radians(side * 9)))
        framed_box(group, "Tented key well", frame, (0, 0.004, -0.004),
                   (0.153, 0.088, 0.012), "Sage plastic", 0.004)
        if side < 0:
            thumb_row = [(0, 1), (1, 1), (2, 1), (4.5, 3)]
        else:
            thumb_row = [(1.5, 3), (4, 1), (5, 1), (6, 1)]
        key_grid(group, frame, "Low split keys", [seven_keys] * 4 + [thumb_row],
                 -0.057, 0.034, 0.019, 0.015, "Frosted ivory", 0.004, 0.0046)

        palm_outline = [(0.045, -0.045), (0.072, -0.065), (0.113, -0.071), (0.181, -0.066),
                        (0.195, -0.055), (0.189, -0.027), (0.173, -0.022), (0.073, -0.032)]
        if side < 0:
            palm_outline.reverse()
        loft(group, "Integrated palm pad", [
            [(side * (0.119 + (x - 0.119) * scale), -0.048 + (y + 0.048) * scale, height)
             for x, y in palm_outline]
            for scale, height in ((1, 0.011), (0.93, 0.016), (0.87, 0.018))
        ], "RGB trim")

    box(group, "Center status recess", (0, 0.035, 0.0125), (0.019, 0.018, 0.004), "Graphite detail", 0.002)
    display_panel(group, "Center power status", ((0, 0.035, 0.015), 0), (0, 0, 0),
                  (0.008, 0.003, 0.0007), "Indicator mint")


def build_rgb_mouse(group):
    outline = [(0.019, -0.055), (0.030, -0.037), (0.034, -0.012), (0.032, 0.023),
               (0.026, 0.056), (-0.026, 0.056), (-0.030, 0.021), (-0.035, -0.009),
               (-0.032, -0.036), (-0.019, -0.055)]

    def contour(scale, height, shift=0):
        return [(x * scale, y * scale + shift, height) for x, y in outline]

    loft(group, "Mouse base", [contour(0.90, 0), contour(1, 0.009)], "Black rubber")
    loft(group, "Angled mouse shell", [contour(1, 0.009), contour(0.93, 0.021, 0.001),
                                        contour(0.72, 0.032, 0.002)], "RGB case")
    box(group, "Mouse scroll wheel", (0, 0.031, 0.031), (0.009, 0.015, 0.009), "RGB trim detail", 0.0025)
    box(group, "Mouse switch seam", (0, 0.038, 0.028), (0.002, 0.030, 0.004), "Black rubber")
    box(group, "Mouse side switches", (-0.031, 0.008, 0.020), (0.006, 0.025, 0.004), "RGB trim detail", 0.001)
    for x, color in ((-0.011, "RGB cyan"), (0.011, "RGB violet")):
        display_panel(group, "Mouse heel light", ((0, 0, 0), 0), (x, -0.0545, 0.012),
                      (0.020, 0.002, 0.003), color)


def build_rgb_honeycomb_mouse(group):
    panel_back, row_pitch, row_count = -0.047, 0.011, 5
    panel_half = 0.022

    def palm_height(y):
        return 0.035 - 3.5 * (y + 0.008) ** 2

    # Each cross section records the outer edges and crest. The palm sections leave a gap for the vent panel.
    profile = [(-0.055, 0.016, 0.015, 0.015, 0)]
    for index in range(2 * row_count + 1):
        y = panel_back + index * row_pitch / 2
        crest = palm_height(y)
        profile.append((y, 0.035 - 5.2 * (y + 0.008) ** 2, crest - 0.005, crest, panel_half))
    profile.extend(((0.025, 0.033, 0.023, 0.029, 0), (0.045, 0.029, 0.017, 0.022, 0),
                    (0.055, 0.021, 0.014, 0.014, 0)))
    perimeter = [(width, y, side) for y, width, side, _, _ in profile]
    perimeter += [(-x, y, z) for x, y, z in reversed(perimeter)]
    loft(group, "Rounded mouse side shell", [
        [(x * scale, y * scale, height if height is not None else z) for x, y, z in perimeter]
        for scale, height in ((0.88, 0.002), (1, 0.009), (1, None))
    ], "Off-white laminate", cap_end=False)
    loft(group, "Dark mouse underside", [
        [(x * scale, y * scale, height) for x, y, _ in perimeter]
        for scale, height in ((0.83, 0), (0.93, 0.005))
    ], "Black rubber")

    vertices, faces = [], []

    def add_face(points):
        start = len(vertices)
        vertices.extend(points)
        faces.append(tuple(range(start, len(vertices))))

    for previous, following in zip(profile, profile[1:]):
        y0, w0, side0, top0, inner0 = previous
        y1, w1, side1, top1, inner1 = following
        add_face([(-w0, y0, side0), (-inner0, y0, top0), (-inner1, y1, top1), (-w1, y1, side1)])
        add_face([(inner0, y0, top0), (w0, y0, side0), (w1, y1, side1), (inner1, y1, top1)])
        if inner0 != inner1:
            bridge = [(-inner0, y0, top0), (inner0, y0, top0), (inner1, y1, top1), (-inner1, y1, top1)]
            add_face(bridge[1:] if inner0 == 0 else bridge[:3])

    for row in range(row_count):
        y = panel_back + (row + 0.5) * row_pitch
        columns, pitch = 3 - row % 2, 0.014
        for column in range(columns):
            x = (column - (columns - 1) / 2) * pitch
            left = -panel_half if column == 0 else x - pitch / 2
            right = panel_half if column == columns - 1 else x + pitch / 2
            bottom, top = y - row_pitch / 2, y + row_pitch / 2
            border = [(right, y), (right, top), (left, top), (left, y), (left, bottom), (right, bottom)]
            opening = [(x + 0.0048 * math.cos(index * math.tau / 6),
                        y + 0.0048 * math.sin(index * math.tau / 6)) for index in range(6)]
            start = len(vertices)
            for points, sink in ((border, 0), (opening, 0), (opening, 0.003)):
                vertices.extend((px, py, palm_height(py) - sink) for px, py in points)
            for index in range(6):
                following = (index + 1) % 6
                faces.append((start + index, start + following, start + following + 6, start + index + 6))
                faces.append((start + index + 6, start + following + 6, start + following + 12, start + index + 12))
    mesh_object(group, "Open hexagonal palm shell", vertices, faces, "Off-white laminate")
    box(group, "Dark interior beneath vents", (0, -0.020, 0.020), (0.047, 0.055, 0.003), "Black rubber", 0.001)
    box(group, "Front click separation", (0, 0.038, 0.024), (0.0024, 0.029, 0.0026),
        "Black rubber", 0.0005, (math.radians(-25), 0, 0))
    box(group, "Rubber scroll wheel", (0, 0.025, 0.029), (0.009, 0.015, 0.009), "Graphite detail", 0.0025)
    display_panel(group, "Honeycomb mouse heel light", ((0, 0, 0), 0), (0, -0.055, 0.010),
                  (0.020, 0.002, 0.003), "RGB violet")


def build_rgb_aluminum_trackpad(group):
    # Offset the broader device away from the keyboard without moving the shared mouse snap.
    frame = ((0.010, -0.005, 0.0062), math.radians(2))
    framed_box(group, "Low aluminum trackpad base", frame, (0, 0, 0),
               (0.122, 0.094, 0.008), "Brushed aluminum", 0.003)
    framed_box(group, "Frosted touch surface", frame, (0, 0, 0.004),
               (0.114, 0.086, 0.0024), "Frosted ivory", 0.0011)
    for x in (-0.040, 0.040):
        box(group, "Trackpad rubber foot", (0.010 + x, -0.029, 0.0015),
            (0.018, 0.020, 0.003), "Black rubber", 0.001)
    display_panel(group, "Trackpad status pin", frame, (0.046, 0.042, 0.0053),
                  (0.003, 0.0014, 0.0015), "Indicator mint")


def build_rgb_mmo_mouse(group):
    outline = [(0.023, -0.055), (0.040, -0.043), (0.050, -0.018), (0.049, 0.013),
               (0.042, 0.039), (0.031, 0.054), (-0.019, 0.054), (-0.033, 0.041),
               (-0.038, 0.013), (-0.035, -0.022), (-0.029, -0.044), (-0.012, -0.054)]
    center_x = 0.008

    def contour(scale, height):
        return [(center_x + (x - center_x) * scale, y * scale, height) for x, y in outline]

    loft(group, "Rubber glide base", [contour(0.91, 0), contour(0.98, 0.007)], "Black rubber")
    upper = [(center_x + (x - center_x) * 0.77, y * 0.86,
              0.032 - (0.009 if y > 0 else 0.005) * (abs(y) / 0.055) ** 2)
             for x, y in outline]
    loft(group, "Asymmetric MMO shell", [contour(0.98, 0.006), contour(1, 0.018), upper],
         "RGB case", cap_end=False)
    crown = len(upper)
    mesh_object(group, "Raised palm dome", upper + [(center_x, -0.003, 0.037)],
                [(index, (index + 1) % crown, crown) for index in range(crown)], "RGB case")

    shelf = [(-0.010, -0.047), (-0.007, 0.034), (-0.029, 0.040), (-0.044, 0.030),
             (-0.050, 0.010), (-0.051, -0.021), (-0.045, -0.038), (-0.030, -0.048)]
    loft(group, "Flared left thumb shelf", [
        [(x, y, 0.002) for x, y in shelf],
        [(x, y, 0.009 + (x + 0.051) * 0.15) for x, y in shelf],
    ], "Graphite detail")
    for y in (-0.025, -0.012, 0.001, 0.014):
        box(group, "Thumb rest grip ridge", (-0.043, y, 0.0105), (0.008, 0.003, 0.0016),
            "Black rubber", 0.0007, (0, math.radians(-8.5), 0))

    buttons = ((-0.030, 0.004, 0.024), (0, math.radians(-55), 0))
    framed_box(group, "Inset thumb button plate", buttons, (0, 0, 0),
               (0.023, 0.052, 0.004), "Black rubber", 0.0015)
    for row in range(3):
        for column in range(4):
            framed_box(group, "Raised thumb button", buttons,
                       ((row - 1) * 0.007, (column - 1.5) * 0.011, 0.0026),
                       (0.0055, 0.009, 0.0027), "Fixed silver", 0.00075)

    box(group, "Top click seam", (center_x, 0.041, 0.026), (0.0022, 0.025, 0.0025),
        "Black rubber", 0.0005, (math.radians(-27), 0, 0))
    box(group, "Rubber scroll wheel", (center_x, 0.026, 0.030), (0.010, 0.016, 0.009),
        "Graphite detail", 0.0025)
    box(group, "Profile selector", (center_x, 0.012, 0.034), (0.009, 0.007, 0.004),
        "Fixed silver", 0.001)
    display_panel(group, "MMO mouse rear status light", ((0, 0, 0), 0),
                  (0.004, -0.0545, 0.011), (0.019, 0.002, 0.003), "RGB violet")


def build_low_wedge_mouse_2030(group):
    outline = [(-0.027, -0.062), (0.027, -0.062), (0.037, -0.050), (0.037, -0.026),
               (0.030, 0.029), (0.023, 0.050), (0.015, 0.057), (-0.015, 0.057),
               (-0.023, 0.050), (-0.030, 0.029), (-0.037, -0.026), (-0.037, -0.050)]

    def top(y):
        return 0.021 - y * 0.15

    loft(group, "Low wedge glide base", [
        [(x * scale, y * scale, z) for x, y in outline]
        for scale, z in ((0.92, 0), (1, 0.006))
    ], "Black rubber")
    loft(group, "Tapered solid top", [
        [(x, y, 0.0055) for x, y in outline],
        [(x, y, top(y) - 0.004) for x, y in outline],
        [(x * 0.93, y * 0.955, top(y * 0.955)) for x, y in outline],
    ], "Charcoal metal")
    face = ((0, 0, 0.021), -math.atan(0.15))
    framed_box(group, "Transverse click seam", face, (0, 0.028, 0),
               (0.056, 0.0023, 0.0013), "Black rubber")
    framed_box(group, "Front button divider", face, (0, 0.040, 0),
               (0.0022, 0.026, 0.0014), "Black rubber")
    frame = ((0, 0.035, top(0.035)), -math.atan(0.15))
    framed_box(group, "Scroll wheel recess", frame, (0, 0, 0.0007),
               (0.013, 0.024, 0.0018), "Black rubber", 0.0008)
    wheel = disc(group, "Exposed silver scroll wheel", (0, 0.035, top(0.035) + 0.0015),
                 0.0077, 0.008, "Fixed silver", sides=12)
    wheel.rotation_euler.y = math.pi / 2
    display_panel(group, "Recessed heel status light", face, (0, -0.043, 0.0005),
                  (0.010, 0.0025, 0.001), "Indicator mint")


def build_thumb_trackball_2030(group):
    outline = [(-0.006, -0.062), (0.018, -0.061), (0.034, -0.052), (0.042, -0.033),
               (0.044, -0.005), (0.039, 0.026), (0.030, 0.049), (0.018, 0.058),
               (-0.007, 0.058), (-0.023, 0.045), (-0.042, 0.030), (-0.052, 0.012),
               (-0.051, -0.007), (-0.041, -0.023), (-0.020, -0.040)]
    crown = [(x * 0.88 + 0.002, y * 0.90, 0.025 - abs(y) * 0.16 + x * 0.13) for x, y in outline]
    loft(group, "Trackball rubber footing", [
        [(x * scale, y * scale, z) for x, y in outline]
        for scale, z in ((0.92, 0), (0.99, 0.006))
    ], "Black rubber")
    loft(group, "Swept thumb trackball housing", [
        [(x * 0.99, y * 0.99, 0.005) for x, y in outline],
        [(x, y, 0.013) for x, y in outline], crown,
    ], "Sage plastic", cap_end=False)
    center = len(crown)
    mesh_object(group, "Raised trackball palm grip", crown + [(0.016, -0.012, 0.031)],
                [(index, (index + 1) % center, center) for index in range(center)], "Sage plastic")

    ball_center = Vector((-0.026, 0.008, 0.025))
    tilt = math.radians(-22)
    rotation = Euler((0, tilt, 0)).to_matrix()
    for material, radius, span in (("Graphite detail", 0.024, 0.009), ("Fixed silver", 0.0226, 0.0032)):
        position = ball_center + rotation @ Vector((0, 0, -span / 2))
        socket = disc(group, "Tilted thumb socket", position, radius, span, material, sides=16)
        socket.rotation_euler.y = tilt
    radius, sides = 0.021, 16
    rings = []
    for latitude in (0, 24, 46, 68, 86):
        angle = math.radians(latitude)
        ring_radius = radius * math.cos(angle)
        rings.append([ball_center + rotation @ Vector((ring_radius * math.cos(2 * math.pi * index / sides),
                      ring_radius * math.sin(2 * math.pi * index / sides), radius * math.sin(angle)))
                      for index in range(sides)])
    ball = loft(group, "Offset amber thumb ball", rings, "Muted ochre")
    for face in ball.data.polygons:
        face.use_smooth = True

    buttons = ((0.010, 0.0295, 0.0224), (math.radians(-11.5), math.radians(-8.5), 0))
    for x in (-0.0115, 0.0115):
        framed_box(group, "Trackball click paddle", buttons, (x, 0, 0),
                   (0.0146, 0.021, 0.004), "Graphite detail", 0.0017)
    framed_box(group, "Trackball scroll roller", buttons, (0, -0.003, 0.0014),
               (0.007, 0.014, 0.005), "Fixed silver", 0.002)
    indicator = ((0.019, -0.036, 0.0238), (math.radians(17), math.radians(-5), 0))
    display_panel(group, "Trackball status light", indicator, (0, 0, 0), (0.008, 0.003, 0.001), "Indicator mint")


def build_round_puck_mouse_2030(group):
    sides = 16
    outline = [(math.cos(math.tau * index / sides), math.sin(math.tau * index / sides)) for index in range(sides)]
    loft(group, "Recessed rubber base", [
        [(x * radius, y * radius, height) for x, y in outline]
        for radius, height in ((0.0385, 0), (0.042, 0.003), (0.042, 0.005))
    ], "Black rubber")
    loft(group, "Beveled aluminum puck shell", [
        [(x * radius, y * radius, height) for x, y in outline]
        for radius, height in ((0.0415, 0.0047), (0.0435, 0.007), (0.0435, 0.012), (0.0405, 0.015))
    ], "Brushed aluminum")

    click_band = outline[1:8]
    loft(group, "Dark front click band", [
        [(x * radius, y * radius, height) for x, y in click_band]
        for radius, height in ((0.040, 0.0148), (0.0392, 0.0158))
    ], "RGB trim detail")
    box(group, "Fine button separation", (0, 0.031, 0.0159),
        (0.0018, 0.015, 0.0009), "Black rubber")
    box(group, "Inset scroll wheel surround", (0, 0.022, 0.0156),
        (0.011, 0.017, 0.002), "Black rubber", 0.0016)
    roller = disc(group, "Short metal scroll wheel", (0, 0.022, 0.0164),
                  0.0061, 0.007, "Fixed silver", sides=12)
    roller.rotation_euler.y = math.pi / 2
    box(group, "Rear indicator recess", (0, -0.024, 0.0150),
        (0.011, 0.004, 0.0011), "Graphite detail", 0.0004)
    display_panel(group, "Rear status indicator", ((0, 0, 0), 0), (0, -0.024, 0.0157),
                  (0.007, 0.0023, 0.0007), "Indicator mint")


def laptop_1995_screen(group):
    framed_box(group, "Dark LCD surround", LAPTOP_1995_LID, (0, -0.0168, 0),
               (0.231, 0.005, 0.175), "Black rubber", 0.002)
    flat_screen(group, LAPTOP_1995_LID, -0.0196, 0.222, 0.1665, "90s desktop phosphor")


def build_business_notebook_1995(group):
    loft(group, "Compact black base", [
        ring(0.264, -0.135, 0.093, 0.009, 0),
        ring(0.279, -0.143, 0.103, 0.006, 0.009),
        ring(0.279, -0.143, 0.103, 0.006, 0.031),
        ring(0.270, -0.138, 0.098, 0.007, 0.036),
    ], "Charcoal metal")
    box(group, "Open expanding keyboard deck", (0, -0.017, 0.036),
        (0.322, 0.110, 0.009), "Graphite plastic", 0.003)
    box(group, "Recessed keyboard field", (0, -0.017, 0.0407),
        (0.313, 0.103, 0.001), "Black rubber", 0.001)
    keyboard_2030_typing_keys(group, ((0, 0, 0), 0), (0, 0.020), (0.0191, 0.0185),
                            0.0428, 0.0042, "Workstation keys")
    disc(group, "Red pointing stick", (0.0055, -0.025, 0.046),
         0.0048, 0.005, "Pointing stick red", sides=10)
    for x in (-0.025, 0.025):
        box(group, "Low pointing-stick button", (x, -0.083, 0.0363),
            (0.046, 0.013, 0.005), "Graphite plastic", 0.002)
    box(group, "Front latch recess", (0, -0.140, 0.016), (0.040, 0.006, 0.010), "Black rubber", 0.002)
    box(group, "Right drive slot", (-0.138, -0.077, 0.020), (0.005, 0.086, 0.010), "Black rubber", 0.001)
    for x in (-0.098, 0.098):
        box(group, "Square display hinge", (x, 0.070, 0.044), (0.050, 0.040, 0.025), "Graphite plastic", 0.004)
    framed_box(group, "Thick rectangular lid", LAPTOP_1995_LID, (0, 0, 0),
               (0.278, 0.031, 0.214), "Charcoal metal", 0.006)
    laptop_1995_screen(group)
    display_panel(group, "Notebook power and disk lamps", ((0, 0, 0), 0),
                  (0.096, 0.051, 0.0362), (0.028, 0.005, 0.002), "Indicator mint")


def build_trackball_portable_1995(group):
    loft(group, "Thick stepped portable base", [
        ring(0.348, -0.167, 0.104, 0.022, 0),
        ring(0.363, -0.174, 0.110, 0.018, 0.010),
        ring(0.383, -0.176, 0.116, 0.017, 0.021),
        ring(0.383, -0.176, 0.116, 0.017, 0.044),
        ring(0.372, -0.170, 0.112, 0.013, 0.050),
    ], "90s beige")
    box(group, "Inset taupe typing deck", (0, -0.040, 0.050),
        (0.334, 0.111, 0.003), "90s shadow", 0.004)
    keyboard_2030_typing_keys(group, ((0, 0, 0), 0), (0, -0.002), (0.0199, 0.0198),
                            0.0527, 0.0048, "90s keys")
    box(group, "Stepped front latch", (0.001, -0.175, 0.032), (0.050, 0.007, 0.015), "90s shadow", 0.002)
    box(group, "Diskette slot and eject recess", (0.104, -0.175, 0.033),
        (0.096, 0.004, 0.008), "Dark tobacco", 0.001)
    box(group, "Diskette eject button", (0.146, -0.178, 0.023), (0.017, 0.005, 0.009), "90s shadow", 0.002)
    for index in range(5):
        box(group, "Deck speaker vent", (-0.130 + index * 0.009, -0.122, 0.050),
            (0.004, 0.021, 0.0016), "Dark tobacco")
    for x in (-0.097, 0.115):
        box(group, "Wide cylindrical-look hinge", (x, 0.070, 0.050), (0.064, 0.042, 0.032), "90s shadow", 0.007)

    framed_box(group, "Beige display housing with wider right bezel", LAPTOP_1995_LID, (0.021, 0, 0),
               (0.361, 0.033, 0.218), "90s beige", 0.009)
    laptop_1995_screen(group)
    framed_box(group, "Trackball bezel insert", LAPTOP_1995_LID, (0.153, -0.017, -0.055),
               (0.053, 0.004, 0.085), "90s shadow", 0.006)
    position, tilt = LAPTOP_1995_LID
    face = Euler((tilt, 0, 0)).to_matrix()
    trackball_axis = Euler((math.pi / 2 + tilt, 0, 0)).to_matrix()
    socket_center = Vector(position) + face @ Vector((0.153, -0.019, -0.048))
    disc(group, "Bezel trackball socket", socket_center, 0.019, 0.006,
         "Dark tobacco", angle=math.pi / 2 + tilt, sides=16)
    ball_center = socket_center + trackball_axis @ Vector((0, 0, 0.002))
    rings = []
    for latitude in (0, 28, 54, 78, 87):
        angle = math.radians(latitude)
        radius = 0.0155 * math.cos(angle)
        rings.append([ball_center + trackball_axis @ Vector((radius * math.cos(index * math.tau / 16),
                      radius * math.sin(index * math.tau / 16), 0.0155 * math.sin(angle)))
                      for index in range(16)])
    ball = loft(group, "Bezel-mounted burgundy trackball", rings, "Trackball burgundy")
    for polygon in ball.data.polygons:
        polygon.use_smooth = True
    for height in (-0.078, -0.021):
        framed_box(group, "Trackball click button", LAPTOP_1995_LID, (0.153, -0.020, height),
                   (0.033, 0.007, 0.012), "90s beige", 0.002)
    display_panel(group, "Portable front power indicator", ((0, 0, 0), 0),
                  (-0.142, -0.176, 0.035), (0.014, 0.004, 0.005), "Indicator mint")


def build_clamshell_laptop_1995(group):
    def rounded_ring(width, depth, corner, height, center_y=0):
        return [
            (side_x * (width / 2 - corner) + corner * math.cos(math.radians(start + step * 22.5)),
             center_y + side_y * (depth / 2 - corner) + corner * math.sin(math.radians(start + step * 22.5)),
             height)
            for side_x, side_y, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))
            for step in range(5)
        ]

    loft(group, "Rounded ivory base", [
        rounded_ring(width, depth, corner, height, -0.026)
        for width, depth, corner, height in ((0.344, 0.263, 0.038, 0), (0.378, 0.287, 0.040, 0.008),
            (0.383, 0.292, 0.042, 0.023), (0.374, 0.285, 0.043, 0.036), (0.351, 0.264, 0.038, 0.046))
    ], "Off-white laminate")
    loft(group, "Paintable base accent band", [
        rounded_ring(width, depth, 0.042, height, -0.026)
        for width, depth, height in ((0.378, 0.287, 0.009), (0.385, 0.296, 0.019), (0.380, 0.290, 0.032))
    ], "RGB trim", cap_start=False, cap_end=False)
    base_skin = loft(group, "Translucent base rim", [
        rounded_ring(width, depth, 0.043, height, -0.026)
        for width, depth, height in ((0.377, 0.290, 0.008), (0.390, 0.300, 0.020), (0.382, 0.294, 0.032))
    ], "Aqua plastic", cap_start=False, cap_end=False)
    base_skin["export_part"] = "clamshell_skin"

    box(group, "Inset keyboard well", (0, -0.035, 0.046), (0.303, 0.105, 0.003), "Fixed silver", 0.006)
    keyboard_2030_typing_keys(group, ((0, 0, 0), 0), (0, 0.004), (0.0176, 0.0182),
                            0.049, 0.004, "Frosted ivory")
    box(group, "Centered trackpad surround", (0, -0.119, 0.0455), (0.094, 0.057, 0.004), "RGB trim", 0.006)
    box(group, "Frosted trackpad", (0, -0.112, 0.048), (0.080, 0.034, 0.002), "Light silver", 0.003)
    box(group, "Wide ivory click bar", (0, -0.140, 0.0473), (0.078, 0.010, 0.0028), "Frosted ivory", 0.002)
    box(group, "Side optical drive slot", (-0.193, -0.063, 0.020), (0.003, 0.077, 0.0055), "Graphite detail", 0.001)
    for x in (-0.106, 0.106):
        box(group, "Rounded ivory hinge", (x, 0.070, 0.052), (0.059, 0.042, 0.026), "Off-white laminate", 0.011)
    tube(group, "Fold-out carry handle", [
        (-0.089, 0.102, 0.026), (-0.092, 0.128, 0.026), (-0.080, 0.140, 0.028), (-0.063, 0.147, 0.028),
        (0.063, 0.147, 0.028), (0.080, 0.140, 0.028), (0.092, 0.128, 0.026), (0.089, 0.102, 0.026),
    ], 0.006, "RGB trim", bevel_resolution=2)

    position, tilt = LAPTOP_1995_LID
    lid_profile = (
        ("Rounded ivory lid", "Off-white laminate", False, (
            (0.302, 0.204, 0.032, -0.033), (0.338, 0.225, 0.034, -0.021),
            (0.344, 0.231, 0.034, -0.005), (0.329, 0.216, 0.031, 0.015))),
        ("Paintable lid accent band", "RGB trim", True, (
            (0.332, 0.223, 0.034, -0.026), (0.347, 0.234, 0.035, -0.016), (0.344, 0.230, 0.034, 0.004))),
        ("Translucent lid rim", "Aqua plastic", True, (
            (0.336, 0.225, 0.035, -0.028), (0.352, 0.237, 0.036, -0.015), (0.348, 0.234, 0.035, 0.005))),
    )
    for name, material, rim, profile in lid_profile:
        lid = loft(group, name, [rounded_ring(*dimensions) for dimensions in profile], material,
                   cap_start=not rim, cap_end=not rim)
        lid.location = position
        lid.rotation_euler.x = math.pi / 2 + tilt
        if material == "Aqua plastic":
            lid["export_part"] = "clamshell_skin"
    laptop_1995_screen(group)
    display_panel(group, "Soft front power lamp", ((0, 0, 0), 0), (0.119, -0.172, 0.027),
                  (0.014, 0.003, 0.004), "Indicator mint")


def build_widescreen_laptop_2000(group):
    loft(group, "Deep graphite chassis", [
        ring(0.429, -0.183, 0.123, 0.023, 0),
        ring(0.466, -0.190, 0.133, 0.017, 0.011),
        ring(0.474, -0.191, 0.136, 0.016, 0.038),
        ring(0.461, -0.184, 0.129, 0.014, 0.054),
    ], "Charcoal metal")
    box(group, "Silver keyboard and palm-rest deck", (0, -0.050, 0.053), (0.448, 0.256, 0.008),
        "Graphite plastic", 0.007)
    box(group, "Dark full-width keyboard well", (0, -0.025, 0.0575), (0.409, 0.122, 0.0026),
        "Charcoal key well", 0.003)
    full_size_keycaps(group, ((0, -0.027, 0), 0), "Graphite detail", 0.0605, 0.004, 0.017)
    box(group, "Shallow touchpad rim", (-0.047, -0.128, 0.0575), (0.105, 0.059, 0.0028),
        "Black rubber", 0.004)
    box(group, "Inset touchpad", (-0.047, -0.120, 0.059), (0.092, 0.038, 0.0015), "Fixed silver", 0.003)
    for x in (-0.070, -0.024):
        box(group, "Touchpad click button", (x, -0.149, 0.0595), (0.043, 0.012, 0.0035),
            "Workstation keys", 0.002)
    for x in (-0.165, 0.165):
        box(group, "Broad palm-rest speaker grille", (x, -0.126, 0.0576), (0.082, 0.062, 0.0028),
            "Graphite detail", 0.007)
        for row in range(5):
            box(group, "Horizontal grille slot", (x, -0.147 + row * 0.0105, 0.059), (0.062, 0.0034, 0.0010),
                "Black rubber", 0.0005)
    for index in range(5):
        box(group, "Front media button", (-0.048 + index * 0.024, -0.191, 0.031), (0.016, 0.005, 0.010),
            "Fixed silver", 0.0025)
    box(group, "Side optical drive tray", (-0.235, -0.081, 0.026), (0.005, 0.124, 0.014),
        "Graphite detail", 0.003)
    for index in range(7):
        box(group, "Rear cooling vent", (0.087 + index * 0.014, 0.134, 0.027), (0.007, 0.004, 0.019),
            "Black rubber", 0.001)
    for x in (-0.155, 0.155):
        box(group, "Wide metal hinge cap", (x, 0.076, 0.056), (0.079, 0.048, 0.033),
            "Graphite plastic", 0.009)
    lid = ((0, 0.103, 0.197), math.radians(-15))
    framed_box(group, "Wide graphite lid", lid, (0, 0.002, 0), (0.448, 0.032, 0.281),
               "Charcoal metal", 0.009)
    framed_box(group, "Dark widescreen bezel", lid, (0, -0.015, 0), (0.411, 0.006, 0.262),
               "Black rubber", 0.004)
    flat_screen(group, lid, -0.0188, 0.382, 0.23875, "2000 desktop image")
    for x in (0.135, 0.150, 0.165):
        display_panel(group, "Front notebook status light", ((0, 0, 0), 0), (x, -0.193, 0.021),
                      (0.007, 0.003, 0.004), "Indicator mint")


def build_compact_netbook_2000(group):
    loft(group, "Short pearl-white netbook base", [
        ring(0.234, -0.155, 0.047, 0.013, 0),
        ring(0.255, -0.164, 0.052, 0.013, 0.007),
        ring(0.251, -0.160, 0.049, 0.012, 0.025),
        ring(0.237, -0.153, 0.045, 0.011, 0.032),
    ], "Off-white laminate")
    box(group, "Small inset keyboard tray", (0, -0.039, 0.032), (0.230, 0.083, 0.003),
        "Graphite plastic", 0.004)
    keyboard_2030_typing_keys(group, ((0, 0, 0), 0), (0, -0.013), (0.0136, 0.0132),
                            0.0348, 0.0033, "Frosted ivory")
    box(group, "Compact touchpad recess", (0, -0.114, 0.031), (0.061, 0.043, 0.0027),
        "Graphite plastic", 0.004)
    box(group, "Small silver touchpad", (0, -0.109, 0.033), (0.051, 0.028, 0.0015),
        "Light silver", 0.0025)
    box(group, "Single netbook click bar", (0, -0.133, 0.033), (0.052, 0.009, 0.0025),
        "Fixed silver", 0.002)
    for x in (-0.083, 0.083):
        box(group, "Small contrasting hinge", (x, 0.023, 0.036), (0.034, 0.032, 0.018),
            "Graphite plastic", 0.005)
    lid = ((0, 0.046, 0.117), math.radians(-15))
    framed_box(group, "Rounded white lid", lid, (0, 0.001, 0), (0.243, 0.020, 0.161),
               "Off-white laminate", 0.007)
    framed_box(group, "Thick inset screen bezel", lid, (0, -0.0095, 0), (0.217, 0.004, 0.132),
               "Graphite plastic", 0.004)
    framed_box(group, "Recessed netbook screen surround", lid, (0, -0.012, 0), (0.169, 0.002, 0.109),
               "Black rubber", 0.002)
    flat_screen(group, lid, -0.0133, 0.161, 0.100625, "2000 desktop image")
    for x in (-0.096, 0.096):
        for index in range(5):
            framed_box(group, "Side speaker strip slot", lid, (x, -0.012, -0.030 + index * 0.015),
                       (0.013, 0.0015, 0.004), "Black rubber", 0.0005)
    for z in (0.011, 0.022):
        box(group, "Left card slot", (-0.126, -0.092, z), (0.0035, 0.037, 0.004), "Graphite detail", 0.0008)
    display_panel(group, "Front netbook status light", ((0, 0, 0), 0), (0.069, -0.162, 0.017),
                  (0.011, 0.003, 0.004), "Indicator mint")


def build_silver_wedge_laptop_2000(group):
    outline = [(x, y) for x, y, _ in ring(0.343, -0.173, 0.092, 0.015, 0)]
    slope = 0.074
    front_height = 0.0075

    def top(y):
        return front_height + slope * (y + 0.173)

    loft(group, "Tapered aluminum unibody", [
        [(x * 0.966, -0.041 + (y + 0.041) * 0.981, 0.0019) for x, y in outline],
        [(x, y, top(y) - 0.0025) for x, y in outline],
        [(x * 0.985, y, top(y)) for x, y in outline],
    ], "Brushed aluminum")
    for x in (-0.129, 0.129):
        for y in (-0.129, 0.066):
            disc(group, "Low rubber foot", (x, y, 0.0012), 0.009, 0.0024, "Black rubber", sides=10)

    deck_y = -0.041
    deck = ((0, deck_y, top(deck_y)), math.atan(slope))
    framed_box(group, "Dark inset keyboard opening", deck, (0, -0.005, 0.0002),
               (0.302, 0.107, 0.0012), "Graphite plastic", 0.004)
    keyboard_2030_typing_keys(group, deck, (0, 0.017), (0.0180, 0.0150),
                            0.0018, 0.002, "Graphite detail")
    key_grid(group, deck, "Low function key", [[(index, 1) for index in range(13)]],
             -0.131, 0.039, 0.0199, 0.010, "Graphite detail", 0.0018, 0.002)
    framed_box(group, "Broad trackpad recess", deck, (0, -0.098, 0.0003),
               (0.110, 0.058, 0.0013), "Graphite plastic", 0.004)
    framed_box(group, "Brushed trackpad surface", deck, (0, -0.092, 0.0011),
               (0.102, 0.038, 0.0011), "Fixed silver", 0.003)
    framed_box(group, "Wide physical click bar", deck, (0, -0.120, 0.0011),
               (0.102, 0.012, 0.0015), "Fixed silver", 0.002)
    framed_box(group, "Flush round power button", deck, (0.135, 0.062, 0.0005),
               (0.011, 0.011, 0.002), "Fixed silver", 0.0045)
    box(group, "Long low hinge spine", (0, 0.069, 0.031), (0.277, 0.022, 0.015),
        "Graphite plastic", 0.004)
    box(group, "Inset side port recess", (-0.1707, 0.050, 0.014), (0.0026, 0.038, 0.006),
        "Graphite detail", 0.0012)

    lid = ((0, 0.084, 0.143), math.radians(-15))
    framed_box(group, "Thin silver display lid", lid, (0, 0.001, 0), (0.335, 0.012, 0.219),
               "Brushed aluminum", 0.005)
    framed_box(group, "Recessed widescreen surround", lid, (0, -0.0058, 0),
               (0.289, 0.0022, 0.184), "Black rubber", 0.0018)
    flat_screen(group, lid, -0.0072, 0.282, 0.17625, "2000 desktop image")
    framed_box(group, "Small front camera inset", lid, (0, -0.0055, 0.101),
               (0.0058, 0.0014, 0.0058), "Graphite detail", 0.0012)
    display_panel(group, "Near-edge sleep light", deck, (0.120, -0.116, 0.0008),
                  (0.008, 0.0025, 0.0011), "Indicator mint")


def build_business_ultrabook_rgb(group):
    loft(group, "Slim squared graphite chassis", [
        ring(0.310, -0.159, 0.077, 0.007, 0),
        ring(0.326, -0.164, 0.083, 0.005, 0.005),
        ring(0.326, -0.164, 0.083, 0.005, 0.017),
        ring(0.318, -0.160, 0.080, 0.006, 0.021),
    ], "Charcoal metal")
    deck = ((0, 0, 0), 0)
    box(group, "Flush keyboard well", (0, -0.023, 0.021), (0.294, 0.109, 0.0022),
        "Graphite plastic", 0.003)
    keyboard_2030_typing_keys(group, deck, (0, 0.003), (0.0174, 0.0168),
                            0.023, 0.0026, "Graphite detail")
    key_grid(group, deck, "Low function key", [[(index, 1) for index in range(13)]],
             -0.121, 0.022, 0.0186, 0.011, "Workstation keys", 0.0228, 0.0023)
    disc(group, "Red pointing stick", (0.0048, -0.026, 0.0255), 0.0040, 0.0035,
         "Pointing stick red", sides=10)
    box(group, "Trackpad border", (0, -0.120, 0.021), (0.109, 0.054, 0.0026),
        "Graphite plastic", 0.004)
    box(group, "Matte glass trackpad", (0, -0.124, 0.023), (0.099, 0.041, 0.0014),
        "Charcoal key well", 0.0025)
    for x, width in ((-0.037, 0.029), (0, 0.024), (0.037, 0.029)):
        box(group, "Pointing-stick click button", (x, -0.088, 0.0223), (width, 0.011, 0.0026),
            "Workstation keys", 0.0016)
    for y in (-0.035, 0.005):
        box(group, "Recessed side port", (-0.162, y, 0.010), (0.003, 0.018, 0.004),
            "Black rubber", 0.001)
    for x in (-0.111, 0.111):
        box(group, "Short flush hinge", (x, 0.058, 0.027), (0.045, 0.024, 0.015),
            "Graphite plastic", 0.003)
    lid = ((0, 0.077, 0.127), math.radians(-13))
    framed_box(group, "Thin black display lid", lid, (0, 0, 0), (0.319, 0.012, 0.189),
               "Charcoal metal", 0.004)
    framed_box(group, "Thin matte bezel", lid, (0, -0.006, 0), (0.308, 0.002, 0.179),
               "Black rubber", 0.0014)
    flat_screen(group, lid, -0.0074, 0.295, 0.1659375, "RGB desktop image")
    framed_box(group, "Inset webcam", lid, (0, -0.0071, 0.086), (0.008, 0.0018, 0.0038),
               "Fixed silver", 0.0008)
    display_panel(group, "Small white power light", deck, (0.134, -0.112, 0.0215),
                  (0.006, 0.003, 0.0012), "Light silver")


def build_rear_vent_workstation_rgb(group):
    outline = [(x, y) for x, y, _ in ring(0.466, -0.189, 0.176, 0.022, 0)]
    slope = 0.028

    def top(y):
        return 0.041 + slope * (y + 0.189)

    loft(group, "Deep angular workstation base", [
        [(x * 0.95, y * 0.97, 0) for x, y in outline],
        [(x, y, 0.012) for x, y in outline],
        [(x, y, top(y) - 0.004) for x, y in outline],
        [(x * 0.97, y * 0.985, top(y * 0.985)) for x, y in outline],
    ], "Charcoal metal")
    deck_y = -0.033
    deck = ((0, deck_y, top(deck_y)), math.atan(slope))
    framed_box(group, "Wide keyboard recess", deck, (0, 0.002, 0.0008), (0.421, 0.122, 0.0026),
               "Graphite plastic", 0.004)
    full_size_keycaps(group, deck, "Graphite detail", 0.0038, 0.003, 0.017)
    framed_box(group, "Touchpad border", deck, (-0.046, -0.111, 0.001), (0.120, 0.061, 0.0025),
               "Graphite plastic", 0.005)
    framed_box(group, "Wide offset touchpad", deck, (-0.046, -0.109, 0.0021), (0.110, 0.052, 0.0015),
               "Workstation keys", 0.004)
    for x in (-0.153, 0.153):
        box(group, "Display hinge set ahead of the shelf", (x, 0.108, 0.052),
            (0.067, 0.037, 0.023), "Graphite plastic", 0.005)
    box(group, "Raised vent shelf", (0, 0.148, 0.048), (0.423, 0.043, 0.011),
        "Graphite plastic", 0.004)
    for side in (-1, 1):
        center_x = side * 0.144
        box(group, "Deep rear exhaust opening", (center_x, 0.175, 0.027), (0.127, 0.008, 0.027),
            "Black rubber", 0.003)
        for index in range(7):
            box(group, "Rear exhaust louver", (center_x + (index - 3) * 0.016, 0.1785, 0.027),
                (0.004, 0.004, 0.020), "Graphite plastic", 0.0007)
        for index in range(4):
            box(group, "Side exhaust slot", (side * 0.233, 0.112 + index * 0.009, 0.026),
                (0.003, 0.004, 0.016), "Black rubber", 0.0007)
    box(group, "Rear accent diffuser", (0, 0.177, 0.030), (0.081, 0.005, 0.007),
        "Graphite detail", 0.0016)
    display_panel(group, "Short teal rear accent strip", ((0, 0, 0), 0), (0, 0.180, 0.030),
                  (0.068, 0.002, 0.004), "RGB cyan")
    display_panel(group, "Low front status light", deck, (0.145, -0.120, 0.001),
                  (0.014, 0.003, 0.0014), "Indicator mint")

    lid = ((0, 0.134, 0.172), math.radians(-12))
    framed_box(group, "Wide angular display lid", lid, (0, 0.001, 0), (0.441, 0.019, 0.251),
               "Charcoal metal", 0.006)
    framed_box(group, "Narrow dark display frame", lid, (0, -0.008, 0.002), (0.420, 0.004, 0.235),
               "Black rubber", 0.002)
    flat_screen(group, lid, -0.0106, 0.404, 0.22725, "RGB desktop image", center_z=0.004)


def build_flat_aluminum_pro_rgb(group):
    loft(group, "Flat-sided aluminum chassis", [
        ring(0.356, -0.178, 0.086, 0.013, 0.002),
        ring(0.374, -0.185, 0.094, 0.010, 0.005),
        ring(0.374, -0.185, 0.094, 0.010, 0.022),
        ring(0.365, -0.179, 0.089, 0.010, 0.025),
    ], "Brushed aluminum")
    for x in (-0.151, 0.151):
        for y in (-0.148, 0.066):
            disc(group, "Low rubber foot", (x, y, 0.0013), 0.010, 0.0026, "Black rubber", sides=12)
    box(group, "Centered front opening lip", (0, -0.184, 0.020), (0.072, 0.003, 0.005),
        "Fixed silver", 0.0012)
    for y in (-0.035, 0.011, 0.045):
        box(group, "Side connection recess", (-0.186, y, 0.013), (0.004, 0.015, 0.005),
            "Graphite detail", 0.0012)

    deck = ((0, 0, 0), 0)
    box(group, "Dark full-width keyboard well", (0, -0.034, 0.0251), (0.306, 0.110, 0.0018),
        "Graphite plastic", 0.003)
    keyboard_2030_typing_keys(group, deck, (0, -0.013), (0.0181, 0.0165),
                            0.0271, 0.0023, "Graphite detail")
    key_grid(group, deck, "Full height function key", [[(index, 1) for index in range(13)]],
             -0.1332, 0.010, 0.0222, 0.013, "Graphite detail", 0.0271, 0.0023)
    for x in (-0.167, 0.167):
        box(group, "Long inset speaker grille", (x, -0.032, 0.0252), (0.018, 0.104, 0.0018),
            "Fixed silver", 0.002)
        for index in range(8):
            box(group, "Speaker perforation row", (x, -0.074 + index * 0.012, 0.0262),
                (0.011, 0.0020, 0.0008), "Graphite detail", 0.00035)
    box(group, "Broad trackpad recess", (0, -0.134, 0.0253), (0.146, 0.066, 0.0015),
        "Graphite plastic", 0.004)
    box(group, "Wide continuous trackpad surface", (0, -0.134, 0.0262), (0.139, 0.059, 0.0012),
        "Fixed silver", 0.004)
    box(group, "Wide recessed hinge bar", (0, 0.069, 0.032), (0.290, 0.026, 0.016),
        "Graphite plastic", 0.004)

    lid = ((0, 0.092, 0.156), math.radians(-12))
    framed_box(group, "Thin square aluminum display lid", lid, (0, 0.001, 0), (0.368, 0.016, 0.240),
               "Brushed aluminum", 0.006)
    framed_box(group, "Narrow dark display bezel", lid, (0, -0.008, 0.002),
               (0.353, 0.003, 0.228), "Black rubber", 0.002)
    width, height = 0.338, 0.21125
    columns = (-width / 2, -0.018, 0.018, width / 2)
    rows = (-height / 2, height / 2 - 0.010, height / 2)
    vertices = [(x, -0.010, z + 0.002) for z in rows for x in columns]
    # Leave out the top center quad for the camera notch, while preserving continuous desktop UVs.
    faces = [(index, index + 1, index + 5, index + 4) for index in (0, 1, 2, 4, 6)]
    panel = mesh_object(group, "Notched 16:10 LCD", vertices, faces, "RGB desktop image", lid[0], (lid[1], 0, 0))
    panel["export_part"] = "screen"
    uv = panel.data.uv_layers.new(name="LCD screen")
    for loop in panel.data.loops:
        x, _, z = vertices[loop.vertex_index]
        uv.data[loop.index].uv = (0.5 + x / width, 0.5 + (z - 0.002) / height)
    framed_box(group, "Tiny camera inside the notch", lid, (0, -0.010, 0.103),
               (0.0043, 0.0016, 0.0035), "Graphite detail", 0.0007)
    display_panel(group, "Small front status indicator", deck, (0.129, -0.161, 0.0255),
                  (0.008, 0.0028, 0.0011), "Indicator mint")


def build_tall_screen_ultrathin_2030(group):
    loft(group, "Uniform thin aluminum base", [
        ring(0.307, -0.170, 0.058, 0.011, 0.0015),
        ring(0.320, -0.174, 0.063, 0.010, 0.004),
        ring(0.320, -0.174, 0.063, 0.010, 0.0102),
        ring(0.314, -0.171, 0.060, 0.010, 0.012),
    ], "Brushed aluminum")
    for x in (-0.123, 0.123):
        for y in (-0.149, 0.038):
            disc(group, "Low silicone glide", (x, y, 0.0011), 0.007, 0.0022, "Black rubber", sides=10)
    box(group, "Dark front opening recess", (0, -0.1728, 0.009), (0.066, 0.0028, 0.0028),
        "Graphite plastic", 0.001)
    for y in (-0.003, 0.022):
        box(group, "Narrow side connection recess", (-0.159, y, 0.0065), (0.0034, 0.012, 0.0028),
            "Graphite detail", 0.0008)

    deck = ((0, 0, 0), 0)
    box(group, "Inlaid keyboard well", (0, -0.041, 0.012), (0.285, 0.091, 0.0012),
        "Graphite plastic", 0.002)
    keyboard_2030_typing_keys(group, deck, (0, -0.019), (0.0173, 0.0141),
                            0.0133, 0.0016, "Frosted ivory")
    key_grid(group, deck, "Shallow function key", [[(index, 1) for index in range(13)]],
             -0.128, -0.001, 0.0213, 0.009, "Frosted ivory", 0.0133, 0.0015)
    box(group, "Trackpad seam", (0, -0.127, 0.012), (0.139, 0.061, 0.0012),
        "Graphite plastic", 0.003)
    box(group, "Continuous glass trackpad", (0, -0.127, 0.013), (0.133, 0.055, 0.0012),
        "Light silver", 0.0028)
    box(group, "Slim continuous hinge", (0, 0.041, 0.020), (0.300, 0.018, 0.020),
        "Graphite plastic", 0.003)

    lid = ((0, 0.064, 0.130), math.radians(-13))

    def outline(width, height, top_radius, bottom_radius):
        points = []
        for side_x, side_z, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            radius = top_radius if side_z > 0 else bottom_radius
            x = side_x * (width / 2 - radius)
            z = side_z * (height / 2 - radius)
            for step in range(5):
                angle = math.radians(start + step * 22.5)
                points.append((x + radius * math.cos(angle), z + radius * math.sin(angle)))
        return points

    for name, material, layers in (
        ("Rounded aluminum lid", "Brushed aluminum", (
            (0.303, 0.204, 0.014, 0.007, -0.0039), (0.311, 0.213, 0.016, 0.008, -0.0019),
            (0.311, 0.213, 0.016, 0.008, 0.0032))),
        ("Narrow dark screen border", "Black rubber", (
            (0.305, 0.207, 0.014, 0.006, 0.0027), (0.305, 0.207, 0.014, 0.006, 0.0048))),
    ):
        shell = loft(group, name, [
            [(x, z, depth) for x, z in outline(width, height, top_radius, bottom_radius)]
            for width, height, top_radius, bottom_radius, depth in layers
        ], material)
        shell.location = lid[0]
        shell.rotation_euler.x = math.pi / 2 + lid[1]

    width, height = 0.294, 0.196
    corners = outline(width, height, 0.012, 0.0035)
    panel = mesh_object(group, "Rounded 3:2 LCD", [(x, -0.0051, z - 0.001) for x, z in corners],
                        [tuple(range(len(corners)))], "RGB desktop image", lid[0], (lid[1], 0, 0))
    panel["export_part"] = "screen"
    uv = panel.data.uv_layers.new(name="LCD screen")
    for loop in panel.data.loops:
        x, z = corners[loop.vertex_index]
        uv.data[loop.index].uv = (0.5 + x / width, 0.5 + z / height)
    framed_box(group, "Pinhole camera in the top border", lid, (0, -0.0049, 0.101),
               (0.0036, 0.0008, 0.0028), "Graphite detail", 0.00065)
    display_panel(group, "Discrete white front status light", deck, (0.126, -0.168, 0.0124),
                  (0.006, 0.0022, 0.0012), "Light silver")


def build_kickstand_convertible_2030(group):
    loft(group, "Charcoal keyboard cover", [
        ring(0.318, -0.170, 0.025, 0.013, 0),
        ring(0.332, -0.174, 0.031, 0.012, 0.003),
        ring(0.331, -0.172, 0.029, 0.012, 0.008),
    ], "Graphite plastic")
    box(group, "Slim keyboard attachment rail", (0, 0.018, 0.0075), (0.316, 0.025, 0.012),
        "Graphite detail", 0.0025)
    box(group, "Inset dark keyboard bed", (0, -0.043, 0.008), (0.304, 0.091, 0.0013),
        "Black rubber", 0.003)
    deck = ((0, 0, 0), 0)
    keyboard_2030_typing_keys(group, deck, (0, -0.022), (0.0181, 0.0141),
                            0.0093, 0.0018, "Workstation keys")
    key_grid(group, deck, "Low cover function key", [[(index, 1) for index in range(13)]],
             -0.133, -0.005, 0.0218, 0.008, "Workstation keys", 0.0092, 0.0016)
    box(group, "Wide cover touchpad inset", (0, -0.127, 0.008), (0.128, 0.058, 0.0014),
        "Black rubber", 0.004)
    box(group, "Matte cover touchpad", (0, -0.127, 0.009), (0.122, 0.052, 0.0012),
        "Graphite detail", 0.0032)
    display_panel(group, "Small cover indicator", deck, (0.134, -0.139, 0.0086),
                  (0.007, 0.002, 0.0012), "Indicator mint")

    tablet = ((0, 0.067, 0.119), math.radians(-19))
    framed_box(group, "Rigid slate tablet housing", tablet, (0, 0.001, 0), (0.335, 0.017, 0.236),
               "Charcoal metal", 0.0055)
    framed_box(group, "Dark tablet bezel", tablet, (0, -0.0081, 0.001), (0.324, 0.003, 0.225),
               "Black rubber", 0.002)
    flat_screen(group, tablet, -0.010, 0.309, 0.206, "RGB desktop image", center_z=0.002)
    framed_box(group, "Camera in the narrow top bezel", tablet, (0, -0.0095, 0.110),
               (0.0046, 0.001, 0.003), "Graphite detail", 0.0006)
    box(group, "Tablet lower tabletop rail", (0, 0.031, 0.0048), (0.315, 0.015, 0.0096),
        "Black rubber", 0.0024)
    for z in (-0.035, -0.061):
        framed_box(group, "Tablet side connection recess", tablet, (-0.166, 0, z),
                   (0.003, 0.006, 0.012), "Black rubber", 0.0007)

    tablet_position, tablet_tilt = tablet
    top = Vector(tablet_position) + Euler((tablet_tilt, 0, 0)).to_matrix() @ Vector((0, 0.012, 0.018))
    foot = Vector((0, 0.154, 0.0048))
    rise = top - foot
    stand_tilt = math.atan2(-rise.y, rise.z)
    box(group, "Broad open metal kickstand", (top + foot) * 0.5, (0.261, 0.0075, rise.length),
        "Charcoal metal", 0.0034, (stand_tilt, 0, 0))
    box(group, "Rubber kickstand foot", (0, foot.y, 0.003), (0.244, 0.012, 0.006),
        "Black rubber", 0.0012)
    for x in (-0.102, 0.102):
        box(group, "Inset kickstand hinge pad", (x, top.y - 0.004, top.z + 0.001),
            (0.032, 0.015, 0.016), "Graphite plastic", 0.0026, (stand_tilt, 0, 0))


def build_pedestal(group):
    box(group, "Oak worktop", (0, 0, 0.600), (1.598, 0.798, 0.060), "Oak laminate", 0.010)
    box(group, "Chamfered front edge", (0, -0.3875, 0.592), (1.562, 0.022, 0.034), "Oak edge", 0.004)
    box(group, "Left pedestal", (-0.548, 0.011, 0.287), (0.351, 0.667, 0.542), "Oak edge", 0.007)
    box(group, "Pedestal outer panel", (-0.724, 0.012, 0.286), (0.018, 0.647, 0.528), "Oak laminate", 0.003)
    box(group, "Front kick panel", (-0.548, -0.285, 0.036), (0.322, 0.064, 0.072), "Oak edge", 0.004)
    for height, panel_height in ((0.155, 0.143), (0.311, 0.137), (0.447, 0.113)):
        box(group, "Inset drawer", (-0.548, -0.330, height), (0.317, 0.032, panel_height), "Oak face", 0.004)
        box(group, "Drawer pull", (-0.548, -0.350, height + 0.015),
            (0.120, 0.019, 0.016), "Drawer hardware", 0.002)
    box(group, "Modesty panel", (0.016, 0.307, 0.435), (1.139, 0.038, 0.235), "Oak laminate", 0.004)
    box(group, "Right support header", (0.679, -0.009, 0.538), (0.060, 0.676, 0.055), "Dull bronze", 0.004)
    box(group, "Right support foot", (0.679, -0.009, 0.033), (0.060, 0.676, 0.046), "Dull bronze", 0.004)
    for y in (-0.308, 0.281):
        box(group, "Right support upright", (0.679, y, 0.278), (0.059, 0.052, 0.501), "Dull bronze", 0.004)
        box(group, "Glide", (0.679, y, 0.007), (0.067, 0.057, 0.014), "Black rubber", 0.002)
    for y in (-0.250, 0.243):
        box(group, "Pedestal glide", (-0.55, y, 0.009), (0.30, 0.092, 0.018), "Black rubber", 0.003)
    marker(group, "OnTable Center", (0, 0, 0.64))
    marker(group, "OnTable Left", (-0.5, 0, 0.64))
    marker(group, "OnTable Right", (0.5, 0, 0.64))
    marker(group, "OnDesk", (0, 0, 0.64))
    marker(group, "AtTable Center", (0, -0.60, 0), math.pi)


def beam(group, name, start, end, cross_section, material):
    start = Vector(start)
    end = Vector(end)
    axis = end - start
    rotation = axis.to_track_quat("Z", "Y").to_euler()
    return box(group, name, (start + end) / 2, (*cross_section, axis.length), material, 0.003, rotation)


def build_bench(group):
    box(group, "Worktop", (0, 0, 0.607), (1.980, 0.998, 0.046), "Off-white laminate", 0.012)
    box(group, "Inset underside edge", (0, 0.004, 0.575), (1.938, 0.947, 0.023),
        "Laminate edge", 0.005)
    box(group, "Rear cable tray", (0, 0.312, 0.509), (1.648, 0.148, 0.054), "Bench frame", 0.009)
    box(group, "Cable tray opening", (0, 0.241, 0.509), (1.559, 0.008, 0.021), "Black rubber", 0.002)
    box(group, "Front underframe", (0, -0.316, 0.549), (1.669, 0.048, 0.037), "Bench frame", 0.003)
    for x in (-0.857, 0.857):
        box(group, "End frame header", (x, 0, 0.538), (0.068, 0.727, 0.052), "Bench frame", 0.0035)
        for direction in (-1, 1):
            beam(group, "Splayed leg", (x, direction * 0.416, 0.022),
                 (x, direction * 0.299, 0.540), (0.049, 0.048), "Bench frame")
            box(group, "Rubber foot", (x, direction * 0.416, 0.012),
                (0.058, 0.066, 0.024), "Black rubber", 0.003)
    for x in (-0.49, 0.49):
        box(group, "Cable grommet", (x, 0.353, 0.6302), (0.074, 0.032, 0.003), "Laminate edge", 0.002)
        box(group, "Grommet inset", (x, 0.354, 0.632), (0.059, 0.013, 0.001), "Bench frame", 0.001)
    marker(group, "OnTable Left", (-0.5, 0, 0.64))
    marker(group, "OnTable Right", (0.5, 0, 0.64))
    marker(group, "OnDesk", (0, 0, 0.64))
    marker(group, "AtDesk Center", (0, -0.70, 0), math.pi)
    marker(group, "AtTable Left", (-0.5, -0.70, 0), math.pi)
    marker(group, "AtTable Right", (0.5, -0.70, 0), math.pi)


def disc(group, name, position, radius, thickness, material, angle=0, sides=12):
    layers = [[(radius * math.cos(2 * math.pi * i / sides),
                radius * math.sin(2 * math.pi * i / sides), z) for i in range(sides)]
              for z in (-thickness / 2, thickness / 2)]
    part = loft(group, name, layers, material)
    part.location = position
    part.rotation_euler.x = angle
    return part


def phone_handset(group, y, top, plastic, trim):
    for end in (-1, 1):
        x = end * 0.073
        box(group, "Cradle", (x, y, top - 0.020), (0.044, 0.041, 0.020), trim, 0.006)
        box(group, "Earpiece", (x, y, top - 0.006), (0.050, 0.050, 0.031), plastic, 0.009)
        box(group, "Handset seam", (x, y, top - 0.013), (0.044, 0.046, 0.004), trim, 0.002)
    box(group, "Handset grip", (0, y + 0.002, top + 0.001), (0.133, 0.028, 0.023), plastic, 0.010)
    cable(group, "Handset lead", [(-0.091, y, top - 0.013), (-0.100, y - 0.009, top - 0.020),
          (-0.103, y - 0.043, 0.020), (-0.094, y - 0.051, 0.015), (-0.086, y - 0.033, 0.025)])


def build_rotary_phone(group):
    loft(group, "Sloping phone base", [
        ring(0.169, -0.087, 0.085, 0.017, 0.000),
        ring(0.190, -0.094, 0.090, 0.018, 0.016),
        ring(0.178, -0.086, 0.085, 0.017, 0.044),
        ring(0.157, -0.052, 0.077, 0.015, 0.058),
    ], "Oxblood plastic")
    angle = math.radians(12)
    face = Vector((0, -0.025, 0.058))
    axis = Euler((angle, 0, 0)).to_matrix()
    disc(group, "Dark dial surround", face, 0.055, 0.011, "Oxblood shadow", angle, 20)
    disc(group, "Ivory finger wheel", face + axis @ Vector((0, 0, 0.008)), 0.050, 0.007,
         "Ivory dial", angle, 20)
    for degree in range(25, 326, 33):
        rad = math.radians(degree)
        hole = face + axis @ Vector((0.036 * math.cos(rad), 0.036 * math.sin(rad), 0.012))
        disc(group, "Dark finger recess", hole, 0.0069, 0.001, "Oxblood shadow", angle, 8)
    disc(group, "Dial center label", face + axis @ Vector((0, 0, 0.012)), 0.017, 0.002, "Paper", angle)
    framed_box(group, "Finger stop", (face, angle), (0.043, -0.024, 0.014),
               (0.008, 0.018, 0.007), "Silver plastic", 0.002)
    phone_handset(group, 0.051, 0.082, "Oxblood plastic", "Oxblood shadow")


def build_pushbutton_phone(group):
    loft(group, "Sage phone base", [
        ring(0.164, -0.090, 0.083, 0.011, 0.000),
        ring(0.191, -0.093, 0.090, 0.010, 0.015),
        ring(0.182, -0.087, 0.088, 0.012, 0.047),
    ], "Sage plastic")
    face = ((0, -0.030, 0.053), math.radians(10))
    framed_box(group, "Inset keypad surround", face, (0, 0, 0), (0.099, 0.091, 0.018), "Sage shadow", 0.005)
    key_grid(group, face, "Push button", [[(0, 1), (1, 1), (2, 1)]] * 4,
             -0.024, 0.029, 0.024, 0.018, "Paper", 0.011, 0.005)
    framed_box(group, "Number card", face, (0, 0.052, 0.001), (0.048, 0.012, 0.004), "Paper", 0.001)
    phone_handset(group, 0.055, 0.075, "Sage plastic", "Sage shadow")


def calculator_keys(group, face, width, pitch_x, pitch_y, y, key_material, accent, height):
    digits = [[(0, 1), (1, 1), (2, 1)]] * 3 + [[(0.5, 2), (2, 1)]]
    key_grid(group, face, "Number key", digits, -width, y, pitch_x, pitch_y, key_material, height, 0.004)
    key_grid(group, face, "Operator key", [[(0, 1)]] * 3,
             -width + pitch_x * 3, y, pitch_x, pitch_y, "Graphite detail", height, 0.004)
    key_grid(group, face, "Total key", [[(0, 1)]],
             -width + pitch_x * 3, y - pitch_y * 3, pitch_x, pitch_y, accent, height, 0.004)


def build_printing_calculator(group):
    loft(group, "Desktop adding machine", [
        ring(0.146, -0.096, 0.076, 0.010, 0.000),
        ring(0.172, -0.104, 0.084, 0.010, 0.013),
        ring(0.168, -0.101, 0.087, 0.011, 0.042),
    ], "Warm ivory")
    face = ((0, -0.020, 0.044), math.radians(11))
    framed_box(group, "Recessed number pad", face, (0, -0.014, 0), (0.141, 0.125, 0.011), "Sand plastic", 0.004)
    calculator_keys(group, face, 0.042, 0.028, 0.021, 0.011, "Paper", "Muted red control", 0.006)
    framed_box(group, "Display window", face, (0, 0.033, 0.004), (0.113, 0.021, 0.009), "Dark tobacco", 0.003)
    for x in (0.014, 0.028, 0.042):
        framed_box(group, "Muted red digit", face, (x, 0.033, 0.009), (0.008, 0.009, 0.001), "Muted red control")
    box(group, "Printer housing", (0, 0.067, 0.049), (0.161, 0.045, 0.030), "Sand plastic", 0.005)
    for x in (-0.051, 0.051):
        box(group, "Paper roll bracket", (x, 0.075, 0.071), (0.015, 0.042, 0.027), "Fixed tobacco", 0.004)
    roll = disc(group, "Receipt roll", (0, 0.075, 0.081), 0.023, 0.087, "Paper", sides=16)
    roll.rotation_euler.y = math.pi / 2
    receipt = ((0, 0.043, 0.076), math.radians(51))
    framed_box(group, "Paper feed", receipt, (0, 0, 0), (0.085, 0.041, 0.0014), "Paper")
    for y, width in ((-0.012, 0.048), (-0.004, 0.034), (0.003, 0.051)):
        framed_box(group, "Printed receipt line", receipt, (-0.008, y, 0.001), (width, 0.0018, 0.0006), "Paper ink")


def build_pocket_calculator(group):
    box(group, "Navy pocket shell", (0, 0, 0.011), (0.118, 0.172, 0.022), "Navy plastic", 0.007)
    face = ((0, 0, 0), 0)
    box(group, "Inset olive LCD", (0, 0.051, 0.022), (0.093, 0.037, 0.003), "LCD olive", 0.002)
    for x in (0.009, 0.021, 0.033):
        box(group, "LCD segment", (x, 0.051, 0.0238), (0.006, 0.011, 0.0008), "Olive display ink", 0.001)
    calculator_keys(group, face, 0.036, 0.024, 0.021, 0.010, "Light silver", "Muted ochre", 0.024)


def build_wire_inbox(group):
    width, depth = 0.196, 0.224
    x, y = width / 2, depth / 2
    wire = (0.0036, 0.0036)
    for side in (-x, x):
        beam(group, "Lower side rail", (side, -y, 0.014), (side, y, 0.014), wire, "Wire steel")
        beam(group, "Upper side rail", (side, -y, 0.030), (side, y, 0.057), wire, "Wire steel")
        for along in (-y, -0.045, 0.035, y):
            rise = 0.030 + (along + y) * 0.027 / depth
            beam(group, "Upright wire", (side, along, 0.012), (side, along, rise), wire, "Wire steel")
        for along in (-0.083, 0.085):
            box(group, "Rubber foot", (side, along, 0.006), (0.013, 0.021, 0.012), "Black rubber", 0.002)
    for along in (-y, -0.065, -0.015, 0.035, 0.082, y):
        beam(group, "Wire base slat", (-x, along, 0.014), (x, along, 0.014), wire, "Wire steel")
    beam(group, "Back stop rail", (-x, y, 0.057), (x, y, 0.057), wire, "Wire steel")
    beam(group, "Short front rail", (-x, -y, 0.030), (x, -y, 0.030), wire, "Wire steel")
    box(group, "Manila folder", (0, 0.008, 0.019), (0.159, 0.174, 0.007), "Tan keys", 0.002)
    box(group, "Folder index tab", (-0.043, 0.096, 0.019), (0.049, 0.014, 0.007), "Muted ochre", 0.002)
    box(group, "Stack of papers", (0.012, 0.008, 0.025), (0.124, 0.161, 0.008), "Paper", 0.001,
        rotation=(0, 0, math.radians(-5)))
    for along, line_width in ((-0.031, 0.054), (-0.042, 0.075), (-0.055, 0.062)):
        box(group, "Printed paper line", (0.016, along, 0.0292), (line_width, 0.0019, 0.0004), "Paper ink")


def build_tracing_board(group):
    loft(group, "Low sloped housing", [
        ring(0.206, -0.096, 0.089, 0.010, 0.002),
        ring(0.219, -0.100, 0.095, 0.011, 0.008),
        [(x, y, 0.027 + y * 0.115) for x, y, _ in ring(0.219, -0.100, 0.095, 0.011, 0)],
    ], "Warm ivory")
    face = ((0, 0, 0.027), math.atan(0.115))
    framed_box(group, "Inset panel surround", face, (0, 0.014, 0.001), (0.191, 0.147, 0.004),
               "Tobacco trim", 0.005)
    framed_box(group, "Frosted tracing pane", face, (0, 0.014, 0.0035), (0.178, 0.134, 0.002),
               "Laminate edge", 0.002)
    display_panel(group, "Powered tracing surface", face, (0, 0.014, 0.0048),
                  (0.175, 0.131, 0.0005), "Frosted ivory")
    framed_box(group, "Clipped tracing paper", face, (-0.022, 0.018, 0.006), (0.120, 0.106, 0.0014),
               "Paper", 0.002)
    framed_box(group, "Spring clip", face, (-0.027, 0.072, 0.008), (0.041, 0.015, 0.006),
               "Fixed silver", 0.002)
    for x, y, width, height in (
        (-0.026, 0.043, 0.079, 0.002), (-0.026, -0.010, 0.079, 0.002),
        (-0.065, 0.0165, 0.002, 0.053), (0.013, 0.0165, 0.002, 0.053),
        (-0.012, 0.0165, 0.0015, 0.053), (-0.039, 0.016, 0.050, 0.0015),
        (-0.046, -0.022, 0.038, 0.0015),
    ):
        framed_box(group, "Drafted plan line", face, (x, y, 0.0069), (width, height, 0.0004), "Paper ink")
    framed_box(group, "Pencil rest", face, (0, -0.078, 0.0015), (0.139, 0.015, 0.003), "Tobacco trim", 0.003)
    framed_box(group, "Ochre drafting pencil", face, (-0.005, -0.078, 0.005), (0.101, 0.006, 0.006),
               "Muted ochre", 0.001)
    framed_box(group, "Pencil point", face, (0.048, -0.078, 0.005), (0.009, 0.004, 0.004),
               "Paper ink", 0.001)
    framed_box(group, "Rocker switch", face, (0.085, -0.077, 0.0025), (0.017, 0.011, 0.005),
               "Muted red control", 0.002)


def build_studio_headphones(group):
    headband = []
    cushion = []
    for step in range(17):
        angle = math.pi * step / 16
        cos, sin = math.cos(angle), math.sin(angle)
        headband.append([(rx * cos, -0.025 + ry * sin, z) for rx, ry, z in (
            (0.098, 0.105, 0.025), (0.091, 0.098, 0.025),
            (0.091, 0.098, 0.049), (0.098, 0.105, 0.049),
        )])
        if 3 <= step <= 13:
            cushion.append([(rx * cos, -0.025 + ry * sin, z) for rx, ry, z in (
                (0.092, 0.099, 0.027), (0.080, 0.087, 0.027),
                (0.080, 0.087, 0.047), (0.092, 0.099, 0.047),
            )])
    loft(group, "Wide spring headband", headband, "Charcoal metal")
    loft(group, "Padded inner headband", cushion, "Black rubber")
    for side in (-1, 1):
        box(group, "Headband hinge", (side * 0.092, -0.031, 0.036), (0.017, 0.024, 0.018), "Fixed silver", 0.004)
        for name, x, width, depth, height, material in (
            ("Ear cup shell", 0.080, 0.030, 0.062, 0.060, "Charcoal metal"),
            ("Cup trim ring", 0.068, 0.009, 0.065, 0.064, "Graphite plastic"),
            ("Over-ear cushion", 0.055, 0.023, 0.060, 0.060, "Black rubber"),
        ):
            box(group, name, (side * x, -0.043, 0.033), (width, depth, height), material, 0.010)
        box(group, "Cup badge", (side * 0.079, -0.043, 0.0635), (0.016, 0.023, 0.002), "Fixed silver", 0.003)
    cord = [(-0.078, -0.069, 0.018), (-0.080, -0.085, 0.010)]
    for step in range(37):
        angle = math.tau * step / 6
        cord.append((-0.080 + 0.019 * step / 6, -0.085 + 0.0065 * math.sin(angle),
                     0.008 + 0.005 * math.cos(angle)))
    cord.extend([(0.049, -0.081, 0.004), (0.068, -0.080, 0.004)])
    tube(group, "Coiled headphone cord", cord, 0.002, "Black rubber", bevel_resolution=1)
    box(group, "Jack grip", (0.071, -0.080, 0.004), (0.014, 0.008, 0.008), "Dark tobacco", 0.002)
    box(group, "Headphone jack", (0.081, -0.080, 0.004), (0.010, 0.004, 0.004), "Fixed silver", 0.001)


def build_graphing_calculator(group):
    loft(group, "Beveled graphite case", [
        ring(0.097, -0.086, 0.086, 0.008, 0),
        ring(0.112, -0.093, 0.093, 0.009, 0.008),
        [(x, y, 0.024 + y * 0.09) for x, y, _ in ring(0.108, -0.091, 0.091, 0.009, 0)],
    ], "Charcoal metal")
    face = ((0, 0, 0.024), math.atan(0.09))
    framed_box(group, "Recessed display surround", face, (0, 0.050, 0.001), (0.092, 0.066, 0.006),
               "Graphite plastic", 0.003)
    framed_box(group, "Olive LCD", face, (0, 0.050, 0.0042), (0.078, 0.051, 0.0011),
               "LCD olive", 0.0005)
    framed_box(group, "Horizontal axis", face, (0, 0.038, 0.005), (0.069, 0.0017, 0.0005), "Olive display ink")
    framed_box(group, "Vertical axis", face, (-0.019, 0.050, 0.005), (0.0017, 0.044, 0.0005), "Olive display ink")
    rotation = Euler((face[1], 0, 0)).to_matrix()
    graph = [Vector(face[0]) + rotation @ Vector((x, y, 0.0056)) for x, y in (
        (-0.032, 0.032), (-0.020, 0.035), (-0.009, 0.042), (0.003, 0.046),
        (0.014, 0.047), (0.023, 0.054), (0.033, 0.069),
    )]
    tube(group, "Plotted curve", graph, 0.00165, "CRT phosphor")
    for i in range(5):
        framed_box(group, "Graph function key", face, ((i - 2) * 0.017, 0.010, 0.002),
                   (0.012, 0.008, 0.004), "Light silver", 0.001)
    for row in range(4):
        for col in range(3):
            framed_box(group, "Numeric key", face, (-0.034 + col * 0.018, -0.027 - row * 0.015, 0.003),
                       (0.013, 0.010, 0.005), "90s keys", 0.0014)
    framed_box(group, "Cursor rocker vertical", face, (0.029, -0.026, 0.0036),
               (0.013, 0.030, 0.006), "Graphite plastic", 0.0015)
    framed_box(group, "Cursor rocker horizontal", face, (0.029, -0.026, 0.0036),
               (0.029, 0.012, 0.006), "Graphite plastic", 0.0015)
    for y, material in ((-0.054, "Light silver"), (-0.070, "Muted ochre")):
        framed_box(group, "Wide operation key", face, (0.029, y, 0.003),
                   (0.032, 0.010, 0.005), material, 0.0014)


def build_desktop_digitizer(group):
    loft(group, "Stacked digitizer housing", [
        ring(0.205, -0.077, 0.071, 0.008, 0),
        ring(0.217, -0.083, 0.078, 0.008, 0.005),
        ring(0.217, -0.083, 0.078, 0.008, 0.030),
        ring(0.208, -0.078, 0.073, 0.008, 0.037),
    ], "Warm ivory")
    box(group, "Case seam", (0, -0.0025, 0.013), (0.218, 0.162, 0.004), "Graphite plastic", 0.001)
    box(group, "Tablet surround", (-0.018, -0.007, 0.038), (0.165, 0.120, 0.005),
        "Graphite plastic", 0.002)
    box(group, "Matte digitizer surface", (-0.018, -0.007, 0.040), (0.151, 0.106, 0.0024),
        "Graphite detail", 0.001)
    for x in (-0.084, 0.048):
        for y in (-0.050, 0.036):
            box(group, "Active area corner", (x, y, 0.0414), (0.011, 0.0018, 0.0005), "Workstation keys")
            box(group, "Active area corner", (x, y, 0.0414), (0.0018, 0.011, 0.0005), "Workstation keys")
    for x in (-0.085, -0.061, -0.037, -0.013):
        box(group, "Programmable function pad", (x, 0.062, 0.039), (0.016, 0.011, 0.005),
            "90s keys", 0.0015)
    box(group, "Status light", (0.049, 0.061, 0.038), (0.009, 0.004, 0.002),
        "Indicator mint", 0.0005)
    box(group, "Stylus cradle", (0.087, -0.009, 0.038), (0.021, 0.119, 0.005),
        "Graphite plastic", 0.002)
    for name, y, radius, length, material in (
        ("Stylus barrel", 0.008, 0.0075, 0.074, "Fixed silver"),
        ("Stylus grip", -0.035, 0.0078, 0.024, "Black rubber"),
        ("Stylus nib", -0.050, 0.0028, 0.009, "Graphite detail"),
    ):
        disc(group, name, (0.087, y, 0.048), radius, length, material, math.pi / 2, sides=10)
    tube(group, "Tethered stylus cable", [
        (0.087, 0.045, 0.048), (0.088, 0.062, 0.046), (0.089, 0.078, 0.035),
        (0.084, 0.090, 0.020), (0.070, 0.094, 0.012), (0.054, 0.092, 0.012),
        (0.046, 0.085, 0.014), (0.044, 0.076, 0.018),
    ], 0.0018, "Black rubber", bevel_resolution=1)


def build_stacked_in_out_tray(group):
    for x in (-0.080, 0.080):
        for y in (-0.068, 0.061):
            box(group, "Plastic foot", (x, y, 0.003), (0.021, 0.022, 0.006), "Black rubber", 0.002)
    for shelf, height, offset in (("Lower", 0.005, -0.009), ("Upper", 0.073, 0.013)):
        box(group, shelf + " molded tray floor", (0, offset, height + 0.005), (0.197, 0.188, 0.010),
            "Oxblood plastic", 0.005)
        box(group, shelf + " back lip", (0, offset + 0.086, height + 0.018),
            (0.190, 0.013, 0.028), "Oxblood plastic", 0.004)
        for x in (-0.091, 0.091):
            beam(group, shelf + " rising side lip", (x, offset - 0.088, height + 0.012),
                 (x, offset + 0.086, height + 0.024), (0.013, 0.016), "Oxblood plastic")
        for x in (-0.068, 0.068):
            box(group, shelf + " front lip", (x, offset - 0.087, height + 0.011),
                (0.058, 0.013, 0.014), "Oxblood plastic", 0.003)
    for x in (-0.088, 0.088):
        for y in (-0.047, 0.069):
            box(group, "Stacking post", (x, y, 0.046), (0.017, 0.016, 0.067), "Graphite plastic", 0.003)
    box(group, "Outgoing manila folder", (-0.008, -0.018, 0.021), (0.148, 0.148, 0.011),
        "Tan keys", 0.002, (0, 0, math.radians(-3)))
    box(group, "Folder tab", (0.039, -0.090, 0.021), (0.048, 0.014, 0.011),
        "Muted ochre", 0.001)
    box(group, "Incoming paper stack", (0.008, 0.009, 0.089), (0.144, 0.151, 0.012),
        "Paper", 0.002, (0, 0, math.radians(3)))
    for y, width in ((-0.026, 0.067), (-0.035, 0.087), (-0.044, 0.051)):
        box(group, "Typed paper line", (-0.004, y, 0.0952), (width, 0.002, 0.0005), "Paper ink")


def build_multiline_lcd_phone(group):
    slope = 0.122
    loft(group, "Tapered business phone case", [
        ring(0.183, -0.085, 0.085, 0.009, 0),
        ring(0.200, -0.091, 0.090, 0.010, 0.007),
        [(x, y, 0.029 + y * slope) for x, y, _ in ring(0.196, -0.088, 0.088, 0.010, 0)],
    ], "Charcoal metal")
    face = ((0, 0, 0.029), math.atan(slope))
    framed_box(group, "Molded handset recess", face, (-0.060, 0, 0.001),
               (0.060, 0.157, 0.006), "Graphite detail", 0.005)
    for y in (-0.055, 0.056):
        framed_box(group, "Cradle saddle", face, (-0.060, y, 0.004),
                   (0.045, 0.027, 0.010), "Graphite plastic", 0.004)
        framed_box(group, "Handset end", face, (-0.060, y, 0.015),
                   (0.051, 0.045, 0.021), "Graphite plastic", 0.007)
    framed_box(group, "Lengthwise handset grip", face, (-0.060, 0.004, 0.020),
               (0.033, 0.123, 0.018), "Graphite plastic", 0.007)
    cable(group, "Handset lead", [(-0.061, -0.076, 0.034), (-0.068, -0.091, 0.023),
          (-0.075, -0.101, 0.012), (-0.084, -0.101, 0.010), (-0.092, -0.094, 0.010),
          (-0.093, -0.084, 0.011)])
    framed_box(group, "LCD bezel", face, (0.031, 0.051, 0.002),
               (0.113, 0.047, 0.007), "Graphite detail", 0.004)
    framed_box(group, "Two-line LCD", face, (0.031, 0.051, 0.0059),
               (0.101, 0.034, 0.0015), "LCD olive", 0.001)
    for x, y, width in ((0.024, 0.057, 0.066), (0.018, 0.045, 0.054), (0.065, 0.045, 0.017)):
        framed_box(group, "LCD status text", face, (x, y, 0.0068),
                   (width, 0.0031, 0.0007), "Olive display ink")
    for row in range(4):
        for col in range(3):
            framed_box(group, "Dialing key", face, (-0.009 + col * 0.019, 0.002 - row * 0.018, 0.003),
                       (0.014, 0.013, 0.006), "Light silver", 0.0018)
    for row in range(4):
        y = 0.007 - row * 0.017
        framed_box(group, "Line selection key", face, (0.068, y, 0.003),
                   (0.032, 0.009, 0.006), "Graphite plastic", 0.0015)
        framed_box(group, "Line lamp", face, (0.054, y, 0.0064),
                   (0.005, 0.004, 0.001), "Muted red control" if row == 0 else "Muted ochre")
    framed_box(group, "Speaker key", face, (0.065, -0.065, 0.003),
               (0.034, 0.011, 0.006), "Muted ochre", 0.002)


def build_compact_pen_tablet(group):
    loft(group, "Thin sculpted tablet shell", [
        ring(0.132, -0.056, 0.053, 0.012, 0.000),
        ring(0.147, -0.062, 0.061, 0.013, 0.006),
        ring(0.142, -0.060, 0.059, 0.013, 0.015),
    ], "Silver plastic")
    box(group, "Inlaid drawing surface surround", (0, -0.002, 0.016), (0.118, 0.089, 0.004),
        "Graphite plastic", 0.002)
    box(group, "Matte active pad", (0, -0.003, 0.0185), (0.107, 0.077, 0.002),
        "Graphite detail", 0.001)
    for x in (-0.047, 0.047):
        for y in (-0.035, 0.029):
            box(group, "Active corner mark", (x, y, 0.0197), (0.0055, 0.0055, 0.0005),
                "Workstation keys")
    box(group, "Status lens", (0.035, 0.050, 0.016), (0.011, 0.004, 0.002),
        "Indicator mint", 0.0006)
    box(group, "Recessed badge", (-0.036, 0.050, 0.0156), (0.021, 0.004, 0.0014),
        "Fixed silver", 0.0004)
    cable(group, "Rear tablet cord", [(0.032, 0.058, 0.008), (0.035, 0.067, 0.006),
          (0.046, 0.075, 0.004), (0.065, 0.078, 0.004), (0.083, 0.077, 0.004)])
    tip = Vector((0.087, -0.059, 0.006))
    axis = Vector((0.16, 1, 0)).normalized()
    for name, distance, radius, length, material in (
        ("Pen tip", 0.005, 0.0021, 0.010, "Black rubber"),
        ("Rubber grip", 0.021, 0.0055, 0.024, "Graphite plastic"),
        ("Pen barrel", 0.056, 0.0055, 0.053, "Light silver"),
        ("Pen end cap", 0.085, 0.0048, 0.008, "Graphite detail"),
    ):
        part = disc(group, name, tip + axis * distance, radius, length, material, sides=12)
        part.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()


def build_flip_cover_calculator(group):
    x = 0.041
    box(group, "Scientific calculator case", (x, 0, 0.009), (0.079, 0.156, 0.018),
        "Silver plastic", 0.005)
    box(group, "Recessed display rim", (x, 0.048, 0.0186), (0.065, 0.029, 0.004),
        "Graphite detail", 0.002)
    box(group, "Narrow olive LCD", (x, 0.048, 0.0208), (0.057, 0.022, 0.0015), "LCD olive", 0.001)
    segments = (
        (0, 0.0060, 0.0046, 0.0012), (0, 0, 0.0046, 0.0012), (0, -0.0060, 0.0046, 0.0012),
        (-0.0025, 0.003, 0.0012, 0.0046), (0.0025, 0.003, 0.0012, 0.0046),
        (-0.0025, -0.003, 0.0012, 0.0046), (0.0025, -0.003, 0.0012, 0.0046),
    )
    for digit_x, active in ((0.034, (0, 1, 2, 4, 5)), (0.045, (0, 4, 6)), (0.054, (4, 6)), (0.063, range(7))):
        for index in active:
            offset_x, offset_y, width, depth = segments[index]
            box(group, "LCD digit segment", (digit_x + offset_x, 0.048 + offset_y, 0.0218),
                (width, depth, 0.0005), "Olive display ink")
    box(group, "LCD decimal point", (0.0395, 0.042, 0.0218), (0.0014, 0.0014, 0.0005), "Olive display ink")
    for row in range(6):
        for col in range(5):
            material = "Graphite detail" if row < 2 or col >= 3 else "Light silver"
            if (row, col) in ((0, 0), (5, 4)):
                material = "Muted ochre"
            box(group, "Scientific key", (x + (col - 2) * 0.0125, 0.024 - row * 0.0165, 0.020),
                (0.0094, 0.0105, 0.0045), material, 0.0012)
    hinge_x = -0.003
    for y in (-0.050, 0.050):
        disc(group, "Cover hinge", (hinge_x, y, 0.008), 0.0055, 0.020,
             "Fixed silver", math.pi / 2, sides=12)
    tilt = (0, math.radians(6), 0)
    cover = ((hinge_x, 0, 0.006), tilt)
    framed_box(group, "Open flip cover", cover, (-0.038, 0, 0), (0.077, 0.158, 0.008),
               "Graphite plastic", 0.0035)
    for y in (-0.061, 0.060):
        framed_box(group, "Cover stop", cover, (-0.039, y, 0.005), (0.054, 0.009, 0.005),
                   "Graphite plastic", 0.0016)
    framed_box(group, "Quick-reference card", cover, (-0.038, -0.005, 0.005), (0.054, 0.092, 0.0017),
               "Paper", 0.0015)
    for y, width in ((0.028, 0.036), (0.010, 0.032), (-0.004, 0.040), (-0.018, 0.031), (-0.032, 0.039)):
        framed_box(group, "Reference card line", cover, (-0.040, y, 0.006), (width, 0.0021, 0.0005), "Paper ink")


def build_upright_file_sorter(group):
    box(group, "Molded sorter base", (0, 0, 0.006), (0.184, 0.144, 0.012),
        "Silver plastic", 0.004)
    divider_tops = ((-0.062, 0.031), (-0.024, 0.052), (0.015, 0.075), (0.062, 0.116))
    for y, top in divider_tops:
        box(group, "Stepped file divider", (0, y, (0.011 + top) / 2),
            (0.164, 0.006, top - 0.011), "Graphite plastic", 0.002)
        box(group, "Rounded divider rail", (0, y, top), (0.173, 0.009, 0.007),
            "Silver plastic", 0.002)
    for x in (-0.087, 0.087):
        box(group, "Side sill", (x, 0, 0.018), (0.010, 0.134, 0.018), "Silver plastic", 0.0025)
        beam(group, "Raked side rail", (x, -0.062, 0.027), (x, 0.062, 0.111),
             (0.012, 0.013), "Silver plastic")
        beam(group, "Back upright", (x, 0.062, 0.016), (x, 0.062, 0.112),
             (0.012, 0.013), "Silver plastic")
    for y, height, tab_x, material in (
        (-0.051, 0.075, -0.043, "Tan keys"), (-0.011, 0.098, -0.007, "Paper"), (0.029, 0.122, 0.037, "LCD olive"),
    ):
        frame = ((0, y, 0.013), math.radians(-11))
        framed_box(group, "Upright file folder", frame, (0, 0, height / 2), (0.137, 0.008, height),
                   material, 0.0018)
        framed_box(group, "Stepped folder tab", frame, (tab_x, 0, height + 0.003),
                   (0.038, 0.0075, 0.012), material, 0.0016)
        framed_box(group, "Folder label", frame, (tab_x, -0.004, height + 0.004),
                   (0.024, 0.0011, 0.0046), "Ivory dial", 0.0004)
    box(group, "Front label pocket", (0, -0.067, 0.025), (0.064, 0.004, 0.014), "Graphite detail", 0.001)
    box(group, "Front label", (0, -0.0695, 0.025), (0.050, 0.0015, 0.008), "Paper", 0.0006)


def build_wired_headphones_on_stand(group):
    foot = disc(group, "Weighted stand base", (0, 0, 0.006), 0.061, 0.012, "Graphite plastic", sides=20)
    foot.scale.x = 1.13
    collar = disc(group, "Base rim", (0, 0, 0.0105), 0.056, 0.007, "Graphite plastic", sides=20)
    collar.scale.x = 1.12
    box(group, "Stand upright", (0, 0.020, 0.114), (0.014, 0.019, 0.204), "Graphite plastic", 0.0035)
    box(group, "Hanger saddle", (0, 0.006, 0.219), (0.039, 0.050, 0.013), "Graphite plastic", 0.004)
    box(group, "Saddle padding", (0, -0.002, 0.224), (0.030, 0.028, 0.004), "Black rubber", 0.001)

    band = []
    liner = []
    for step in range(17):
        theta = math.pi * step / 16
        cos, sin = math.cos(theta), math.sin(theta)
        band.append([(rx * cos, y, 0.153 + rz * sin) for rx, rz, y in (
            (0.086, 0.084, 0.011), (0.078, 0.078, 0.011),
            (0.078, 0.078, -0.012), (0.086, 0.084, -0.012),
        )])
        if 3 <= step <= 13:
            liner.append([(rx * cos, y, 0.153 + rz * sin) for rx, rz, y in (
                (0.079, 0.079, 0.010), (0.070, 0.073, 0.010),
                (0.070, 0.073, -0.011), (0.079, 0.079, -0.011),
            )])
    loft(group, "Arched headband", band, "Charcoal metal")
    loft(group, "Padded headband liner", liner, "Black rubber")
    for side in (-1, 1):
        box(group, "Brushed slider", (side * 0.081, 0, 0.144),
            (0.012, 0.013, 0.025), "Fixed silver", 0.0025)
        for name, x, radius, thickness, material in (
            ("Oval earcup housing", 0.075, 0.025, 0.022, "Charcoal metal"),
            ("Earcup trim", 0.063, 0.026, 0.009, "Fixed silver"),
            ("Over-ear cushion", 0.053, 0.0245, 0.015, "Black rubber"),
            ("Outer earcup insert", 0.087, 0.018, 0.004, "Graphite detail"),
        ):
            cup = disc(group, name, (side * x, -0.006, 0.114), radius, thickness, material, sides=16)
            cup.rotation_euler.y = math.pi / 2
            cup.scale.x = 1.31

    cord = [(-0.075, -0.010, 0.085), (-0.072, -0.011, 0.063), (-0.063, -0.022, 0.028),
            (-0.053, -0.029, 0.016), (-0.035, -0.032, 0.016)]
    for index in range(22):
        theta = math.tau * (0.5 + index / 16)
        radius = 0.021 - index * 0.00034
        cord.append((-0.014 + radius * math.cos(theta), -0.032 + radius * math.sin(theta), 0.016))
    cord.extend([(0.008, -0.046, 0.016), (0.016, -0.054, 0.016), (0.023, -0.061, 0.014),
                 (0.025, -0.064, 0.005)])
    tube(group, "Loose cable coil", cord, 0.0017, "Black rubber", bevel_resolution=1)
    box(group, "Plug barrel", (0.029, -0.064, 0.005), (0.014, 0.007, 0.009), "Graphite detail", 0.0015)
    box(group, "Plug tip", (0.039, -0.064, 0.005), (0.008, 0.003, 0.003), "Fixed silver", 0.0007)


def build_call_center_handset(group):
    loft(group, "Compact phone base", [
        ring(0.097, -0.068, 0.057, 0.009, 0),
        ring(0.109, -0.073, 0.063, 0.010, 0.009),
        [(x, y, 0.020 + y * 0.12) for x, y, _ in ring(0.104, -0.070, 0.060, 0.009, 0)],
    ], "Silver plastic")
    box(group, "Raised rear cradle", (0, 0.024, 0.039), (0.064, 0.054, 0.048), "Graphite plastic", 0.008)
    dock = ((0, 0.020, 0.096), math.radians(-13))
    framed_box(group, "Cradle backing", dock, (0, 0.012, -0.005),
               (0.037, 0.018, 0.104), "Graphite plastic", 0.006)
    for z, size in ((-0.051, (0.041, 0.025, 0.038)), (0.042, (0.045, 0.026, 0.035))):
        framed_box(group, "Handset end housing", dock, (0, -0.009, z), size, "Graphite plastic", 0.006)
    framed_box(group, "Slim handset grip", dock, (0, -0.010, -0.002),
               (0.028, 0.018, 0.083), "Graphite plastic", 0.004)
    framed_box(group, "Inset earpiece", dock, (0, -0.024, 0.041),
               (0.029, 0.004, 0.020), "Black rubber", 0.001)
    for z in (0.036, 0.041, 0.046):
        framed_box(group, "Earpiece grille slot", dock, (0, -0.0263, z),
                   (0.019, 0.0008, 0.0018), "Fixed silver")
    framed_box(group, "Mouthpiece face", dock, (0, -0.023, -0.051),
               (0.026, 0.004, 0.015), "Black rubber", 0.002)
    face = ((0, 0, 0.020), math.atan(0.12))
    framed_box(group, "Number-pad recess", face, (-0.015, -0.035, 0.002), (0.052, 0.062, 0.006),
               "Graphite detail", 0.003)
    for row in range(4):
        for col in range(3):
            framed_box(group, "Number key", face, (-0.031 + col * 0.016, -0.013 - row * 0.014, 0.006),
                       (0.012, 0.0095, 0.005), "Light silver", 0.0015)
    for y, material in ((-0.016, "Muted red control"), (-0.034, "Muted ochre"), (-0.052, "CRT inner shield")):
        framed_box(group, "Large line key", face, (0.029, y, 0.0025),
                   (0.024, 0.011, 0.006), material, 0.0018)
    tube(group, "Handset cord", [(0.018, 0.012, 0.041), (0.034, 0.014, 0.035),
         (0.049, 0.016, 0.022), (0.055, 0.024, 0.005), (0.053, 0.039, 0.004),
         (0.046, 0.052, 0.005), (0.035, 0.056, 0.010)], 0.002, "Black rubber", bevel_resolution=1)


def build_tilted_pen_display(group):
    face = ((0, -0.010, 0.064), math.radians(31))
    framed_box(group, "Thick display shell", face, (0, 0, 0), (0.198, 0.148, 0.020),
               "Silver plastic", 0.007)
    framed_box(group, "Deep screen surround", face, (-0.007, 0.002, 0.010),
               (0.163, 0.116, 0.008), "Graphite plastic", 0.004)
    framed_box(group, "Dark LCD glass", face, (-0.007, 0.002, 0.0139),
               (0.149, 0.101, 0.0028), "Black rubber", 0.0015)
    display_panel(group, "Drawing workspace", face, (-0.007, 0.002, 0.0157),
                  (0.147, 0.099, 0.0009), "Graphite detail")
    display_panel(group, "Pale canvas", face, (-0.001, 0.002, 0.0166),
                  (0.117, 0.076, 0.0009), "Frosted ivory")
    for y in (-0.024, -0.010, 0.004, 0.018, 0.032):
        display_panel(group, "Drawing tool button", face, (-0.067, y, 0.0166),
                      (0.007, 0.007, 0.0009), "CRT inner shield")
    origin = Vector(face[0])
    tilt = Euler((face[1], 0, 0)).to_matrix()
    sketch = [origin + tilt @ Vector((x, y, 0.01725)) for x, y in (
        (-0.034, -0.018), (-0.019, 0.005), (-0.003, 0.014), (0.019, 0.010),
        (0.036, -0.003), (0.024, -0.016), (0.003, -0.020), (-0.034, -0.018),
    )]
    stroke = tube(group, "Sample drawing outline", sketch, 0.00165, "Paper ink")
    stroke["export_part"] = "powered"
    for y, material in ((-0.035, "CRT inner shield"), (-0.017, "Graphite detail"), (0.001, "Graphite detail")):
        framed_box(group, "Physical shortcut key", face, (0.080, y, 0.011),
                   (0.013, 0.011, 0.005), material, 0.0016)
    for x in (-0.061, 0.061):
        box(group, "Front rubber desk foot", (x, -0.061, 0.010), (0.040, 0.036, 0.020),
            "Graphite plastic", 0.004)
        beam(group, "Angled kickstand leg", (x, 0.029, 0.075), (x, 0.076, 0.012),
             (0.017, 0.013), "Graphite plastic")
    box(group, "Kickstand crossbar", (0, 0.075, 0.008), (0.140, 0.027, 0.016),
        "Graphite plastic", 0.004)
    framed_box(group, "Raised side cradle", face, (0.112, -0.009, 0.003), (0.034, 0.105, 0.014),
               "Graphite plastic", 0.003)
    for name, y, radius, length, material in (
        ("Stylus nib", -0.057, 0.0024, 0.008, "Graphite detail"),
        ("Stylus grip", -0.043, 0.005, 0.023, "Black rubber"),
        ("Stylus body", -0.009, 0.005, 0.048, "Light silver"),
    ):
        disc(group, name, origin + tilt @ Vector((0.112, y, 0.014)),
             radius, length, material, math.pi / 2 + face[1], sides=12)


def build_programmable_numeric_pad(group):
    slope = 0.105
    loft(group, "Low angled numeric-pad case", [
        ring(0.130, -0.071, 0.059, 0.009, 0),
        ring(0.145, -0.077, 0.065, 0.011, 0.007),
        [(x, y, 0.021 + y * slope) for x, y, _ in ring(0.141, -0.074, 0.063, 0.010, 0)],
    ], "Charcoal metal")
    face = ((0, 0, 0.021), math.atan(slope))
    framed_box(group, "Key deck", face, (0, -0.022, 0.002),
               (0.128, 0.090, 0.007), "Graphite plastic", 0.004)
    framed_box(group, "Recessed totals display bezel", face, (-0.007, 0.041, 0.002),
               (0.107, 0.031, 0.006), "Graphite detail", 0.002)
    framed_box(group, "Small totals LCD", face, (-0.005, 0.041, 0.0057),
               (0.094, 0.021, 0.0015), "LCD olive", 0.001)
    segments = (
        (0, 0.006, 0.0048, 0.0012), (0, 0, 0.0048, 0.0012), (0, -0.006, 0.0048, 0.0012),
        (-0.0026, 0.003, 0.0012, 0.0046), (0.0026, 0.003, 0.0012, 0.0046),
        (-0.0026, -0.003, 0.0012, 0.0046), (0.0026, -0.003, 0.0012, 0.0046),
    )
    for x, active in ((0.010, range(7)), (0.022, (0, 1, 2, 3, 6)), (0.032, (0, 2, 3, 4, 5, 6))):
        for index in active:
            dx, dy, width, depth = segments[index]
            framed_box(group, "Total LCD digit", face, (x + dx, 0.041 + dy, 0.0068),
                       (width, depth, 0.0005), "Olive display ink")
    framed_box(group, "LCD decimal point", face, (0.016, 0.035, 0.0068),
               (0.0014, 0.0014, 0.0005), "Olive display ink")
    for row in range(4):
        y = 0.007 - row * 0.019
        for col in range(3):
            framed_box(group, "Numeric key", face, (-0.023 + col * 0.020, y, 0.007),
                       (0.016, 0.014, 0.0055), "Light silver", 0.0018)
        framed_box(group, "Programmable bank key", face, (-0.049, y, 0.007),
                   (0.017, 0.014, 0.0055), "Muted ochre" if row == 0 else "CRT inner shield", 0.0018)
    for y in (0.007, -0.012):
        framed_box(group, "Arithmetic key", face, (0.043, y, 0.007),
                   (0.023, 0.014, 0.0055), "Fixed silver", 0.0018)
    framed_box(group, "Tall enter key", face, (0.043, -0.039, 0.007), (0.023, 0.033, 0.0055),
               "CRT inner shield", 0.002)
    box(group, "Cable strain relief", (0.021, 0.065, 0.008), (0.014, 0.014, 0.011), "Black rubber", 0.003)
    tube(group, "Keypad cord", [(0.021, 0.070, 0.008), (0.021, 0.079, 0.006), (0.013, 0.086, 0.004),
         (-0.001, 0.089, 0.003), (-0.019, 0.087, 0.003)], 0.0019, "Black rubber", bevel_resolution=1)


def build_desktop_task_display(group):
    box(group, "Weighted stand base", (0, 0.016, 0.006), (0.123, 0.111, 0.012), "Graphite plastic", 0.006)
    beam(group, "Angled stand neck", (0, 0.037, 0.010), (0, 0.040, 0.094),
         (0.035, 0.023), "Graphite plastic")
    box(group, "Rear mounting block", (0, 0.028, 0.093), (0.056, 0.024, 0.047), "Graphite plastic", 0.004)
    face = ((0, 0.006, 0.121), math.radians(-12))
    framed_box(group, "Chunky portrait frame", face, (0, 0, 0), (0.130, 0.027, 0.164),
               "Silver plastic", 0.007)
    framed_box(group, "Dark screen surround", face, (0, -0.014, 0.011), (0.113, 0.010, 0.130),
               "Graphite plastic", 0.003)
    framed_box(group, "Inactive LCD", face, (0, -0.0194, 0.011), (0.099, 0.002, 0.116),
               "Black rubber", 0.0014)
    display_panel(group, "Pale monochrome checklist", face, (0, -0.0207, 0.011),
                  (0.098, 0.0007, 0.115), "LCD olive")
    display_panel(group, "Checklist title bar", face, (0, -0.0213, 0.054), (0.090, 0.0006, 0.014),
                  "CRT inner shield")
    display_panel(group, "Title text", face, (-0.020, -0.0218, 0.055), (0.036, 0.0005, 0.0038),
                  "Frosted ivory")
    for index, (z, width) in enumerate(((0.032, 0.046), (0.012, 0.056), (-0.008, 0.041), (-0.028, 0.052))):
        display_panel(group, "Checklist box", face, (-0.035, -0.0213, z),
                      (0.011, 0.0007, 0.011), "Olive display ink")
        if index >= 2:
            display_panel(group, "Unchecked box center", face, (-0.035, -0.0219, z),
                          (0.006, 0.0006, 0.006), "LCD olive")
        display_panel(group, "Task text line", face, (-0.023 + width / 2, -0.0213, z),
                      (width, 0.0006, 0.0035), "Graphite detail")
    for x in (-0.034, -0.010, 0.014):
        framed_box(group, "Control key", face, (x, -0.0142, -0.065), (0.014, 0.004, 0.009),
                   "Graphite detail", 0.0013)
    framed_box(group, "Small status lens", face, (0.039, -0.0143, -0.065), (0.008, 0.003, 0.004),
               "CRT inner shield", 0.0007)


def build_folding_wired_headphones(group):
    def rounded_outline(width, depth, center_y, height):
        profile = []
        for step in range(24):
            angle = math.tau * step / 24
            cos, sin = math.cos(angle), math.sin(angle)
            x = width / 2 * math.copysign(abs(cos) ** 0.72, cos)
            y = center_y + depth / 2 * math.copysign(abs(sin) ** 0.72, sin)
            profile.append((x, y, height))
        return profile

    loft(group, "Recessed lower case", [
        rounded_outline(0.166, 0.108, -0.027, 0),
        rounded_outline(0.184, 0.125, -0.027, 0.009),
        rounded_outline(0.183, 0.123, -0.027, 0.023),
        rounded_outline(0.167, 0.105, -0.027, 0.023),
        rounded_outline(0.153, 0.093, -0.027, 0.010),
    ], "Navy plastic")
    loft(group, "Dark felt tray", [
        rounded_outline(0.150, 0.092, -0.027, 0.010),
        rounded_outline(0.163, 0.102, -0.027, 0.014),
    ], "Graphite detail")
    lower_zip = rounded_outline(0.179, 0.121, -0.027, 0.024)
    tube(group, "Lower zipper piping", [*lower_zip, lower_zip[0]], 0.0018, "Black rubber")

    lid = ((0, 0.029, 0.022), math.radians(63))
    lid_origin = Vector(lid[0])
    tilt = Euler((lid[1], 0, 0)).to_matrix()
    lid_rings = [
        rounded_outline(0.166, 0.104, 0.056, -0.006),
        rounded_outline(0.184, 0.117, 0.056, 0.000),
        rounded_outline(0.182, 0.115, 0.056, 0.010),
        rounded_outline(0.167, 0.100, 0.056, 0.010),
        rounded_outline(0.153, 0.086, 0.056, 0.000),
    ]
    loft(group, "Open clamshell lid", [[lid_origin + tilt @ Vector(point) for point in layer]
         for layer in lid_rings], "Navy plastic")
    upper_zip = [lid_origin + tilt @ Vector(point) for point in rounded_outline(0.179, 0.113, 0.056, 0.011)]
    tube(group, "Lid zipper piping", [*upper_zip, upper_zip[0]], 0.0018, "Black rubber")
    box(group, "Fabric hinge", (0, 0.031, 0.020), (0.088, 0.012, 0.018),
        "Black rubber", 0.003)
    framed_box(group, "Elastic mesh pocket", lid, (0, 0.049, 0.004), (0.131, 0.059, 0.006),
               "Graphite detail", 0.004)
    for y in (0.030, 0.038, 0.046, 0.054, 0.062):
        framed_box(group, "Pocket mesh stripe", lid, (0, y, 0.0072), (0.113, 0.0016, 0.001),
                   "Workstation keys", 0.0003)
    framed_box(group, "Elastic pocket rim", lid, (0, 0.078, 0.006), (0.134, 0.009, 0.005),
               "Fixed silver", 0.0016)
    framed_box(group, "Zipper pull", lid, (0.069, 0.082, 0.012), (0.008, 0.018, 0.003),
               "Fixed silver", 0.0017)

    band = []
    for step in range(17):
        angle = math.pi * step / 16
        cos, sin = math.cos(angle), math.sin(angle)
        band.append([(rx * cos, -0.038 + ry * sin, z) for rx, ry, z in (
            (0.068, 0.052, 0.019), (0.058, 0.042, 0.019),
            (0.058, 0.042, 0.034), (0.068, 0.052, 0.034),
        )])
    loft(group, "Nested low-profile headband", band, "Graphite plastic")
    for side in (-1, 1):
        box(group, "Folded swivel hinge", (side * 0.061, -0.046, 0.028), (0.013, 0.024, 0.015),
            "Fixed silver", 0.0025)
        for name, z, radius, thickness, material in (
            ("Padded ear cushion", 0.020, 0.024, 0.014, "Black rubber"),
            ("Swiveled earcup shell", 0.031, 0.025, 0.012, "Graphite plastic"),
            ("Earcup outer disc", 0.038, 0.017, 0.004, "Fixed silver"),
        ):
            cup = disc(group, name, (side * 0.046, -0.043, z), radius, thickness, material, sides=16)
            cup.scale.y = 1.11
    cord = [(-0.044, -0.062, 0.028), (-0.035, -0.066, 0.020), (-0.022, -0.064, 0.017)]
    for index in range(23):
        angle = math.tau * (0.52 + index / 16)
        radius = 0.015 - index * 0.00020
        cord.append((-0.007 + radius * math.cos(angle), -0.060 + radius * 0.67 * math.sin(angle), 0.017))
    cord.extend([(0.010, -0.067, 0.017), (0.019, -0.069, 0.017)])
    tube(group, "Tucked wired lead", cord, 0.00155, "Black rubber", bevel_resolution=1)
    box(group, "Plug grip", (0.023, -0.069, 0.017), (0.012, 0.006, 0.006), "Graphite detail", 0.0015)
    box(group, "Plug tip", (0.031, -0.069, 0.017), (0.007, 0.003, 0.003), "Fixed silver", 0.0008)


def build_conference_speakerphone(group):
    corners = [Vector((0, -0.108)), Vector((0.116, 0.070)), Vector((-0.116, 0.070))]
    outline = []
    for index, corner in enumerate(corners):
        entry = corner.lerp(corners[index - 1], 0.23)
        exit = corner.lerp(corners[(index + 1) % len(corners)], 0.23)
        for step in range(5):
            t = step / 4
            outline.append(entry.lerp(corner, t).lerp(corner.lerp(exit, t), t))
    loft(group, "Rounded triangular shell", [
        [(x * scale, y * scale, z) for x, y in outline]
        for scale, z in ((0.91, 0.004), (1, 0.012), (0.97, 0.026), (0.87, 0.035))
    ], "RGB case")
    rim = [(x * 0.98, y * 0.98, 0.023) for x, y in outline]
    tube(group, "Narrow perimeter trim", [*rim, rim[0]], 0.0017, "Graphite plastic")
    for x, y in ((0, -0.066), (-0.068, 0.045), (0.068, 0.045)):
        disc(group, "Rubber isolation foot", (x, y, 0.003), 0.009, 0.006, "Black rubber", sides=12)
    disc(group, "Round inset grille surround", (0, 0.012, 0.035), 0.053, 0.005, "Graphite detail", sides=24)
    disc(group, "Pressed speaker grille", (0, 0.012, 0.039), 0.047, 0.004, "RGB trim detail", sides=24)
    for row in range(-3, 4):
        for col in range(-3, 4):
            if row * row + col * col <= 12:
                disc(group, "Speaker perforation", (col * 0.0105, 0.012 + row * 0.0105, 0.0412),
                     0.0026, 0.0005, "Black rubber", sides=8)
    for x, y in ((-0.072, 0.043), (0.072, 0.043), (0, -0.080)):
        disc(group, "Microphone port", (x, y, 0.035), 0.004, 0.001, "Black rubber", sides=12)
    for x, material in ((-0.029, "CRT inner shield"), (0, "Muted red control"), (0.029, "Fixed silver")):
        box(group, "Call control", (x, -0.046, 0.0364), (0.020, 0.012, 0.004),
            material, 0.002)
    disc(group, "Small mute lens", (0, -0.059, 0.0355), 0.0032, 0.0018, "Pointing stick red", sides=10)


def build_studio_pen_display(group):
    face = ((-0.007, 0.005, 0.118), math.radians(47))
    framed_box(group, "Wide studio display housing", face, (0, 0, 0), (0.251, 0.147, 0.017),
               "RGB case", 0.006)
    framed_box(group, "Narrow screen bezel", face, (0.003, 0, 0.0085), (0.214, 0.126, 0.0055),
               "Graphite plastic", 0.0025)
    framed_box(group, "Dark unpowered glass", face, (0.003, 0, 0.0114), (0.202, 0.115, 0.0028),
               "RGB case detail", 0.0016)
    display_panel(group, "Drawing app background", face, (0.003, 0, 0.01325),
                  (0.200, 0.113, 0.0007), "Graphite detail")
    display_panel(group, "Landscape canvas", face, (0.005, -0.002, 0.0140),
                  (0.158, 0.089, 0.0007), "Frosted ivory")
    display_panel(group, "Canvas header", face, (0.004, 0.048, 0.0140), (0.190, 0.006, 0.0007), "Workstation keys")
    for y, material in ((-0.035, "RGB violet"), (-0.021, "CRT inner shield"), (-0.007, "Fixed silver"),
                        (0.007, "Fixed silver"), (0.021, "Frosted ivory"), (0.035, "CRT inner shield")):
        display_panel(group, "Drawing toolbar tile", face, (-0.086, y, 0.0140), (0.010, 0.009, 0.0007), material)
    for y in (-0.028, -0.012, 0.004, 0.020):
        display_panel(group, "Layer panel entry", face, (0.094, y, 0.0140), (0.010, 0.004, 0.0007), "Workstation keys")
    for name, points, material, depth in (
        ("Distant mountain silhouette", ((-0.066, -0.022), (-0.023, 0.026), (0.040, -0.022)), "CRT inner shield", 0.0146),
        ("Foreground mountain silhouette", ((-0.046, -0.025), (0.013, 0.013), (0.076, -0.025)), "Workstation keys", 0.0149),
    ):
        peak = mesh_object(group, name, [(x, y, depth) for x, y in points], [(2, 1, 0)], material,
                           face[0], (face[1], 0, 0))
        peak["export_part"] = "powered"
    display_panel(group, "Ground band", face, (0.005, -0.031, 0.0149), (0.146, 0.013, 0.0007), "CRT inner shield")

    for y in (-0.038, -0.021, -0.004, 0.013):
        framed_box(group, "Shortcut key on left bezel", face, (-0.112, y, 0.0097),
                   (0.010, 0.010, 0.0035), "Fixed silver", 0.0011)
    framed_box(group, "Dial on left bezel", face, (-0.112, 0.039, 0.0105),
               (0.014, 0.016, 0.005), "Graphite detail", 0.003)
    box(group, "Low weighted base", (-0.007, 0.021, 0.0065), (0.151, 0.119, 0.013),
        "Graphite plastic", 0.005)
    for x in (-0.057, 0.042):
        beam(group, "Short adjustable arm", (x, 0.046, 0.013), (x, 0.020, 0.112),
             (0.022, 0.019), "Graphite plastic")
        pivot = disc(group, "Silver arm pivot", (x, 0.023, 0.113), 0.012, 0.025, "Fixed silver", sides=12)
        pivot.rotation_euler.y = math.pi / 2
    box(group, "Weighted stylus cup", (0.123, 0.030, 0.013), (0.027, 0.041, 0.026),
        "Graphite plastic", 0.004)
    for name, z, radius, depth, material in (
        ("Stylus grip", 0.033, 0.0057, 0.027, "Black rubber"),
        ("Stylus body", 0.067, 0.0056, 0.046, "Light silver"),
        ("Stylus end cap", 0.093, 0.0048, 0.006, "Graphite detail"),
    ):
        disc(group, name, (0.123, 0.030, z), radius, depth, material, sides=12)


def build_round_key_desktop_calculator(group):
    loft(group, "Broad low calculator base", [
        ring(0.147, -0.072, 0.063, 0.009, 0.000),
        ring(0.165, -0.079, 0.070, 0.012, 0.009),
        ring(0.161, -0.077, 0.068, 0.011, 0.018),
    ], "Warm ivory")
    box(group, "Dark key surround", (0, -0.024, 0.019), (0.143, 0.098, 0.006),
        "Graphite plastic", 0.005)
    visor = ((0, 0.046, 0.031), math.radians(29))
    framed_box(group, "Raised display hood", visor, (0, 0, 0), (0.143, 0.044, 0.026),
               "Graphite plastic", 0.005)
    framed_box(group, "Recessed dark readout", visor, (0, -0.003, 0.0135),
               (0.124, 0.027, 0.0032), "RGB case detail", 0.0017)
    segments = (
        (0, 0.0077, 0.0058, 0.00135), (0, 0, 0.0058, 0.00135), (0, -0.0077, 0.0058, 0.00135),
        (-0.0032, 0.0038, 0.0013, 0.0060), (0.0032, 0.0038, 0.0013, 0.0060),
        (-0.0032, -0.0038, 0.0013, 0.0060), (0.0032, -0.0038, 0.0013, 0.0060),
    )
    for x, active in ((0.009, (1, 3, 4, 6)), (0.021, (0, 1, 2, 4, 5)),
                      (0.036, (0, 2, 3, 4, 5, 6)), (0.048, (0, 2, 3, 4, 5, 6))):
        for index in active:
            dx, dy, width, depth = segments[index]
            framed_box(group, "Pale segmented digit", visor, (x + dx, -0.003 + dy, 0.0155),
                       (width, depth, 0.0006), "Frosted ivory")
    framed_box(group, "Readout decimal point", visor, (0.028, -0.0107, 0.0155),
               (0.0019, 0.0019, 0.0006), "Frosted ivory")
    for row in range(4):
        for col in range(5):
            x = (col - 2) * 0.027
            y = 0.0105 - row * 0.023
            disc(group, "Circular key socket", (x, y, 0.0218), 0.0116, 0.003, "Graphite detail", sides=12)
            material = "Paper" if 0 < col < 4 else "Fixed silver"
            if (row, col) == (0, 0):
                material = "Muted red control"
            elif (row, col) == (3, 4):
                material = "CRT inner shield"
            disc(group, "Raised round key", (x, y, 0.0275), 0.0097, 0.010, material, sides=12)


def build_desktop_kanban_board(group):
    box(group, "Low weighted crossbar", (0, 0.009, 0.0055), (0.213, 0.096, 0.011),
        "Graphite plastic", 0.005)
    for x in (-0.074, 0.074):
        beam(group, "Angled rear support", (x, 0.042, 0.009), (x, 0.008, 0.078),
             (0.013, 0.014), "Graphite plastic")
    face = ((0, 0.004, 0.085), math.radians(-13))
    framed_box(group, "Wide metal frame", face, (0, 0, 0), (0.238, 0.015, 0.133),
               "Silver plastic", 0.004)
    framed_box(group, "Pale magnetic work surface", face, (0, -0.0079, 0), (0.223, 0.0025, 0.117),
               "Frosted ivory", 0.002)
    for x in (-0.037, 0.037):
        framed_box(group, "Vertical column divider", face, (x, -0.0094, -0.004),
                   (0.0028, 0.0012, 0.100), "Fixed silver")
    for x, material in ((-0.074, "Muted ochre"), (0, "CRT inner shield"), (0.074, "LCD olive")):
        framed_box(group, "Colored column header", face, (x, -0.0100, 0.044),
                   (0.059, 0.0024, 0.018), material, 0.002)
        framed_box(group, "Heading lettering", face, (x, -0.0115, 0.044),
                   (0.026, 0.0006, 0.0029), "Paper ink")

    for x, z, material in (
        (-0.080, 0.017, "Paper"), (-0.070, -0.018, "Muted ochre"),
        (-0.007, 0.015, "Frosted ivory"), (0.008, -0.021, "CRT inner shield"),
        (0.075, 0.016, "LCD olive"),
    ):
        framed_box(group, "Raised magnetic task card", face, (x, -0.0104, z),
                   (0.044, 0.0038, 0.025), material, 0.0017)
        framed_box(group, "Task card text", face, (x - 0.004, -0.0126, z + 0.0025),
                   (0.024, 0.0008, 0.0029), "Paper ink")
        framed_box(group, "Task card detail", face, (x - 0.007, -0.0126, z - 0.0044),
                   (0.018, 0.0007, 0.0022), "Paper ink")
    framed_box(group, "Lower marker ledge", face, (0, -0.011, -0.062),
               (0.216, 0.012, 0.008), "Graphite plastic", 0.0018)
    ledge = Vector(face[0]) + Euler((face[1], 0, 0)).to_matrix() @ Vector((0, -0.015, -0.056))
    marker_pen = disc(group, "Dry-erase marker", ledge + Vector((0.045, 0, 0)), 0.004,
                      0.060, "Paper", sides=12)
    marker_pen.rotation_euler.y = math.pi / 2
    cap = disc(group, "Marker cap", ledge + Vector((0.078, 0, 0)), 0.0045, 0.013,
               "Graphite detail", sides=12)
    cap.rotation_euler.y = math.pi / 2


def build_wireless_headphones_with_charging_cradle(group):
    loft(group, "Low weighted charging dock", [
        ring(0.179, -0.066, 0.058, 0.017, 0),
        ring(0.199, -0.075, 0.067, 0.018, 0.009),
        ring(0.196, -0.072, 0.066, 0.017, 0.019),
        ring(0.183, -0.066, 0.061, 0.015, 0.023),
    ], "RGB case")
    for x in (-0.071, 0.071):
        box(group, "Recessed charging well", (x, -0.032, 0.024), (0.049, 0.065, 0.007),
            "Black rubber", 0.004)
        box(group, "Cradle backrest", (x, -0.004, 0.034), (0.041, 0.019, 0.026),
            "RGB case", 0.004)
        box(group, "Front cradle lip", (x, -0.057, 0.026), (0.042, 0.012, 0.013),
            "RGB case", 0.003)
    box(group, "Inset charging light window", (0, -0.0742, 0.014), (0.055, 0.0038, 0.008),
        "Graphite detail", 0.002)
    display_panel(group, "Powered charging strip", ((0, 0, 0), 0), (0, -0.0763, 0.014),
                  (0.044, 0.0013, 0.003), "RGB cyan")

    resting_angle = math.radians(-38)
    orientation = Euler((resting_angle, 0, 0))
    rotation = orientation.to_matrix()
    origin = Vector((0, -0.034, 0.063))
    arc = []
    pad = []
    for step in range(17):
        angle = math.pi * step / 16
        cos, sin = math.cos(angle), math.sin(angle)
        arc.append([origin + rotation @ Vector((rx * cos, y, rz * sin)) for rx, rz, y in (
            (0.087, 0.091, 0.009), (0.080, 0.085, 0.009),
            (0.080, 0.085, -0.010), (0.087, 0.091, -0.010),
        )])
        if 4 <= step <= 12:
            pad.append([origin + rotation @ Vector((rx * cos, y, rz * sin)) for rx, rz, y in (
                (0.081, 0.086, 0.008), (0.072, 0.079, 0.008),
                (0.072, 0.079, -0.009), (0.081, 0.086, -0.009),
            )])
    loft(group, "Reclined wireless headband", arc, "Graphite plastic")
    loft(group, "Dark headband cushion", pad, "Black rubber")
    cup_rotation = (orientation.to_quaternion() @ Euler((0, math.pi / 2, 0)).to_quaternion()).to_euler()
    for side in (-1, 1):
        framed_box(group, "Satin pivot bracket", (origin, resting_angle), (side * 0.082, 0, -0.011),
                   (0.011, 0.014, 0.021), "Fixed silver", 0.0025)
        for name, x, radius, thickness, material in (
            ("Solid rounded earcup shell", 0.075, 0.024, 0.023, "Graphite plastic"),
            ("Outer earcup disc", 0.087, 0.020, 0.004, "Graphite plastic"),
            ("Earcup seam", 0.063, 0.0245, 0.006, "Fixed silver"),
            ("Soft dark cushion", 0.054, 0.0225, 0.014, "Black rubber"),
        ):
            position = origin + rotation @ Vector((side * x, -0.001, -0.018))
            cup = disc(group, name, position, radius, thickness, material, sides=20)
            cup.rotation_euler = cup_rotation
            cup.scale.x = 1.25


def build_desktop_communications_hub(group):
    box(group, "Low wide speaker base", (0, 0, 0.013), (0.194, 0.111, 0.026),
        "Silver plastic", 0.008)
    box(group, "Wide speaker cloth", (0, -0.050, 0.014), (0.169, 0.010, 0.016),
        "Graphite plastic", 0.003)
    for x in (-0.075, -0.066, -0.057, -0.048, 0.048, 0.057, 0.066, 0.075):
        box(group, "Speaker slot", (x, -0.0552, 0.013), (0.004, 0.001, 0.008), "Graphite detail")
    box(group, "Raised physical call bar", (0, -0.031, 0.0265), (0.066, 0.016, 0.005),
        "CRT inner shield", 0.0025)
    for x in (-0.047, 0.047):
        disc(group, "Auxiliary call key", (x, -0.031, 0.027), 0.0065, 0.003, "Graphite detail", sides=12)
    box(group, "Portrait screen neck", (0, 0.020, 0.037), (0.039, 0.034, 0.032),
        "Graphite plastic", 0.004)
    face = ((0, 0.013, 0.096), math.radians(-13))
    framed_box(group, "Portrait display housing", face, (0, 0, 0), (0.090, 0.017, 0.122),
               "Silver plastic", 0.0045)
    framed_box(group, "Inset black glass", face, (0, -0.009, -0.003), (0.079, 0.002, 0.104),
               "RGB case detail", 0.0013)
    framed_box(group, "Camera in the top bezel", face, (0, -0.009, 0.054), (0.006, 0.002, 0.004),
               "Graphite detail", 0.0008)
    display_panel(group, "Call screen background", face, (0, -0.0103, -0.003), (0.077, 0.0007, 0.102),
                  "Graphite detail")
    display_panel(group, "Call preview tile", face, (0, -0.0110, 0.008), (0.063, 0.0007, 0.058),
                  "CRT inner shield")
    for x, z, width, height, material in (
        (0, 0.014, 0.015, 0.014, "Frosted ivory"), (0, -0.0005, 0.029, 0.010, "Frosted ivory"),
        (0, 0.044, 0.033, 0.0034, "Fixed silver"), (-0.016, -0.041, 0.013, 0.008, "RGB cyan"),
        (0.016, -0.041, 0.013, 0.008, "Muted red control"),
    ):
        display_panel(group, "Call screen detail", face, (x, -0.0117, z), (width, 0.0006, height), material)


def build_ultrathin_pen_display(group):
    face = ((0, -0.010, 0.029), math.radians(16))
    framed_box(group, "Thin aluminum slate", face, (0, 0, 0), (0.236, 0.149, 0.009),
               "Brushed aluminum", 0.003)
    framed_box(group, "Edge-to-edge dark glass", face, (0, 0, 0.005), (0.225, 0.141, 0.0020),
               "RGB case detail", 0.0015)
    display_panel(group, "Drawing workspace", face, (0, 0, 0.0064), (0.222, 0.138, 0.0006),
                  "Graphite detail")
    display_panel(group, "Drawing paper", face, (0.005, 0.002, 0.0070), (0.180, 0.113, 0.0006),
                  "Paper")
    for y in (-0.047, -0.029, -0.011, 0.007, 0.025, 0.043):
        display_panel(group, "Thin toolbar icon", face, (-0.098, y, 0.0071),
                      (0.008, 0.007, 0.0006), "Fixed silver")
    origin = Vector(face[0])
    tilt = Euler((face[1], 0, 0)).to_matrix()
    for x, y, sx, sy in ((-0.017, 0.023, -1, 1), (0.028, -0.004, 1, 1), (-0.027, -0.015, -1, -1)):
        outline = [(0.0, 0.0), (0.005, 0.014), (0.020, 0.021), (0.037, 0.022),
                   (0.026, 0.008), (0.013, 0.001), (0, 0)]
        line = tube(group, "Leaf drawing outline", [origin + tilt @ Vector((x + px * sx, y + py * sy, 0.0080))
                    for px, py in outline], 0.00145, "CRT inner shield")
        line["export_part"] = "powered"
    stem = tube(group, "Stem drawing", [origin + tilt @ Vector((x, y, 0.0080))
                 for x, y in ((-0.030, -0.039), (-0.027, -0.015), (-0.006, -0.008),
                              (0.028, -0.004), (0.006, 0.012), (-0.017, 0.023))],
                0.00155, "Paper ink")
    stem["export_part"] = "powered"
    loft(group, "Shallow rear support rail", [
        ring(0.182, 0.031, 0.077, 0.006, 0),
        ring(0.188, 0.031, 0.078, 0.006, 0.009),
        ring(0.177, 0.035, 0.064, 0.006, 0.041),
    ], "Graphite plastic")
    for x in (-0.083, 0.083):
        box(group, "Low front desk foot", (x, -0.070, 0.007), (0.027, 0.024, 0.014),
            "Graphite plastic", 0.002)
    framed_box(group, "Molded side pen channel", face, (0.127, -0.002, 0.001),
               (0.024, 0.126, 0.010), "Graphite plastic", 0.0025)
    for name, y, radius, length, material in (
        ("Pen nib", -0.054, 0.0021, 0.008, "Graphite detail"),
        ("Pen grip", -0.039, 0.0046, 0.025, "Black rubber"),
        ("Pen barrel", 0.001, 0.0046, 0.060, "Light silver"),
        ("Pen cap", 0.034, 0.0042, 0.009, "Fixed silver"),
    ):
        disc(group, name, origin + tilt @ Vector((0.127, y, 0.009)), radius, length,
             material, math.pi / 2 + face[1], sides=12)


def build_thumbwheel_calculator(group):
    box(group, "Square aluminum calculator shell", (0, 0, 0.010), (0.150, 0.144, 0.020),
        "Brushed aluminum", 0.007)
    box(group, "Matte recessed key deck", (-0.020, -0.024, 0.0195), (0.091, 0.078, 0.0045),
        "Graphite plastic", 0.003)
    box(group, "Wide glass totals strip", (0, 0.042, 0.0203), (0.126, 0.036, 0.004),
        "RGB case detail", 0.003)
    segments = (
        (0, 0.007, 0.006, 0.0013), (0, 0, 0.006, 0.0013), (0, -0.007, 0.006, 0.0013),
        (-0.003, 0.0035, 0.0013, 0.0056), (0.003, 0.0035, 0.0013, 0.0056),
        (-0.003, -0.0035, 0.0013, 0.0056), (0.003, -0.0035, 0.0013, 0.0056),
    )
    for x, active in ((-0.025, (4, 6)), (-0.013, (0, 1, 2, 4, 5)),
                      (-0.001, (0, 2, 3, 4, 5, 6)), (0.014, (0, 1, 2, 3, 6)),
                      (0.026, (0, 2, 3, 4, 5, 6))):
        for index in active:
            dx, dy, width, depth = segments[index]
            box(group, "Thin total digit", (x + dx, 0.042 + dy, 0.0226),
                (width, depth, 0.0005), "Frosted ivory")
    box(group, "Decimal indicator", (0.0065, 0.035, 0.0226), (0.0018, 0.0018, 0.0005), "Frosted ivory")
    for row in range(4):
        for col in range(3):
            x = -0.047 + col * 0.025
            y = 0.004 - row * 0.0185
            material = "Fixed silver" if row < 3 else "CRT inner shield"
            box(group, "Flush square keypad button", (x, y, 0.0224),
                (0.020, 0.015, 0.0036), material, 0.0022)
    box(group, "Elongated total key", (0.046, -0.050, 0.0209),
        (0.032, 0.017, 0.0037), "CRT inner shield", 0.002)
    box(group, "Thumbwheel recess", (0.047, -0.011, 0.0205), (0.042, 0.045, 0.005),
        "Graphite plastic", 0.0025)
    wheel_center = (0.047, -0.011, 0.0156)
    roller = disc(group, "Transverse thumbwheel roller", wheel_center, 0.015, 0.028, "Muted ochre", sides=20)
    roller.rotation_euler.y = math.pi / 2
    for step in range(20):
        angle = math.tau * step / 20
        box(group, "Thumbwheel grip rib", (wheel_center[0], wheel_center[1] + 0.0148 * math.cos(angle),
                                           wheel_center[2] + 0.0148 * math.sin(angle)),
            (0.024, 0.0015, 0.0015), "Fixed tobacco", 0.0004, (angle, 0, 0))


def build_e_paper_task_rail(group):
    loft(group, "Low continuous dock rail", [
        ring(0.214, -0.039, 0.042, 0.009, 0),
        ring(0.230, -0.045, 0.049, 0.010, 0.007),
        ring(0.226, -0.042, 0.047, 0.009, 0.015),
    ], "Brushed aluminum")
    for index, (x, y, height) in enumerate(((-0.072, -0.015, 0.091), (0, 0.001, 0.104), (0.072, 0.017, 0.116))):
        box(group, "Stepped tile bay", (x, y + 0.002, 0.018), (0.064, 0.038, 0.019),
            "Graphite plastic", 0.003)
        box(group, "Recessed slot lip", (x, y - 0.014, 0.023), (0.064, 0.009, 0.010),
            "Graphite detail", 0.0012)
        face = ((x, y, 0.016 + height / 2), math.radians(-15))
        framed_box(group, "Independent e-paper tile", face, (0, 0, 0), (0.060, 0.009, height),
                   "Silver plastic", 0.0028)
        framed_box(group, "Matte e-paper face", face, (0, -0.0052, 0.003), (0.051, 0.0016, height - 0.018),
                   "Paper", 0.001)
        framed_box(group, "Ink header block", face, (0, -0.0063, height / 2 - 0.014), (0.041, 0.0007, 0.007),
                   "Paper ink")
        for line in range(3):
            z = height / 2 - 0.029 - line * 0.015
            framed_box(group, "Task box", face, (-0.0175, -0.0063, z), (0.006, 0.0007, 0.006), "Graphite detail")
            if line > index:
                framed_box(group, "Empty task box center", face, (-0.0175, -0.0069, z),
                           (0.003, 0.0007, 0.003), "Paper")
            framed_box(group, "Ink task line", face, (0.005, -0.0063, z), (0.025 - line * 0.003, 0.0007, 0.0028),
                       "Paper ink")
        tab = ("Muted ochre", "CRT inner shield", "LCD olive")[index]
        box(group, "Small bay index tab", (x, y - 0.013, 0.029), (0.017, 0.006, 0.0035), tab, 0.001)


def build_wireless_earbuds_with_charging_case(group):
    loft(group, "Rounded charging-case shell", [
        ring(0.095, -0.047, 0.023, 0.013, 0),
        ring(0.112, -0.054, 0.028, 0.016, 0.009),
        ring(0.111, -0.053, 0.028, 0.015, 0.026),
        ring(0.103, -0.049, 0.025, 0.014, 0.031),
    ], "Brushed aluminum")
    box(group, "Dark charging tray", (0, -0.012, 0.031), (0.094, 0.064, 0.0045),
        "Graphite detail", 0.004)
    for side in (-1, 1):
        x = side * 0.025
        well = disc(group, "Contrasting earbud well", (x, -0.0005, 0.0336), 0.018, 0.0026,
                    "Black rubber", sides=18)
        well.scale.y = 1.10
        box(group, "Recess for the stem", (x, -0.025, 0.0336), (0.017, 0.031, 0.0028),
            "Black rubber", 0.0012)
        bulb = loft(group, "Rounded earbud body", [
            [(x + rx * math.cos(math.tau * step / 16), ry * math.sin(math.tau * step / 16), z)
             for step in range(16)]
            for rx, ry, z in ((0.009, 0.011, 0.034), (0.013, 0.014, 0.038),
                              (0.0125, 0.013, 0.044), (0.008, 0.009, 0.049))
        ], "Graphite plastic")
        bulb.location.y = 0.0005
        box(group, "Short visible earbud stem", (x, -0.020, 0.038), (0.0105, 0.032, 0.009),
            "Graphite plastic", 0.003, (math.radians(9), 0, side * math.radians(6)))
        box(group, "Stem end contact", (x + side * 0.0013, -0.034, 0.037), (0.008, 0.0045, 0.0055),
            "Fixed silver", 0.0009)
        disc(group, "Dark microphone grille", (x - side * 0.004, -0.003, 0.0482), 0.003,
             0.0015, "Black rubber", sides=10)
    box(group, "Case hinge", (0, 0.027, 0.029), (0.055, 0.012, 0.011), "Graphite detail", 0.003)
    lid = ((0, 0.027, 0.031), math.radians(68))
    lid_origin = Vector(lid[0])
    tilt = Euler((lid[1], 0, 0)).to_matrix()
    loft(group, "Open rounded lid", [
        [lid_origin + tilt @ Vector(point) for point in ring(width, front, back, corner, z)]
        for width, front, back, corner, z in ((0.096, 0.003, 0.049, 0.010, -0.009),
                                            (0.112, -0.001, 0.057, 0.014, -0.003),
                                            (0.110, -0.001, 0.057, 0.014, 0.004))
    ], "Brushed aluminum")
    framed_box(group, "Lid inner liner", lid, (0, 0.028, 0.0047), (0.089, 0.043, 0.005),
               "Graphite detail", 0.0024)
    for x in (-0.024, 0.024):
        liner = disc(group, "Shaped lid relief", lid_origin + tilt @ Vector((x, 0.030, 0.0076)),
                     0.015, 0.0014, "Black rubber", lid[1], sides=14)
        liner.scale.y = 1.06
    box(group, "Front status lens", (0, -0.0536, 0.015), (0.012, 0.0025, 0.0058),
        "Graphite detail", 0.0016)
    display_panel(group, "Powered status dot", ((0, 0, 0), 0), (0, -0.0550, 0.015),
                  (0.006, 0.0011, 0.0024), "Indicator mint")


def create_asset(scene_name, asset_name, build_model):
    scene = bpy.data.scenes.new(scene_name)
    scene.unit_settings.system = "METRIC"
    group = bpy.data.collections.new(asset_name)
    scene.collection.children.link(group)
    build_model(group)
    return scene, group


def instance(scene, group, name, location):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.instance_type = "COLLECTION"
    obj.instance_collection = group
    obj.location = location
    obj.empty_display_size = 0.04


def studio(scene, target, offset, view_width, resolution):
    rig = bpy.data.collections.new(scene.name + " lighting")
    scene.collection.children.link(rig)
    box(rig, "Studio ground", (0, 0, -0.010), (200, 200, 0.020), "Neutral stage")
    center = Vector(target)
    camera = bpy.data.objects.new("Review camera", bpy.data.cameras.new("Orthographic model camera"))
    rig.objects.link(camera)
    camera.location = center + Vector(offset)
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = view_width
    scene.camera = camera

    for name, position, power, size, color in (
        ("Key", (-2.5, -3.4, 4.9), 510, 3.3, (1.0, 0.91, 0.79)),
        ("Fill", (3.5, -1.0, 3.0), 255, 3.2, (0.81, 0.90, 1.0)),
        ("Rim", (0.2, 2.8, 3.9), 370, 2.4, (1.0, 0.96, 0.89)),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "DISK"
        data.size = size
        data.color = color
        light = bpy.data.objects.new(name, data)
        rig.objects.link(light)
        light.location = center + Vector(position)
        light.rotation_euler = (center - light.location).to_track_quat("-Z", "Y").to_euler()

    scene.world = bpy.data.worlds.get("Review world")
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Review world")
        scene.world.use_nodes = True
        background = scene.world.node_tree.nodes.get("Background")
        background.inputs["Color"].default_value = (0.43, 0.49, 0.55, 1)
        background.inputs["Strength"].default_value = 0.22
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"


def atlas_uv(mesh):
    swatches = {name: idx for idx, name in enumerate(PALETTE)}
    uv = mesh.uv_layers.new(name="OfficePalette")
    mesh.uv_layers.active_index = len(mesh.uv_layers) - 1
    uv.active_render = True
    for poly in mesh.polygons:
        material = mesh.materials[poly.material_index]
        swatch = swatches[material.name]
        center = ((swatch % 8 + 0.5) / 8, (swatch // 8 + 0.5) / 8)
        for corner, loop in enumerate(poly.loop_indices):
            angle = 2 * math.pi * corner / poly.loop_total
            uv.data[loop].uv = (center[0] + 0.012 * math.cos(angle), center[1] + 0.012 * math.sin(angle))


def export_asset(scene, collection, name, part=None, *, bottom_height=0):
    bpy.context.window.scene = scene
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    export_meshes = []
    for original in collection.objects:
        if original.type not in {"MESH", "CURVE"}:
            continue
        if original.get("export_part") != part:
            continue
        evaluated = original.evaluated_get(depsgraph)
        mesh = bpy.data.meshes.new_from_object(evaluated, preserve_all_data_layers=True, depsgraph=depsgraph)
        mesh.transform(evaluated.matrix_world.copy())
        export_meshes.append((original.name, mesh))

    temp = []
    for object_name, mesh in export_meshes:
        obj = bpy.data.objects.new("Export " + object_name, mesh)
        scene.collection.objects.link(obj)
        obj.select_set(True)
        temp.append(obj)

    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = temp[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = name
    joined.data.name = name
    if part not in {"screen", "upper_screen"}:
        while joined.data.uv_layers:
            joined.data.uv_layers.remove(joined.data.uv_layers[0])
        atlas_uv(joined.data)
    joined.data.calc_loop_triangles()
    triangles = len(joined.data.loop_triangles)
    bounds = tuple(round(max(v.co[i] for v in joined.data.vertices) -
                         min(v.co[i] for v in joined.data.vertices), 4) for i in range(3))
    obj_file = EXPORTS / (name + ".obj")
    bpy.ops.wm.obj_export(
        filepath=str(obj_file),
        export_selected_objects=True,
        export_triangulated_mesh=True,
        export_uv=True,
        export_normals=True,
        export_materials=True,
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
    )
    bpy.data.objects.remove(joined, do_unlink=True)

    vertices, faces, uv_count = [], 0, 0
    object_names = []
    for line in obj_file.read_text(encoding="utf-8").splitlines():
        if line.startswith("o "):
            object_names.append(line[2:])
        elif line.startswith("v "):
            vertices.append(tuple(map(float, line.split()[1:])))
        elif line.startswith("vt "):
            uv_count += 1
        elif line.startswith("f "):
            parts = line.split()[1:]
            assert len(parts) == 3 and all(part.count("/") == 2 and "//" not in part for part in parts)
            faces += 1
    if part is None:
        assert abs(min(vertex[1] for vertex in vertices) - bottom_height) < 0.003, name
    assert object_names == [name], (name, object_names)
    assert faces == triangles and uv_count > 0 and obj_file.with_suffix(".mtl").is_file(), name
    print(f"VERIFIED_OBJ {name}: {triangles} triangles, Blender X/Y/Z {bounds}", flush=True)


def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    EXPORTS.mkdir(exist_ok=True)
    RENDERS.mkdir(parents=True, exist_ok=True)
    create_palette()
    write_office_palettes()
    create_terminal_crt(EXPORTS / "TerminalPhosphor.png")
    create_screen_material(EXPORTS / "Desktop90s.png", "90s desktop phosphor", "315556", (
        (0, 111, 256, 17, "64797D"),
        (14, 113, 42, 9, "A7C5BB"),
        (45, 21, 160, 73, "243845"),
        (45, 21, 160, 13, "638EAC"),
        (55, 25, 63, 4, "C5DADF"),
        (55, 45, 104, 3, "A0B5B4"),
        (55, 57, 78, 3, "A0B5B4"),
        (55, 69, 88, 3, "A0B5B4"),
        (55, 81, 39, 3, "A0B5B4"),
        (187, 25, 9, 5, "C5DADF"),
    ), height=128)
    create_screen_material(EXPORTS / "Desktop2000.png", "2000 desktop image", "315263", (
        (0, 240, 256, 16, "A8CCCF"), (13, 22, 218, 15, "A8CCCF"),
        (21, 55, 48, 5, "A8CCCF"), (76, 55, 67, 5, "A8CCCF"),
        (21, 78, 22, 4, "87AEB5"), (50, 78, 62, 4, "A8CCCF"), (119, 78, 35, 4, "87AEB5"),
        (21, 101, 44, 4, "87AEB5"), (72, 101, 32, 4, "A8CCCF"), (111, 101, 53, 4, "87AEB5"),
    ))
    create_screen_material(EXPORTS / "DesktopRGB.png", "RGB desktop image", "25344A", (
        (13, 18, 214, 12, "A8CCCF"), (13, 47, 31, 159, "416580"),
        (55, 51, 141, 6, "59B9D7"), (55, 74, 105, 6, "A8CCCF"), (55, 97, 118, 6, "A868CD"),
    ))
    create_portrait_desktop(EXPORTS / "DesktopPortrait2000.png")
    create_portrait_build_queue(EXPORTS / "PortraitBuildQueue2000.png")
    activity = [
        (0, 0, 256, 14, "30363F"), (9, 5, 37, 4, "697888"), (54, 5, 19, 4, "4D5964"),
        (222, 5, 23, 4, "566B65"), (11, 24, 151, 85, "272D34"), (171, 24, 74, 85, "282E36"),
        (18, 31, 52, 4, "657484"), (178, 31, 41, 4, "657484"),
        (18, 94, 135, 1, "444D57"), (18, 75, 135, 1, "3D4650"), (18, 56, 135, 1, "3D4650"),
        (11, 117, 234, 16, "2C343D"), (18, 123, 61, 3, "53616C"),
    ]
    for index, bar_height in enumerate((13, 21, 18, 31, 28, 44, 39, 36, 50, 46, 39)):
        activity.append((20 + index * 12, 94 - bar_height, 7, bar_height, "577B76"))
    for index, width in enumerate((43, 35, 50, 44, 29, 42)):
        activity.extend(((179, 45 + index * 9, 4, 3, "658279"), (189, 45 + index * 9, width, 3, "53616C")))
    create_screen_material(EXPORTS / "DesktopStacked2030.png", "Stacked display activity", "20262D", activity,
                           height=144)
    assets = {}
    specs = (
        ("02 Early Terminal", "Early_Terminal", build_terminal),
        ("03 Tower", "Tower_2000", build_tower),
        ("04 Monitor", "Monitor_2000", build_monitor),
        ("05 Keyboard", "Keyboard_2000", build_keyboard),
        ("06 Mouse", "Mouse_2000", build_mouse),
        ("07 Pedestal Desk", "Pedestal_Desk", build_pedestal),
        ("08 Bench Desk", "Bench_Desk", build_bench),
        ("10 90s Computer", "Computer_90s", build_90s_computer),
        ("12 RGB Tower", "Tower_RGB", build_rgb_tower),
        ("13 RGB Monitor", "Monitor_RGB", build_rgb_monitor),
        ("14 RGB Keyboard", "Keyboard_RGB", build_rgb_keyboard),
        ("15 RGB Mouse", "Mouse_RGB", build_rgb_mouse),
        ("17 Rotary Desk Phone", "Rotary_Phone", build_rotary_phone),
        ("18 Pushbutton Desk Phone", "Pushbutton_Phone", build_pushbutton_phone),
        ("19 Printing Calculator", "Printing_Calculator", build_printing_calculator),
        ("20 Pocket Calculator", "Pocket_Calculator", build_pocket_calculator),
        ("21 Wire Inbox", "Wire_Inbox", build_wire_inbox),
        ("98 Illuminated Tracing Board", "Illuminated_Tracing_Board", build_tracing_board),
        ("99 Padded Studio Headphones", "Padded_Studio_Headphones", build_studio_headphones),
        ("100 Graphing Calculator", "Graphing_Calculator", build_graphing_calculator),
        ("101 Desktop Digitizer", "Desktop_Digitizer", build_desktop_digitizer),
        ("102 Stacked In Out Tray", "Stacked_In_Out_Tray", build_stacked_in_out_tray),
        ("103 Multiline LCD Phone", "Multiline_LCD_Phone", build_multiline_lcd_phone),
        ("104 Compact Pen Tablet", "Compact_Pen_Tablet", build_compact_pen_tablet),
        ("105 Flip-Cover Scientific Calculator", "Flip_Cover_Scientific_Calculator", build_flip_cover_calculator),
        ("106 Upright File Sorter", "Upright_File_Sorter", build_upright_file_sorter),
        ("107 Wired Headphones on Stand", "Wired_Headphones_On_Stand", build_wired_headphones_on_stand),
        ("108 Call-Center Handset", "Call_Center_Handset", build_call_center_handset),
        ("109 Tilted Pen Display", "Tilted_Pen_Display", build_tilted_pen_display),
        ("110 Programmable Numeric Pad", "Programmable_Numeric_Pad", build_programmable_numeric_pad),
        ("111 Desktop Task Display", "Desktop_Task_Display", build_desktop_task_display),
        ("112 Folding Wired Headphones", "Folding_Wired_Headphones", build_folding_wired_headphones),
        ("113 Conference Speakerphone", "Conference_Speakerphone", build_conference_speakerphone),
        ("114 Studio Pen Display", "Studio_Pen_Display", build_studio_pen_display),
        ("115 Round-Key Desktop Calculator", "Round_Key_Desktop_Calculator", build_round_key_desktop_calculator),
        ("116 Desktop Kanban Board", "Desktop_Kanban_Board", build_desktop_kanban_board),
        ("117 Wireless Headphones with Charging Cradle", "Wireless_Headphones_With_Charging_Cradle",
         build_wireless_headphones_with_charging_cradle),
        ("118 Desktop Communications Hub", "Desktop_Communications_Hub", build_desktop_communications_hub),
        ("119 Ultrathin Pen Display", "Ultrathin_Pen_Display", build_ultrathin_pen_display),
        ("120 Thumbwheel Calculator", "Thumbwheel_Calculator", build_thumbwheel_calculator),
        ("121 E-Paper Task Rail", "E_Paper_Task_Rail", build_e_paper_task_rail),
        ("122 Wireless Earbuds with Charging Case", "Wireless_Earbuds_With_Charging_Case",
         build_wireless_earbuds_with_charging_case),
        ("23 Compact All-in-One", STARTER_STYLES[0], build_compact_all_in_one),
        ("24 Late-80s Upright PC", STARTER_STYLES[1], build_upright_desktop),
        ("25 Boxy Terminal", STARTER_STYLES[2], build_boxy_terminal),
        ("26 Horizontal Office PC", STARTER_STYLES[3], build_horizontal_office_pc),
        ("27 Keyboard Wedge", STARTER_STYLES[4], build_keyboard_wedge),
        ("29 90s Beige Minitower", NINETIES_STYLES[0], build_90s_minitower),
        ("30 90s Graphite Workstation", NINETIES_STYLES[1], build_graphite_workstation),
        ("31 90s Aqua All-in-One", NINETIES_STYLES[2], build_aqua_all_in_one),
        ("33 2000 Slim Tower", TOWER_2000_STYLES[0], build_slim_tower),
        ("34 2000 Black Workstation", TOWER_2000_STYLES[1], build_black_workstation),
        ("35 2000 Beige Bay Tower", TOWER_2000_STYLES[2], build_beige_bay_tower),
        ("36 2000 Aluminum Tower", TOWER_2000_STYLES[3], build_aluminum_tower),
        ("38 2000 Flat CRT", MONITOR_2000_STYLES[0], build_flat_crt_monitor),
        ("39 2000 Aluminum Widescreen", MONITOR_2000_STYLES[1], build_aluminum_monitor),
        ("40 2000 Portrait LCD", MONITOR_2000_STYLES[2], build_portrait_monitor),
        ("2000 Silver and Portrait LCD Pair", MONITOR_2000_STYLES[3], build_silver_portrait_pair),
        ("42 2000 Ergonomic Keyboard", KEYBOARD_2000_STYLES[0], build_ergonomic_keyboard),
        ("43 2000 Aluminum Keyboard", KEYBOARD_2000_STYLES[1], build_aluminum_keyboard),
        ("44 2000 Compact Keyboard", KEYBOARD_2000_STYLES[2], build_compact_keyboard),
        ("46 2000 Desktop Trackball", MOUSE_2000_STYLES[0], build_trackball),
        ("47 2000 Vertical Mouse", MOUSE_2000_STYLES[1], build_vertical_mouse),
        ("48 2000 Oval Mouse", MOUSE_2000_STYLES[2], build_oval_mouse),
        ("50 RGB Solid-Front Office Tower", TOWER_RGB_STYLES[0], build_rgb_office_tower),
        ("51 RGB Low Cube", TOWER_RGB_STYLES[1], build_rgb_cube_tower),
        ("52 RGB Glass-Sided Showcase", TOWER_RGB_STYLES[2], build_rgb_showcase_tower),
        ("53 RGB Angular Full Tower", TOWER_RGB_STYLES[3], build_rgb_angular_tower),
        ("54 RGB Perforated Aluminum Tower", TOWER_RGB_STYLES[4], build_rgb_perforated_tower),
        ("56 RGB Curved Ultrawide", MONITOR_RGB_STYLES[0], build_rgb_ultrawide),
        ("57 RGB Silver Reference Display", MONITOR_RGB_STYLES[1], build_rgb_reference_monitor),
        ("58 RGB Hooded Studio Monitor", MONITOR_RGB_STYLES[2], build_rgb_studio_monitor),
        ("RGB Dual Widescreens", MONITOR_RGB_STYLES[3], build_rgb_dual_widescreens),
        ("60 RGB Full-Size Mechanical", KEYBOARD_RGB_STYLES[0], build_rgb_mechanical_keyboard),
        ("61 RGB Two-Piece Ergonomic Split", KEYBOARD_RGB_STYLES[1], build_rgb_split_keyboard),
        ("62 RGB Compact 65% Mechanical", KEYBOARD_RGB_STYLES[2], build_rgb_compact_mechanical_keyboard),
        ("64 RGB Honeycomb Mouse", MOUSE_RGB_STYLES[0], build_rgb_honeycomb_mouse),
        ("65 RGB Aluminum Trackpad", MOUSE_RGB_STYLES[1], build_rgb_aluminum_trackpad),
        ("66 RGB MMO Mouse", MOUSE_RGB_STYLES[2], build_rgb_mmo_mouse),
        ("68 2030 Low Aluminum Desktop", TOWER_2030_STYLES[0], build_low_aluminum_desktop),
        ("69 2030 Slim Upright", TOWER_2030_STYLES[1], build_slim_upright_2030),
        ("70 2030 Sculpted Workstation", TOWER_2030_STYLES[2], build_sculpted_workstation_2030),
        ("72 2030 Stacked Dual Display", MONITOR_2030_STYLES[0], build_stacked_display_2030),
        ("73 2030 Arm-Mounted Widescreen", MONITOR_2030_STYLES[1], build_arm_widescreen_2030),
        ("74 2030 Low Twin-Foot Display", MONITOR_2030_STYLES[2], build_low_twin_foot_display_2030),
        ("76 2030 Shortcut-Strip Keyboard", KEYBOARD_2030_STYLES[0], build_shortcut_strip_keyboard_2030),
        ("77 2030 Left-Side Control Deck", KEYBOARD_2030_STYLES[1], build_left_control_deck_2030),
        ("78 2030 Ergonomic Keyboard", KEYBOARD_2030_STYLES[2], build_ergonomic_keyboard_2030),
        ("80 2030 Low Wedge Mouse", MOUSE_2030_STYLES[0], build_low_wedge_mouse_2030),
        ("81 2030 Thumb Trackball", MOUSE_2030_STYLES[1], build_thumb_trackball_2030),
        ("82 2030 Round Puck Mouse", MOUSE_2030_STYLES[2], build_round_puck_mouse_2030),
        ("84 1995 Black Business Notebook", LAPTOP_1995_STYLES[0], build_business_notebook_1995),
        ("85 1995 Beige Trackball Portable", LAPTOP_1995_STYLES[1], build_trackball_portable_1995),
        ("86 1995 Color Clamshell Laptop", LAPTOP_1995_STYLES[2], build_clamshell_laptop_1995),
        ("88 2000 Widescreen Desktop Replacement", LAPTOP_2000_STYLES[0], build_widescreen_laptop_2000),
        ("89 2000 Compact Netbook", LAPTOP_2000_STYLES[1], build_compact_netbook_2000),
        ("90 2000 Silver Wedge Laptop", LAPTOP_2000_STYLES[2], build_silver_wedge_laptop_2000),
        ("92 RGB Business Ultrabook", LAPTOP_RGB_STYLES[0], build_business_ultrabook_rgb),
        ("93 RGB Rear-Vent Mobile Workstation", LAPTOP_RGB_STYLES[1], build_rear_vent_workstation_rgb),
        ("94 RGB Flat Aluminum Pro Laptop", LAPTOP_RGB_STYLES[2], build_flat_aluminum_pro_rgb),
        ("95 2030 Tall-Screen Ultrathin", LAPTOP_2030_STYLES[0], build_tall_screen_ultrathin_2030),
        ("96 2030 Kickstand Convertible", LAPTOP_2030_STYLES[1], build_kickstand_convertible_2030),
    )
    for scene_name, name, model in specs:
        assets[name] = create_asset(scene_name, name, model)

    starter_review = bpy.data.scenes.new("22 Starter Computer Comparison")
    starter_review.unit_settings.system = "METRIC"
    nineties_review = bpy.data.scenes.new("28 90s Style Comparison")
    nineties_review.unit_settings.system = "METRIC"
    for base, styles in (("Early_Terminal", STARTER_STYLES), ("Computer_90s", NINETIES_STYLES)):
        for obj in assets[base][1].objects:
            if obj.get("export_part") in {"screen", "powered"}:
                for name in styles:
                    assets[name][1].objects.link(obj)
    starter_lineup = ("Early_Terminal", *STARTER_STYLES)
    for index, name in enumerate(starter_lineup):
        offset = (index - (len(starter_lineup) - 1) / 2) * 0.79
        instance(starter_review, assets[name][1], "Starter comparison " + name, (offset, 0, 0))
    for index, name in enumerate(("Computer_90s", *NINETIES_STYLES)):
        instance(nineties_review, assets[name][1], "90s comparison " + name, ((index - 1.5) * 0.77, 0, 0))

    tower_review = bpy.data.scenes.new("32 2000 Tower Comparison")
    tower_review.unit_settings.system = "METRIC"
    tower_styles = ("Tower_2000", *TOWER_2000_STYLES)
    for index, tower_name in enumerate(tower_styles):
        for name, (x, y, z) in ASSEMBLY.items():
            asset = tower_name if name == "Tower_2000" else name
            instance(tower_review, assets[asset][1], f"2000 setup {index + 1} {name}",
                     ((index - (len(tower_styles) - 1) / 2) * 0.98 + x, y, z))

    monitor_review = bpy.data.scenes.new("37 2000 Monitor Comparison")
    monitor_review.unit_settings.system = "METRIC"
    for index, (tower, monitor) in enumerate(zip(
            ("Tower_2000", "Beige_Bay_Tower_2000", "Aluminum_Tower_2000", "Black_Workstation_2000", "Slim_Tower_2000"),
            ("Monitor_2000", *MONITOR_2000_STYLES))):
        for name, (x, y, z) in ASSEMBLY.items():
            asset = {"Tower_2000": tower, "Monitor_2000": monitor}.get(name, name)
            instance(monitor_review, assets[asset][1], f"Monitor setup {index + 1} {name}",
                     ((index - len(MONITOR_2000_STYLES) / 2) * .98 + x, y, z))

    keyboard_review = bpy.data.scenes.new("41 2000 Keyboard Comparison")
    keyboard_review.unit_settings.system = "METRIC"
    for index, name in enumerate(("Keyboard_2000", *KEYBOARD_2000_STYLES)):
        instance(keyboard_review, assets[name][1], f"Keyboard comparison {index + 1}",
                 ((index - 1.5) * 0.48, 0, 0))

    rgb_keyboard_review = bpy.data.scenes.new("59 RGB Keyboard Comparison")
    rgb_keyboard_review.unit_settings.system = "METRIC"
    for index, name in enumerate(("Keyboard_RGB", *KEYBOARD_RGB_STYLES)):
        instance(rgb_keyboard_review, assets[name][1], f"RGB keyboard comparison {index + 1}",
                 ((index - len(KEYBOARD_RGB_STYLES) / 2) * 0.49, 0, 0))

    keyboard_2030_review = bpy.data.scenes.new("75 2030 Keyboard Comparison")
    keyboard_2030_review.unit_settings.system = "METRIC"
    for index, name in enumerate(KEYBOARD_2030_STYLES):
        instance(keyboard_2030_review, assets[name][1], f"2030 keyboard comparison {index + 1}",
                 ((index - (len(KEYBOARD_2030_STYLES) - 1) / 2) * 0.52, 0, 0))

    mouse_review = bpy.data.scenes.new("45 2000 Mouse Comparison")
    mouse_review.unit_settings.system = "METRIC"
    for index, name in enumerate(("Mouse_2000", *MOUSE_2000_STYLES)):
        instance(mouse_review, assets[name][1], f"Mouse comparison {index + 1}", ((index - 1.5) * 0.142, 0, 0))

    rgb_mouse_review = bpy.data.scenes.new("63 RGB Mouse Comparison")
    rgb_mouse_review.unit_settings.system = "METRIC"
    for index, name in enumerate(("Mouse_RGB", *MOUSE_RGB_STYLES)):
        instance(rgb_mouse_review, assets[name][1], f"RGB mouse comparison {index + 1}",
                 ((index - len(MOUSE_RGB_STYLES) / 2) * 0.155, 0, 0))

    mouse_2030_review = bpy.data.scenes.new("79 2030 Mouse Comparison")
    mouse_2030_review.unit_settings.system = "METRIC"
    for index, name in enumerate(MOUSE_2030_STYLES):
        instance(mouse_2030_review, assets[name][1], f"2030 mouse comparison {index + 1}",
                 ((index - (len(MOUSE_2030_STYLES) - 1) / 2) * 0.155, 0, 0))

    laptop_1995_review = bpy.data.scenes.new("83 1995 Laptop Comparison")
    laptop_1995_review.unit_settings.system = "METRIC"
    for index, name in enumerate(LAPTOP_1995_STYLES):
        instance(laptop_1995_review, assets[name][1], f"1995 laptop comparison {index + 1}",
                 ((index - (len(LAPTOP_1995_STYLES) - 1) / 2) * 0.51, 0, 0))

    laptop_2000_review = bpy.data.scenes.new("87 2000 Laptop Comparison")
    laptop_2000_review.unit_settings.system = "METRIC"
    for index, name in enumerate(LAPTOP_2000_STYLES):
        instance(laptop_2000_review, assets[name][1], f"2000 laptop comparison {index + 1}",
                 ((index - (len(LAPTOP_2000_STYLES) - 1) / 2) * 0.54, 0, 0))

    laptop_rgb_review = bpy.data.scenes.new("91 RGB Laptop Comparison")
    laptop_rgb_review.unit_settings.system = "METRIC"
    for index, name in enumerate(LAPTOP_RGB_STYLES):
        instance(laptop_rgb_review, assets[name][1], f"RGB laptop comparison {index + 1}",
                 ((index - (len(LAPTOP_RGB_STYLES) - 1) / 2) * 0.56, 0, 0))

    laptop_2030_review = bpy.data.scenes.new("97 2030 Laptop Comparison")
    laptop_2030_review.unit_settings.system = "METRIC"
    for index, name in enumerate(LAPTOP_2030_STYLES):
        instance(laptop_2030_review, assets[name][1], f"2030 laptop comparison {index + 1}",
                 ((index - (len(LAPTOP_2030_STYLES) - 1) / 2) * 0.49, 0, 0))

    overview = bpy.context.window.scene
    overview.name = "00 Office Overview"
    overview.unit_settings.system = "METRIC"
    instance(overview, assets["Pedestal_Desk"][1], "Pedestal desk", (-1.105, 0, 0))
    instance(overview, assets["Early_Terminal"][1], "Early terminal", (-1.105, 0.013, 0.631))
    instance(overview, assets["Bench_Desk"][1], "Bench desk", (0.990, 0, 0))
    modular = bpy.data.scenes.new("01 Modular Setup")
    modular.unit_settings.system = "METRIC"
    for name, offset in ASSEMBLY.items():
        instance(modular, assets[name][1], "Assembly " + name, offset)
        x, y, z = offset
        instance(overview, assets[name][1], "Overview " + name, (0.990 + x, y, 0.631 + z))

    comparison = bpy.data.scenes.new("09 Computer Era Comparison")
    comparison.unit_settings.system = "METRIC"
    instance(comparison, assets["Computer_90s"][1], "Comparison 90s computer", (-1.065, 0, 0))
    for name, offset in ASSEMBLY.items():
        instance(comparison, assets[name][1], "Comparison " + name, offset)
    rgb_setup = bpy.data.scenes.new("11 RGB Workstation")
    rgb_setup.unit_settings.system = "METRIC"
    for name, offset in RGB_ASSEMBLY.items():
        instance(rgb_setup, assets[name][1], "RGB assembly " + name, offset)
        x, y, z = offset
        instance(comparison, assets[name][1], "Comparison " + name, (1.065 + x, y, z))

    rgb_tower_review = bpy.data.scenes.new("49 RGB Tower Comparison")
    rgb_tower_review.unit_settings.system = "METRIC"
    for index, tower_name in enumerate(("Tower_RGB", *TOWER_RGB_STYLES)):
        for part, (x, y, z) in RGB_ASSEMBLY.items():
            asset = tower_name if part == "Tower_RGB" else part
            instance(rgb_tower_review, assets[asset][1], f"RGB setup {index + 1} {part}",
                     ((index - len(TOWER_RGB_STYLES) / 2) * 1.02 + x, y, z))

    tower_2030_review = bpy.data.scenes.new("67 2030 Tower Comparison")
    tower_2030_review.unit_settings.system = "METRIC"
    for index, tower_name in enumerate(TOWER_2030_STYLES):
        for part, (x, y, z) in RGB_ASSEMBLY.items():
            asset = tower_name if part == "Tower_RGB" else part
            instance(tower_2030_review, assets[asset][1], f"2030 setup {index + 1} {part}",
                     ((index - (len(TOWER_2030_STYLES) - 1) / 2) * 1.02 + x, y, z))

    rgb_monitor_review = bpy.data.scenes.new("55 RGB Monitor Comparison")
    rgb_monitor_review.unit_settings.system = "METRIC"
    for index, (tower, monitor) in enumerate(zip(
            ("Tower_RGB", "Angular_Tower_RGB", "Perforated_Tower_RGB", "Solid_Front_Tower_RGB", "Low_Cube_Tower_RGB"),
            ("Monitor_RGB", *MONITOR_RGB_STYLES))):
        for part, (x, y, z) in RGB_ASSEMBLY.items():
            asset = {"Tower_RGB": tower, "Monitor_RGB": monitor}.get(part, part)
            instance(rgb_monitor_review, assets[asset][1], f"RGB monitor setup {index + 1} {part}",
                     ((index - len(MONITOR_RGB_STYLES) / 2) * 1.10 + x, y, z))

    monitor_2030_review = bpy.data.scenes.new("71 2030 Monitor Comparison")
    monitor_2030_review.unit_settings.system = "METRIC"
    for index, (tower, monitor) in enumerate(zip(
            ("Sculpted_Workstation_2030", "Low_Aluminum_Desktop_2030", "Slim_Upright_2030"), MONITOR_2030_STYLES)):
        for part, (x, y, z) in RGB_ASSEMBLY.items():
            asset = {"Tower_RGB": tower, "Monitor_RGB": monitor}.get(part, part)
            instance(monitor_2030_review, assets[asset][1], f"2030 monitor setup {index + 1} {part}",
                     ((index - (len(MONITOR_2030_STYLES) - 1) / 2) * 1.10 + x, y, z))

    accessory_review = bpy.data.scenes.new("16 Desk Accessory Review")
    accessory_review.unit_settings.system = "METRIC"
    for index, name in enumerate(STARTER_ACCESSORIES):
        instance(accessory_review, assets[name][1], "Preview " + name,
                 ((index - (len(STARTER_ACCESSORIES) - 1) / 2) * 0.29, 0, 0))

    previews = (
        (overview, (0.03, 0.0, 0.40), (2.8, -5.9, 4.7), 5.10, (1416, 650), "overview.png"),
        (assets["Early_Terminal"][0], (0, -0.012, 0.164), (1.5, -2.5, 1.8), 1.12, (760, 484), "terminal.png"),
        (modular, (0.011, -0.018, 0.175), (1.1, -2.5, 1.9), 1.16, (760, 484), "modular.png"),
        (assets["Pedestal_Desk"][0], (0, 0, 0.31), (1.7, -3.1, 1.9), 2.23, (760, 484), "pedestal.png"),
        (assets["Bench_Desk"][0], (0, 0, 0.29), (1.7, -3.1, 1.9), 2.47, (760, 484), "bench.png"),
        (comparison, (0.02, -0.03, 0.18), (0.7, -4.5, 2.7), 3.48, (1416, 540), "era-comparison.png"),
        (assets["Computer_90s"][0], (0.010, -0.013, 0.206), (1.2, -2.7, 1.7), 1.20, (820, 525), "desktop90s.png"),
        (rgb_setup, (0.012, -0.021, 0.182), (1.10, -2.7, 1.8), 1.16, (820, 525), "rgb.png"),
        (accessory_review, (0, 0, 0.035), (0.09, -2.3, 2.35), 3.02, (2400, 405), "accessories.png"),
        *((assets[name][0], (0, 0, 0.025), (0.48, -1.6, 2.4), 0.294, (128, 128), name + ".png")
          for name in (*STARTER_ACCESSORY_ICONS, *NINETIES_ACCESSORY_ICONS[:-1])),
        (assets["Wired_Headphones_On_Stand"][0], (0, 0, 0.116), (0.78, -2.4, 1.44),
         0.299, (128, 128), "Wired_Headphones_On_Stand.png"),
        (assets["Call_Center_Handset"][0], (0, 0, 0.069), (0.78, -2.4, 1.75),
         0.232, (128, 128), "Call_Center_Handset.png"),
        (assets["Tilted_Pen_Display"][0], (0, 0, 0.054), (0.48, -2.1, 2.25),
         0.286, (128, 128), "Tilted_Pen_Display.png"),
        (assets["Programmable_Numeric_Pad"][0], (0, 0, 0.016), (0.39, -1.65, 2.35),
         0.216, (128, 128), "Programmable_Numeric_Pad.png"),
        (assets["Desktop_Task_Display"][0], (0, 0, 0.101), (0.55, -2.4, 1.35),
         0.286, (128, 128), "Desktop_Task_Display.png"),
        (assets["Folding_Wired_Headphones"][0], (0, -0.004, 0.048), (0.62, -2.2, 2.08),
         0.285, (128, 128), "Folding_Wired_Headphones.png"),
        (assets["Conference_Speakerphone"][0], (0, 0.0, 0.022), (0.54, -2.0, 2.3),
         0.262, (128, 128), "Conference_Speakerphone.png"),
        (assets["Studio_Pen_Display"][0], (0, 0, 0.087), (0.55, -2.4, 1.84),
         0.332, (128, 128), "Studio_Pen_Display.png"),
        (assets["Round_Key_Desktop_Calculator"][0], (0, 0, 0.024), (0.51, -1.8, 2.26),
         0.236, (128, 128), "Round_Key_Desktop_Calculator.png"),
        (assets["Desktop_Kanban_Board"][0], (0, 0, 0.075), (0.62, -2.3, 1.38),
         0.315, (128, 128), "Desktop_Kanban_Board.png"),
        (assets["Wireless_Headphones_With_Charging_Cradle"][0], (0, 0, 0.065), (0.68, -2.1, 1.55),
         0.274, (128, 128), "Wireless_Headphones_With_Charging_Cradle.png"),
        (assets["Desktop_Communications_Hub"][0], (0, 0, 0.075), (0.55, -2.3, 1.47),
         0.278, (128, 128), "Desktop_Communications_Hub.png"),
        (assets["Ultrathin_Pen_Display"][0], (0.007, 0, 0.025), (0.46, -1.9, 2.4),
         0.315, (128, 128), "Ultrathin_Pen_Display.png"),
        (assets["Thumbwheel_Calculator"][0], (0, 0, 0.015), (0.49, -1.8, 2.30),
         0.224, (128, 128), "Thumbwheel_Calculator.png"),
        (assets["E_Paper_Task_Rail"][0], (0, 0.009, 0.066), (0.63, -2.25, 1.40),
         0.294, (128, 128), "E_Paper_Task_Rail.png"),
        (assets["Wireless_Earbuds_With_Charging_Case"][0], (0, 0.0, 0.037), (0.53, -2.08, 1.71),
         0.165, (128, 128), "Wireless_Earbuds_With_Charging_Case.png"),
        (starter_review, (0.05, -0.02, 0.16), (0.60, -4.2, 2.0), 4.83, (1800, 540), "starter-comparison.png"),
        (nineties_review, (0.03, -0.02, 0.23), (1.10, -4.2, 1.95), 3.19, (1600, 560), "90s-comparison.png"),
        (tower_review, (0.02, 0, 0.23), (0.70, -4.5, 2.1), 5.11, (1800, 550), "2000-tower-comparison.png"),
        (rgb_tower_review, (0.03, 0, 0.25), (0.68, -4.5, 2.3), 6.35, (1950, 565), "rgb-tower-comparison.png"),
        (tower_2030_review, (0.03, 0, 0.24), (0.63, -4.5, 2.3), 3.25, (1590, 650), "2030-tower-comparison.png"),
        (assets[TOWER_2030_STYLES[0]][0], (0.045, 0.01, 0.058), (1.03, -2.55, 2.1),
         0.37, (128, 128), TOWER_2030_STYLES[0] + ".png"),
        (assets[TOWER_2030_STYLES[1]][0], (0.038, 0.01, 0.22), (0.94, -2.56, 1.55),
         0.54, (128, 128), TOWER_2030_STYLES[1] + ".png"),
        (assets[TOWER_2030_STYLES[2]][0], (0.045, 0.01, 0.20), (1.03, -2.56, 1.67),
         0.58, (128, 128), TOWER_2030_STYLES[2] + ".png"),
        (rgb_monitor_review, (0.01, 0, 0.27), (0.54, -4.5, 2.7), 5.62, (1950, 580), "rgb-monitor-comparison.png"),
        (monitor_2030_review, (0.01, 0, 0.32), (0.56, -4.5, 2.65), 3.46, (1690, 650), "2030-monitor-comparison.png"),
        (assets[MONITOR_2030_STYLES[0]][0], (-0.019, 0.025, 0.345), (0.77, -2.7, 1.7),
         0.79, (128, 128), MONITOR_2030_STYLES[0] + ".png"),
        (assets[MONITOR_2030_STYLES[1]][0], (-0.075, 0.0, 0.28), (-1.45, -2.6, 1.75),
         0.77, (128, 128), MONITOR_2030_STYLES[1] + ".png"),
        (assets[MONITOR_2030_STYLES[2]][0], (-0.025, 0.01, 0.20), (1.05, -2.64, 1.65),
         0.74, (128, 128), MONITOR_2030_STYLES[2] + ".png"),
        (assets[MONITOR_RGB_STYLES[0]][0], (-0.065, -0.01, 0.25), (0.80, -2.66, 2.08),
         0.81, (128, 128), MONITOR_RGB_STYLES[0] + ".png"),
        (assets[MONITOR_RGB_STYLES[1]][0], (-0.034, 0.02, 0.27), (1.20, -2.72, 1.68),
         0.76, (128, 128), MONITOR_RGB_STYLES[1] + ".png"),
        (assets[MONITOR_RGB_STYLES[2]][0], (-0.020, -0.01, 0.27), (1.75, -2.6, 1.65),
         0.73, (128, 128), MONITOR_RGB_STYLES[2] + ".png"),
        (assets[MONITOR_RGB_STYLES[3]][0], (0, .248, .27), (.85, -2.85, 1.75),
         .96, (128, 128), MONITOR_RGB_STYLES[3] + ".png"),
        (assets[TOWER_RGB_STYLES[0]][0], (0.008, 0.01, 0.23), (0.94, -2.7, 1.5),
         0.59, (128, 128), TOWER_RGB_STYLES[0] + ".png"),
        (assets[TOWER_RGB_STYLES[1]][0], (0.064, 0.01, 0.14), (1.1, -2.8, 1.8),
         0.49, (128, 128), TOWER_RGB_STYLES[1] + ".png"),
        (assets[TOWER_RGB_STYLES[2]][0], (0.049, 0.01, 0.222), (-1.64, -2.6, 1.48),
         0.58, (128, 128), TOWER_RGB_STYLES[2] + ".png"),
        (assets[TOWER_RGB_STYLES[3]][0], (0.030, 0.015, 0.27), (1.13, -2.6, 1.55),
         0.67, (128, 128), TOWER_RGB_STYLES[3] + ".png"),
        (assets[TOWER_RGB_STYLES[4]][0], (0.052, 0.015, 0.256), (1.08, -2.62, 1.43),
         0.64, (128, 128), TOWER_RGB_STYLES[4] + ".png"),
        (monitor_review, (0.02, 0.02, 0.25), (1.1, -4.5, 2.2), 5.18, (1880, 560), "2000-monitor-comparison.png"),
        (keyboard_review, (0.0, 0.005, 0.02), (0.17, -2.0, 3.4), 2.03, (1640, 435), "2000-keyboard-comparison.png"),
        (rgb_keyboard_review, (0, 0.006, 0.02), (0.18, -2.0, 3.4), 1.96, (1790, 450), "rgb-keyboard-comparison.png"),
        (keyboard_2030_review, (0, 0.008, 0.017), (0.18, -2.0, 3.4), 1.55, (1650, 535), "2030-keyboard-comparison.png"),
        (assets[KEYBOARD_2030_STYLES[0]][0], (0, 0.006, 0.014), (0.29, -1.52, 2.5),
         0.42, (128, 128), KEYBOARD_2030_STYLES[0] + ".png"),
        (assets[KEYBOARD_2030_STYLES[1]][0], (0, 0.005, 0.018), (0.28, -1.50, 2.65),
         0.48, (128, 128), KEYBOARD_2030_STYLES[1] + ".png"),
        (assets[KEYBOARD_2030_STYLES[2]][0], (0, 0.005, 0.015), (0.28, -1.65, 2.6),
         0.47, (128, 128), KEYBOARD_2030_STYLES[2] + ".png"),
        (assets[KEYBOARD_RGB_STYLES[0]][0], (0, 0.005, 0.015), (0.30, -1.55, 2.5),
         0.49, (128, 128), KEYBOARD_RGB_STYLES[0] + ".png"),
        (assets[KEYBOARD_RGB_STYLES[1]][0], (0, 0.005, 0.015), (0.27, -1.45, 2.6),
         0.41, (128, 128), KEYBOARD_RGB_STYLES[1] + ".png"),
        (assets[KEYBOARD_RGB_STYLES[2]][0], (0, 0, 0.012), (0.26, -1.45, 2.6),
         0.34, (128, 128), KEYBOARD_RGB_STYLES[2] + ".png"),
        (mouse_review, (0, -0.014, 0.026), (0.10, -1.32, 2.05), 0.62, (1460, 535), "2000-mouse-comparison.png"),
        (rgb_mouse_review, (0.01, 0, 0.018), (0.12, -1.35, 2.3), 0.66, (1660, 500), "rgb-mouse-comparison.png"),
        (mouse_2030_review, (0, 0, 0.017), (0.10, -1.35, 2.4), 0.46, (1380, 530), "2030-mouse-comparison.png"),
        (laptop_1995_review, (0, -0.01, 0.12), (0.65, -3.2, 2.3), 1.54, (1640, 620), "1995-laptop-comparison.png"),
        (assets[LAPTOP_1995_STYLES[0]][0], (0, -0.017, 0.117), (0.60, -2.8, 1.9),
         0.45, (128, 128), LAPTOP_1995_STYLES[0] + ".png"),
        (assets[LAPTOP_1995_STYLES[1]][0], (0.006, -0.023, 0.117), (0.58, -2.8, 1.9),
         0.50, (128, 128), LAPTOP_1995_STYLES[1] + ".png"),
        (assets[LAPTOP_1995_STYLES[2]][0], (0.0, -0.023, 0.116), (0.62, -2.8, 1.9),
         0.49, (128, 128), LAPTOP_1995_STYLES[2] + ".png"),
        (laptop_2000_review, (-0.02, -0.02, 0.162), (0.42, -3.25, 2.48), 1.65, (1610, 640), "2000-laptop-comparison.png"),
        (assets[LAPTOP_2000_STYLES[0]][0], (0, -0.025, 0.128), (0.56, -2.8, 1.9),
         0.61, (128, 128), LAPTOP_2000_STYLES[0] + ".png"),
        (assets[LAPTOP_2000_STYLES[1]][0], (0, -0.067, 0.080), (0.56, -2.8, 1.9),
         0.337, (128, 128), LAPTOP_2000_STYLES[1] + ".png"),
        (assets[LAPTOP_2000_STYLES[2]][0], (0, -0.04, 0.100), (1.2, -2.7, 1.9),
         0.46, (128, 128), LAPTOP_2000_STYLES[2] + ".png"),
        (laptop_rgb_review, (0, -0.012, 0.140), (0.40, -3.3, 2.46), 1.74, (1630, 670), "rgb-laptop-comparison.png"),
        (assets[LAPTOP_RGB_STYLES[0]][0], (0, -0.040, 0.091), (0.63, -2.7, 2.0),
         0.43, (128, 128), LAPTOP_RGB_STYLES[0] + ".png"),
        (assets[LAPTOP_RGB_STYLES[1]][0], (0, 0.010, 0.123), (1.22, -2.7, 2.0),
         0.58, (128, 128), LAPTOP_RGB_STYLES[1] + ".png"),
        (assets[LAPTOP_RGB_STYLES[2]][0], (0, -0.033, 0.116), (0.83, -2.7, 1.9),
         0.50, (128, 128), LAPTOP_RGB_STYLES[2] + ".png"),
        (assets[LAPTOP_2030_STYLES[0]][0], (0, -0.046, 0.101), (0.65, -2.7, 1.8),
         0.43, (128, 128), LAPTOP_2030_STYLES[0] + ".png"),
        (laptop_2030_review, (0, -0.028, 0.109), (1.43, -2.75, 1.91),
         1.15, (1390, 690), "2030-laptop-comparison.png"),
        (assets[LAPTOP_2030_STYLES[1]][0], (0, -0.008, 0.107), (2.10, -1.83, 1.30),
         0.47, (128, 128), LAPTOP_2030_STYLES[1] + ".png"),
        (assets[MOUSE_2030_STYLES[0]][0], (0, 0, 0.012), (0.39, -1.35, 2.2),
         0.150, (128, 128), MOUSE_2030_STYLES[0] + ".png"),
        (assets[MOUSE_2030_STYLES[1]][0], (-0.004, 0, 0.020), (-0.8, -1.36, 2.1),
         0.151, (128, 128), MOUSE_2030_STYLES[1] + ".png"),
        (assets[MOUSE_2030_STYLES[2]][0], (0, 0, 0.009), (0.41, -1.35, 2.2),
         0.111, (128, 128), MOUSE_2030_STYLES[2] + ".png"),
        (assets[MOUSE_RGB_STYLES[0]][0], (0, 0, 0.017), (0.38, -1.35, 2.15),
         0.135, (128, 128), MOUSE_RGB_STYLES[0] + ".png"),
        (assets[MOUSE_RGB_STYLES[1]][0], (0.010, -0.005, 0.007), (0.39, -1.35, 2.15),
         0.153, (128, 128), MOUSE_RGB_STYLES[1] + ".png"),
        (assets[MOUSE_RGB_STYLES[2]][0], (0.002, 0, 0.018), (-1.0, -1.35, 1.95),
         0.145, (128, 128), MOUSE_RGB_STYLES[2] + ".png"),
        (assets[MOUSE_2000_STYLES[0]][0], (0, -0.036, 0.018), (0.64, -1.58, 2.02),
         0.164, (128, 128), MOUSE_2000_STYLES[0] + ".png"),
        (assets[MOUSE_2000_STYLES[1]][0], (0, -0.037, 0.032), (1.05, -1.57, 1.50),
         0.164, (128, 128), MOUSE_2000_STYLES[1] + ".png"),
        (assets[MOUSE_2000_STYLES[2]][0], (0, -0.037, 0.014), (0.38, -1.2, 2.05),
         0.149, (128, 128), MOUSE_2000_STYLES[2] + ".png"),
        *((assets[name][0], (0, 0, 0.015), (0.35, -1.57, 2.8), 0.52, (128, 128), name + ".png")
          for name in KEYBOARD_2000_STYLES[:2]),
        (assets["Compact_Keyboard_2000"][0], (0, 0.01, 0.012), (0.35, -1.57, 2.8),
         0.38, (128, 128), "Compact_Keyboard_2000.png"),
        *((assets[name][0], (0, 0.045, 0.228), (1.2, -2.8, 1.7), 0.68, (128, 128), name + ".png")
          for name in MONITOR_2000_STYLES[:2]),
        (assets["Portrait_LCD_2000"][0], (0, 0.045, 0.257), (1.2, -2.8, 1.7), 0.72,
         (128, 128), "Portrait_LCD_2000.png"),
        (assets[MONITOR_2000_STYLES[3]][0], (-.077, .126, .241), (.75, -2.8, 1.65),
         .80, (128, 128), MONITOR_2000_STYLES[3] + ".png"),
        *((assets[name][0], (center, -0.028, 0.16), (1.0, -2.8, 1.9), width, (128, 128), name + ".png")
          for name, center, width in zip(STARTER_STYLES, (0.023, 0.080, 0.0, 0.026, 0.064),
                                         (0.74, 0.80, 0.74, 0.80, 0.84))),
        *((assets[name][0], (center, -0.028, 0.22), (1.1, -2.8, 1.70), 0.82, (128, 128), name + ".png")
          for name, center in zip(NINETIES_STYLES, (0.08, 0.0, 0.0))),
        (assets[TOWER_2000_STYLES[0]][0], (0, 0.025, 0.14), (1.1, -2.8, 1.4),
         0.44, (128, 128), TOWER_2000_STYLES[0] + ".png"),
        (assets[TOWER_2000_STYLES[1]][0], (0.059, 0, 0.22), (1.1, -2.8, 1.4),
         0.61, (128, 128), TOWER_2000_STYLES[1] + ".png"),
        (assets[TOWER_2000_STYLES[2]][0], (0.047, 0, 0.20), (1.1, -2.8, 1.4),
         0.58, (128, 128), TOWER_2000_STYLES[2] + ".png"),
        (assets[TOWER_2000_STYLES[3]][0], (0.055, 0, 0.22), (1.1, -2.8, 1.4),
         0.61, (128, 128), TOWER_2000_STYLES[3] + ".png"),
    )
    for scene, target, offset, width, size, _ in previews:
        studio(scene, target, offset, width, size)
    render_scenes = [(scene.name, file_name) for scene, _, _, _, _, file_name in previews]

    for name, (scene, collection) in assets.items():
        export_asset(scene, collection, name)
        if name in POWER_OVERLAYS:
            export_asset(scene, collection, POWER_OVERLAYS[name], part="powered")
        if name in SCREEN_EXPORTS:
            export_asset(scene, collection, SCREEN_EXPORTS[name], part="screen")
    export_asset(*assets["Computer_90s"], "Computer_90s_Empty_Shell", part="empty_shell")
    export_asset(*assets["Aqua_All_In_One_90s"], "Aqua_All_In_One_90s_Shell", part="aqua_shell")
    export_asset(*assets["Clamshell_Laptop_1995"], "Clamshell_Laptop_1995_Trim", part="clamshell_skin")
    export_asset(*assets["Oval_Mouse_2000"], "Oval_Mouse_2000_Rim", part="oval_mouse_rim")
    export_asset(*assets["Showcase_Tower_RGB"], "Showcase_Tower_RGB_Glass", part="showcase_glass")
    export_asset(*assets["Stacked_Display_2030"], "Stacked_Display_2030_Upper", part="upper_screen")
    export_asset(*assets["Dual_Widescreens_RGB"], "Dual_Widescreens_RGB_Upper", part="upper_screen")
    export_asset(*assets["Silver_Portrait_LCD_Pair_2000"], "Silver_Portrait_LCD_Pair_2000_Upper", part="upper_screen")

    bpy.context.window.scene = overview
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.color_type = "MATERIAL"
                space.overlay.show_extras = False
                space.region_3d.view_perspective = "CAMERA"
                space.region_3d.view_camera_zoom = 16
    bpy.data.orphans_purge(do_recursive=True)
    blend_path = SOURCE / "Office Model Drafts.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    print(f"SAVED_MASTER {blend_path}", flush=True)

    bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False)
    for name in assets:
        assert bpy.data.collections.get(name), name
    if "--skip-render" in sys.argv:
        return
    for name, file_name in render_scenes:
        asset_name = Path(file_name).stem
        if "--accessory-preview" in sys.argv and asset_name not in (*ACCESSORY_ICONS, "accessories"):
            continue
        if "--90s-accessory-preview" in sys.argv and asset_name not in NINETIES_ACCESSORY_ICONS:
            continue
        if "--2000-accessory-preview" in sys.argv and asset_name not in MODULAR_2000_ACCESSORY_ICONS:
            continue
        if "--rgb-accessory-preview" in sys.argv and asset_name not in RGB_ACCESSORY_ICONS:
            continue
        if "--2030-accessory-preview" in sys.argv and asset_name not in ACCESSORY_2030_ICONS:
            continue
        if "--starter-preview" in sys.argv and asset_name not in STARTER_STYLES and asset_name != "starter-comparison":
            continue
        if "--90s-preview" in sys.argv and asset_name not in NINETIES_STYLES and asset_name != "90s-comparison":
            continue
        if "--2000-preview" in sys.argv and asset_name not in TOWER_2000_STYLES and asset_name != "2000-tower-comparison":
            continue
        if "--rgb-tower-preview" in sys.argv and asset_name not in (*TOWER_RGB_STYLES, "rgb-tower-comparison"):
            continue
        if "--2030-tower-preview" in sys.argv and asset_name not in (*TOWER_2030_STYLES, "2030-tower-comparison"):
            continue
        if "--monitor-preview" in sys.argv and asset_name not in MONITOR_2000_STYLES and asset_name != "2000-monitor-comparison":
            continue
        if "--rgb-monitor-preview" in sys.argv and asset_name not in (*MONITOR_RGB_STYLES, "rgb-monitor-comparison"):
            continue
        if "--2030-monitor-preview" in sys.argv and asset_name not in (*MONITOR_2030_STYLES, "2030-monitor-comparison"):
            continue
        if "--portrait-preview" in sys.argv and asset_name not in ("Portrait_LCD_2000", "2000-monitor-comparison"):
            continue
        if "--keyboard-preview" in sys.argv and asset_name not in (*KEYBOARD_2000_STYLES, "2000-keyboard-comparison"):
            continue
        if "--rgb-keyboard-preview" in sys.argv and asset_name not in (*KEYBOARD_RGB_STYLES, "rgb-keyboard-comparison"):
            continue
        if "--2030-keyboard-preview" in sys.argv and asset_name not in (*KEYBOARD_2030_STYLES, "2030-keyboard-comparison"):
            continue
        if "--mouse-preview" in sys.argv and asset_name not in (*MOUSE_2000_STYLES, "2000-mouse-comparison"):
            continue
        if "--rgb-mouse-preview" in sys.argv and asset_name not in (*MOUSE_RGB_STYLES, "rgb-mouse-comparison"):
            continue
        if "--2030-mouse-preview" in sys.argv and asset_name not in (*MOUSE_2030_STYLES, "2030-mouse-comparison"):
            continue
        if "--1995-laptop-preview" in sys.argv and asset_name not in (*LAPTOP_1995_STYLES, "1995-laptop-comparison"):
            continue
        if "--2000-laptop-preview" in sys.argv and asset_name not in (*LAPTOP_2000_STYLES, "2000-laptop-comparison"):
            continue
        if "--rgb-laptop-preview" in sys.argv and asset_name not in (*LAPTOP_RGB_STYLES, "rgb-laptop-comparison"):
            continue
        if "--2030-laptop-preview" in sys.argv and asset_name not in (*LAPTOP_2030_STYLES, "2030-laptop-comparison"):
            continue
        current = bpy.data.scenes[name]
        bpy.context.window.scene = current
        if asset_name in (*STARTER_STYLES, *NINETIES_STYLES, *TOWER_2000_STYLES, *TOWER_RGB_STYLES, *TOWER_2030_STYLES,
                          *MONITOR_2000_STYLES, *MONITOR_RGB_STYLES, *MONITOR_2030_STYLES, *KEYBOARD_2000_STYLES, *KEYBOARD_RGB_STYLES,
                          *KEYBOARD_2030_STYLES, *MOUSE_2000_STYLES, *MOUSE_RGB_STYLES, *MOUSE_2030_STYLES,
                          *LAPTOP_1995_STYLES, *LAPTOP_2000_STYLES, *LAPTOP_RGB_STYLES, *LAPTOP_2030_STYLES,
                          *ACCESSORY_ICONS):
            current.render.film_transparent = True
            current.render.image_settings.color_mode = "RGBA"
            stage = next(obj for obj in current.objects if obj.name.startswith("Studio ground"))
            stage.hide_render = True
            current.render.filepath = str(EXPORTS / file_name)
        else:
            current.render.filepath = str(RENDERS / file_name)
        bpy.ops.render.render(write_still=True)
        print(f"VERIFIED_RENDER {file_name}", flush=True)


if __name__ == "__main__":
    build_all()
