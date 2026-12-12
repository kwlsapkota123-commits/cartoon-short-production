from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, random

BASE = Path(__file__).parent
OUT = BASE / "scenes"
OUT.mkdir(exist_ok=True)

W, H = 1080, 1920
FONT = BASE / "fonts/DejaVuSans.ttf"
random.seed(12)

def font(size):
    return ImageFont.truetype(str(FONT), size)

def draw_scene(n):
    im = Image.new("RGB", (W, H), (245, 220, 178))
    d = ImageDraw.Draw(im)

    # Sky gradient
    for y in range(H):
        t = y / H
        c = (int(105+100*t), int(175+35*t), int(220-35*t))
        d.line((0,y,W,y), fill=c)

    # Sun and clouds
    d.ellipse((790,130,970,310), fill=(255,220,115))
    for x,y in [(100,220),(450,140),(720,390)]:
        d.ellipse((x,y,x+180,y+75), fill=(255,255,245))
        d.ellipse((x+45,y-35,x+150,y+75), fill=(255,255,245))

    # Ground
    d.rectangle((0,1450,W,H), fill=(92,151,83))
    d.rectangle((0,1510,W,H), fill=(74,125,68))

    # Background trees
    for x in [70,950]:
        d.rectangle((x+35,1100,x+65,1510), fill=(105,72,48))
        d.ellipse((x,900,x+140,1190), fill=(45,125,66))

    # House: four floors, broad front elevation
    hx1, hy1, hx2, hy2 = 205, 540, 875, 1510
    d.rectangle((hx1,hy1,hx2,hy2), fill=(232,190,139),
                outline=(91,66,54), width=14)
    d.polygon([(170,550),(540,350),(910,550)], fill=(137,76,55),
              outline=(75,49,42))
    d.line((170,550,910,550), fill=(75,49,42), width=16)

    # Floor slabs and windows
    for y in [780,1010,1240]:
        d.rectangle((190,y-13,890,y+13), fill=(116,87,70))
    for floor_y in [600,830,1060,1290]:
        for x in [265,690]:
            d.rectangle((x,floor_y,x+115,floor_y+125),
                        fill=(104,171,198), outline=(80,62,52), width=9)
            d.line((x+57,floor_y,x+57,floor_y+125),
                   fill=(245,225,190), width=7)

    # Main doorway
    d.rectangle((455,1330,625,1510), fill=(104,69,49),
                outline=(70,48,38), width=10)
    d.ellipse((590,1410,606,1426), fill=(245,205,105))

    # Tree trunk through house, with branches outside
    d.polygon([(490,1510),(505,1190),(470,930),(500,700),
               (470,470),(530,455),(555,710),(545,950),
               (590,1190),(600,1510)], fill=(111,72,43),
              outline=(72,48,34))
    d.line([(520,1380),(530,1130),(505,920),(530,700)],
           fill=(173,117,70), width=15)
    d.line([(515,820),(380,620),(290,500)], fill=(111,72,43), width=32)
    d.line([(540,760),(700,570),(820,430)], fill=(111,72,43), width=34)
    d.line([(500,1010),(350,900),(250,760)], fill=(111,72,43), width=25)
    d.line([(560,1020),(730,890),(870,720)], fill=(111,72,43), width=27)

    # Dense peepal foliage
    leaves = [(210,450),(300,390),(400,430),(500,330),(610,390),
              (720,330),(830,400),(900,510),(350,560),(700,520),
              (180,650),(850,650),(470,260),(650,240)]
    for x,y in leaves:
        r = random.randint(75,125)
        d.ellipse((x-r,y-r,x+r,y+r),
                  fill=random.choice([(42,112,57),(52,139,67),
                                      (67,151,76),(35,99,52)]))

    # Re-draw visible tree trunk in front of house
    d.polygon([(490,1510),(505,1190),(470,930),(500,700),
               (470,470),(530,455),(555,710),(545,950),
               (590,1190),(600,1510)], fill=(111,72,43),
              outline=(72,48,34), width=8)

    # Small family characters
    def person(x,y,scale=1, shirt=(48,91,151), hair=(55,39,30)):
        r = int(48*scale)
        d.ellipse((x-r,y-r,x+r,y+r), fill=(183,125,88),
                  outline=(65,45,36), width=max(2,int(5*scale)))
        d.pieslice((x-r,y-r,x+r,y+r),180,360,fill=hair)
        d.rounded_rectangle((x-int(58*scale),y+r,
                             x+int(58*scale),y+int(210*scale)),
                            radius=int(25*scale), fill=shirt,
                            outline=(55,45,40), width=max(2,int(5*scale)))
        d.line((x-15*scale,y+210*scale,x-25*scale,y+300*scale),
               fill=(48,48,55), width=max(4,int(13*scale)))
        d.line((x+15*scale,y+210*scale,x+25*scale,y+300*scale),
               fill=(48,48,55), width=max(4,int(13*scale)))

    if n in [3,4,5,7]:
        person(120,1370,0.72,(54,105,165))
        person(965,1370,0.72,(171,83,74))
    if n == 7:
        person(360,1390,0.58,(70,130,105))
        person(720,1390,0.58,(180,135,60))

    # Scene-specific visual emphasis
    if n == 2:
        d.rounded_rectangle((100,1600,980,1770), radius=35,
                            fill=(255,245,220), outline=(95,65,45), width=7)
        d.text((150,1640),"JABALPUR, INDIA",font=font(58),fill=(55,67,60))
    elif n == 3:
        d.rounded_rectangle((80,1600,1000,1780), radius=30,
                            fill=(255,244,218), outline=(90,65,45), width=6)
        d.text((130,1650),"A TREE IN THE GARDEN",font=font(46),
               fill=(55,75,50))
    elif n == 4:
        d.rounded_rectangle((80,1600,1000,1780), radius=30,
                            fill=(255,244,218), outline=(90,65,45), width=6)
        d.text((130,1650),"KEEP THE TREE ALIVE",font=font(48),
               fill=(45,100,55))
    elif n == 5:
        # Construction scaffold accents; illustrative only
        for x in [185,895]:
            d.line((x,550,x,1500), fill=(100,72,48), width=12)
            for y in [720,950,1180]:
                d.line((x-35,y,x+35,y), fill=(100,72,48), width=10)
    elif n == 6:
        d.rounded_rectangle((80,1600,1000,1780), radius=30,
                            fill=(255,244,218), outline=(90,65,45), width=6)
        d.text((130,1650),"THE TREE GROWS THROUGH",font=font(43),
               fill=(55,75,50))
    elif n == 7:
        d.rounded_rectangle((80,1600,1000,1780), radius=30,
                            fill=(255,244,218), outline=(90,65,45), width=6)
        d.text((130,1650),"STUDENTS COME TO SEE",font=font(45),
               fill=(55,75,50))

    # Soft vignette and scene number
    d.rounded_rectangle((35,35,1045,1885), radius=38,
                        outline=(255,242,213), width=8)

    im.save(OUT / f"scene_{n:02}.jpg", quality=94)

for i in range(1,9):
    draw_scene(i)

print("Created 8 cartoon scenes in:", OUT)
for p in sorted(OUT.glob("*.jpg")):
    print(p.name, p.stat().st_size, "bytes")
