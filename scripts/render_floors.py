import sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_3d as b
from PIL import Image, ImageDraw, ImageFont

ALL_BOXES = list(b.boxes); ALL_CYLS = list(b.cyls)
COLS = [(10.15,5.325),(15.225,5.325),(20.3,5.325),(10.15,16.225),(15.225,16.225),(20.3,16.225),(20.3,10.775)]

def pillars(y0,y1):
    out=[]
    for x,z in COLS:
        out.append(dict(cx=x,cy=(y0+y1)/2,cz=z,sx=0.45,sy=y1-y0,sz=0.45,color="column",rz=0,ry=0,rx=0,group="building"))
    return out

def slab(y):
    return [dict(cx=9.46,cy=y-0.09,cz=b.HALL_W/2,sx=33.5,sy=0.18,sz=b.HALL_W+0.45,color="floor",rz=0,ry=0,rx=0,group="building")]

FLOORS = [
 ("floor-ground.png","GROUND FLOOR","362 blue congregation chairs + 24 red pastors seats",
  lambda x: x["cy"] < 3.4 and x["group"] not in ("upper","gallery","backdrop"), 0.0, True),
 ("floor-first.png","FIRST FLOOR","156 blue chairs + media box in front",
  lambda x: 3.3 < x["cy"] < 7.0 and x["sy"] < 3.0 and 0 <= x["cz"] <= 21.55 and x["group"] not in ("upper","backdrop","ground"), 3.6, False),
 ("floor-second.png","SECOND FLOOR","171 blue chairs",
  lambda x: 6.9 < x["cy"] < 10.4 and x["sy"] < 3.0 and 0 <= x["cz"] <= 21.55 and x["group"] not in ("upper","backdrop","ground"), 7.2, False),
]
for fname,title,sub,pred,level,ground in FLOORS:
    b.boxes = [x for x in ALL_BOXES if pred(x)] + pillars(level, level+3.6)
    b.cyls = [c for c in ALL_CYLS if level-0.1 <= c["y0"] < level+3.4 and c["y1"] <= level+3.7]
    path = os.path.join(b.OUT, fname)
    b.render(path, eye=(9.0, level+58, 11.4), target=(9, level, 10.8), fov_deg=38, hide=(), size=(1800,1350))
    img = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(img)
    d.rectangle([0, img.height-118, img.width, img.height], fill=(8,38,92))
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    d.text((48, img.height-104), title, font=f1, fill=(255,255,255))
    d.text((48, img.height-44), sub, font=f2, fill=(190,215,255))
    img.save(path)
    print(fname, "boxes", len(b.boxes))
b.boxes, b.cyls = ALL_BOXES, ALL_CYLS
