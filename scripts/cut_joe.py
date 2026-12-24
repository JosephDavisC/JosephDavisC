"""Cuts the desk chibi into clean layers for the header (run once, needs Pillow).

python3 scripts/cut_joe.py <full size jo_stress.png>
Coordinates are in the 320 x 424 space used by build.py.
"""
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).parent / "src" / "art"
src = Image.open(sys.argv[1]).convert("RGBA")
Z = 4                                   # work at 4x, save at 2x
m = src.resize((320 * Z, 424 * Z), Image.LANCZOS)
pts = lambda p: [(round(a * Z), round(b * Z)) for a, b in p]
skin, blue, line = (m.getpixel((160 * Z, 180 * Z)), m.getpixel((97 * Z, 297 * Z)), m.getpixel((215 * Z, 204 * Z)))
print(skin, blue, line)

def mask(p):
    x = Image.new("L", m.size, 0); ImageDraw.Draw(x).polygon(pts(p), fill=255); return x

def save(name, img, keep):
    o = img.copy(); o.putalpha(ImageChops.multiply(img.getchannel("A"), keep.filter(ImageFilter.GaussianBlur(1))))
    o.resize((640, 848), Image.LANCZOS).save(OUT / f"stress-{name}.webp", lossless=True)

desk = mask([(140, 213), (147, 210.5), (183, 206.5), (230, 204), (262, 203), (287, 203), (294, 209), (294, 311), (320, 326), (320, 348), (292, 366), (255, 366), (160, 352),
             (112, 332), (116, 324.5), (124, 320), (129, 314), (129.5, 305), (133, 303), (140, 304)])
head = ImageChops.multiply(mask([(0, 0), (320, 0), (320, 204), (141, 276), (130, 275), (121, 273), (110, 271.3), (100, 270), (0, 270)]), ImageChops.invert(desk.filter(ImageFilter.MaxFilter(31))))

face = m.copy(); d = ImageDraw.Draw(face)       # the eyes are erased from the face itself
EYES = {"eye-l": (72, 158, 146, 197), "eye-r": (178, 160, 246, 201)}
for x0, y0, x1, y1 in EYES.values():
    d.rectangle([x0 * Z, y0 * Z, x1 * Z, y1 * Z], fill=skin)
save("head", face, head)
for name, (x0, y0, x1, y1) in EYES.items():
    save(name, m, mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))
save("desk", m, desk)

arm = m.copy(); d = ImageDraw.Draw(arm)         # the hand is erased and the sleeve completed
d.polygon(pts([(101, 287), (104, 284.5), (121, 284.5), (125, 288.7), (131, 289.5), (140, 287), (140, 318), (104, 312), (102.5, 309)]), fill=blue)
d.line(pts([(97, 310.5), (108, 313.5), (120, 316), (140, 318)]), fill=line, width=round(5.4 * Z), joint="curve")
keep = mask([(78, 262), (141, 270), (141, 321), (120, 319), (96, 314.5), (78, 312)])
save("body", arm, ImageChops.multiply(keep, ImageChops.invert(head)))
