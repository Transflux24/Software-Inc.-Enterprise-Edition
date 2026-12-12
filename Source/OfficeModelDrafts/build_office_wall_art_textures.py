"""Build the printable artwork textures with Pillow."""

from math import cos, pi, sin
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps

from sync_furniture_meshes import DECOR, resize_texture


SOURCE = Path(__file__).resolve().parent


def save_print(image, filename):
    # Fit the original print first. Full-range UVs restore its aspect ratio on the frame.
    size = (512, 1024 if image.height > image.width else 512)
    with TemporaryDirectory() as directory:
        original = Path(directory) / filename
        image.save(original)
        resize_texture(original, DECOR / "Textures" / filename, *size)


def geometric_screen_print():
    scale = 2
    width, height = 640, 512
    image = Image.new("RGB", (width * scale, height * scale), "#e9dfc6")
    draw = ImageDraw.Draw(image)

    def rect(bounds, color):
        draw.rectangle(tuple(v * scale for v in bounds), fill=color)

    def disc(bounds, color):
        draw.ellipse(tuple(v * scale for v in bounds), fill=color)

    rect((47, 37, 590, 471), "#ede4ce")
    rect((89, 82, 337, 339), "#344b4e")
    disc((73, 111, 410, 448), "#477d7c")
    disc((156, 155, 365, 364), "#ede4ce")
    rect((255, 97, 470, 293), "#ede4ce")
    disc((333, 120, 525, 312), "#b85739")
    rect((353, 294, 533, 370), "#d0a360")
    rect((496, 351, 533, 424), "#344b4e")
    rect((106, 423, 295, 435), "#344b4e")
    image = image.resize((width, height), Image.Resampling.LANCZOS)
    grain = Random(71)
    pixels = image.load()
    for y in range(height):
        for x in range(width):
            variation = grain.randrange(-3, 4)
            pixels[x, y] = tuple(max(0, min(255, v + variation)) for v in pixels[x, y])
    return image


def architectural_line_study():
    width, height = 640, 512
    image = Image.new("RGB", (width * 2, height * 2), "#efe9dc")
    draw = ImageDraw.Draw(image)
    dark = "#434845"
    ink = "#637b80"
    pencil = "#aba89a"

    def line(points, color, weight=1):
        draw.line([(x * 2, y * 2) for x, y in points], fill=color, width=round(weight * 2), joint="curve")

    def polygon(points, color):
        draw.polygon([(x * 2, y * 2) for x, y in points], fill=color)

    for x in range(64, 577, 32):
        line([(x, 65), (x, 440)], "#e4ddcf")
    for y in range(65, 443, 28):
        line([(64, y), (576, y)], "#e4ddcf")
    line([(57, 62), (583, 62), (583, 449), (57, 449), (57, 62)], "#c9c3b3")

    stair = [(96, 390)]
    for i in range(10):
        x, y = 124 + i * 31, 390 - i * 20
        stair.extend([(x, y), (x, y - 20)])
    stair.append((549, 190))
    section = stair + [(549, 209), (410, 209), (126, 412), (96, 412)]
    polygon(section, "#b6c1bd")
    line(section + [section[0]], dark, 3)
    polygon([(65, 390), (126, 390), (126, 413), (65, 413)], "#b6c1bd")
    line([(65, 390), (126, 390), (126, 413), (65, 413)], dark, 2)
    for x in range(75, 120, 9):
        line([(x - 3, 412), (x + 6, 392)], ink)
    for x in range(428, 546, 11):
        line([(x - 4, 208), (x + 6, 192)], ink)
    line([(134, 311), (411, 127), (549, 127)], ink, 3)
    for index in (1, 3, 5, 7, 9):
        x = 124 + index * 31 + 5
        top = 311 - (x - 134) * 184 / 277
        line([(x, top), (x, 370 - index * 20)], ink, 2)
    for x in (460, 503, 543):
        line([(x, 127), (x, 190)], ink, 2)

    for x, end in ((122, 413), (409, 213)):
        line([(x, end), (x, 435)], pencil)
        line([(x - 4, 436), (x + 4, 428)], ink, 1.5)
    line([(115, 432), (416, 432)], ink)
    line([(555, 190), (571, 190), (571, 390), (548, 390)], pencil)
    for y in (190, 390):
        line([(567, y + 4), (575, y - 4)], ink, 1.5)

    line([(71, 82), (119, 82)], dark, 4)
    line([(71, 94), (161, 94)], pencil, 1.5)
    line([(71, 103), (144, 103)], pencil)
    for center in ((517, 353), (548, 353)):
        ring = [(center[0] + 8 * cos(i * pi / 12), center[1] + 8 * sin(i * pi / 12)) for i in range(25)]
        line(ring, ink)
        line([(center[0] - 11, center[1]), (center[0] + 11, center[1])], pencil)
    return image.resize((width, height), Image.Resampling.LANCZOS)


def build():
    save_print(geometric_screen_print(), "Geometric_Screen_Print.png")
    save_print(architectural_line_study(), "Architectural_Line_Study.png")
    for filename, size in (
        ("Black_and_White_City_Photo.png", (640, 640)),
        ("Botanical_Plate.png", (640, 960)),
        ("Misty_Hills_Landscape.png", (640, 480)),
    ):
        with Image.open(SOURCE / "Artwork" / filename) as original:
            texture = ImageOps.fit(original.convert("RGB"), size, method=Image.Resampling.LANCZOS)
            save_print(texture, filename)


if __name__ == "__main__":
    build()
