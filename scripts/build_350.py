import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_3d as b

# ground floor only, no existing chairs, no band instruments on pastors side
b.boxes = [x for x in b.boxes if x["cy"] < 3.4 and x["group"] not in ("upper","gallery","backdrop","chairs")
           and not (x["cx"] < 6.3 and x["cz"] > 14.3 and x["cy"] > 0.68)]
b.cyls = [c for c in b.cyls if c["y0"] < 0.1 and c["y1"] <= 3.7 and not (c["cx"] < 6.3 and c["cz"] > 14.3)]
# pillars to 3.6
for x,z in [(10.15,5.325),(15.225,5.325),(20.3,5.325),(10.15,16.225),(15.225,16.225),(20.3,16.225),(20.3,10.775)]:
    b.box(x,1.8,z,0.45,3.6,0.45,"column",group="building")

count={"cong":0,"choir":0,"pastors":0}
# choir 36 (6x6) one side of stage, facing congregation
for r in range(6):
    for c in range(6):
        b.add_chair(1.3+c*0.82, 0.6, 1.5+r*0.95, math.pi); count["choir"]+=1
# pastors 30 (5x6) red, other side
for r in range(5):
    for c in range(6):
        b.add_chair(1.3+c*0.82, 0.6, 15.6+r*0.95, math.pi, "red"); count["pastors"]+=1
# centre straight block: 14 rows x 14 (7+7 centre aisle), blocks 5/5/4 with cross aisles
rowx=[]; x=10.7
for blk,n in [(0,5),(1,5),(2,4)]:
    for i in range(n): rowx.append(x); x+=0.95
    x+=0.85
for rx in rowx:
    for i in range(14):
        z = 6.35 + i*0.60 + (0.85 if i>=7 else 0)
        b.add_chair(rx,0.0,z,0.0); count["cong"]+=1
# side diagonal blocks: front 38 + rear 39 each side = 154
def diagonal(cx0, cz0, yaw, rows_counts):
    sign = 1 if cz0 < 10 else -1
    for ri,n in enumerate(rows_counts):
        rx = cx0 + ri*0.72
        zc = cz0 + sign*ri*0.28
        for i in range(n):
            b.add_chair(rx,0.0,zc+(i-(n-1)/2)*0.60,yaw); count["cong"]+=1
front=[3,5,6,7,7,6,4]; rear=[4,5,6,7,7,6,4]
diagonal(10.8, 1.95,  0.55, front)
diagonal(18.7, 1.95,  0.55, rear)
diagonal(10.8, 19.60, -0.55, front)
diagonal(18.7, 19.60, -0.55, rear)
print(count, "total", sum(count.values()))
assert count=={"cong":350,"choir":36,"pastors":30}

views=[
 ("plan350-top.png",(9.0,58,11.4),(9,0,10.8),38),
 ("plan350-aerial.png",(40,27,44),(9,0,10.8),40),
 ("plan350-inside.png",(24.6,3.4,10.8),(2,1.2,10.8),55),
 ("plan350-stage.png",(12.5,3.2,10.8),(1.5,1.0,10.8),55),
 ("plan350-side.png",(24.5,4.5,2.0),(8,0.8,8.0),55),
 ("plan350-rear.png",(-14,16,34),(11,0,10.8),42),
]
for name,eye,tgt,fov in views:
    b.render(os.path.join(b.OUT,name),eye=eye,target=tgt,fov_deg=fov,size=(1600,1000))
print("done")
