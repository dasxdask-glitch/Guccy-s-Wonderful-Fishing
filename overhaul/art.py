"""Original pixel-art assets; no textures copied from any other mod."""
from pathlib import Path
import math, random, re, struct, zlib
BASE=Path("FishingFrontier-Expanded-source/src/main/resources/assets/fishingfrontier")
ITEM=BASE/"textures/item"
ENTITY=BASE/"textures/entity"
ENTITY.mkdir(parents=True,exist_ok=True)
def rgb(s): return tuple(bytes.fromhex(s))
def mix(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def shade(a,t): return tuple(max(0,min(255,round(x*t))) for x in a)
def put(im,x,y,c):
    if 0<=x<16 and 0<=y<16: im[x,y]=c
def line(im,x,y,X,Y,c):
    dx=abs(X-x);dy=-abs(Y-y);sx=1 if X>x else -1;sy=1 if Y>y else -1;err=dx+dy
    while True:
        put(im,x,y,c)
        if (x,y)==(X,Y): break
        e=2*err
        if e>=dy:err+=dy;x+=sx
        if e<=dx:err+=dx;y+=sy
def mask(points):
    out=set()
    for y in range(16):
        for x in range(16):
            inside=False
            for i,(a,b) in enumerate(points):
                c,d=points[i-1]
                if (b>y+.001)!=(d>y+.001) and x+.001<(c-a)*(y+.001-b)/(d-b)+a: inside=not inside
            if inside:out.add((x,y))
    edge={}
    for (a,b),(c,d) in zip(points,points[1:]+points[:1]):line(edge,a,b,c,d,(0,0,0))
    return out|set(edge)
def poly(im,pts,c):
    for x,y in mask(pts):put(im,x,y,c)
def box(im,x,y,w,h,c):
    for yy in range(y,y+h):
        for xx in range(x,x+w):put(im,xx,yy,c)
def png(path,im,w=16,h=16):
    def chunk(t,v):return struct.pack(">I",len(v))+t+v+struct.pack(">I",zlib.crc32(t+v)&0xffffffff)
    rows=b"".join(b"\0"+b"".join(bytes((*im[x,y],255)) if (x,y) in im else b"\0\0\0\0" for x in range(w)) for y in range(h))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b""))
# Body, tail, dorsal, ventral and eye coordinates; tailored silhouettes.
SHAPES={
"perch":([(4,8),(6,5),(10,4),(13,5),(14,7),(12,9),(8,11),(5,11)],[(5,8),(1,7),(2,10),(1,13),(5,11)],[(5,6),(6,3),(7,5),(8,2),(9,4),(11,3),(11,5)],[(7,10),(7,13),(10,10)],(12,6)),
"carp":([(4,8),(6,5),(10,3),(12,4),(14,6),(13,8),(11,10),(7,12),(4,11)],[(5,9),(1,7),(2,10),(1,13),(5,11)],[(5,7),(6,3),(9,2),(11,4)],[(7,10),(8,13),(10,10)],(12,6)),
"slender":([(3,9),(7,6),(10,4),(13,4),(14,6),(11,8),(7,10),(4,11)],[(4,9),(1,7),(2,10),(1,13),(4,11)],[(6,7),(7,4),(9,5),(10,5)],[(7,10),(8,12),(10,8)],(12,5)),
"bluegill":([(4,8),(5,5),(8,3),(11,3),(14,6),(13,9),(10,11),(7,12),(4,11)],[(4,9),(1,7),(2,10),(1,13),(5,11)],[(5,6),(5,3),(7,2),(10,2),(11,4)],[(5,11),(7,14),(10,11)],(12,6)),
"mud":([(3,9),(5,6),(9,5),(12,4),(14,6),(14,8),(10,9),(7,11),(4,12)],[(4,9),(1,8),(2,11),(1,13),(4,12)],[(4,8),(5,5),(9,4),(12,5)],[(7,10),(9,12),(10,9)],(12,6)),
"cat":([(3,9),(6,6),(10,4),(13,4),(14,6),(13,8),(10,10),(6,11),(3,12)],[(4,10),(1,8),(1,13),(4,12)],[(6,7),(7,3),(9,5)],[(8,9),(8,13),(11,9)],(12,5)),
"trout":([(4,9),(6,6),(10,4),(13,4),(14,6),(13,8),(9,10),(5,12)],[(4,9),(1,8),(2,11),(1,14),(5,12)],[(6,7),(7,3),(10,5)],[(8,10),(9,13),(11,9)],(12,6)),
"pike":([(3,9),(7,6),(10,5),(14,4),(14,6),(10,8),(6,10),(3,11)],[(4,9),(1,7),(2,10),(1,13),(4,11)],[(4,8),(4,5),(7,6)],[(6,10),(7,12),(9,9)],(12,5)),
"clown":([(4,8),(5,5),(8,4),(11,4),(14,6),(13,9),(10,11),(6,12),(4,11)],[(4,9),(1,7),(1,13),(5,11)],[(6,5),(7,2),(10,3),(11,5)],[(7,10),(7,13),(10,10)],(12,6)),
"lion":([(4,8),(6,5),(10,4),(13,5),(14,7),(11,10),(7,11),(4,11)],[(5,8),(1,6),(2,10),(1,13),(5,11)],[(5,7),(4,3),(6,5),(6,1),(8,5),(9,1),(10,4),(12,2),(11,5)],[(6,10),(5,14),(8,12),(9,14),(11,9)],(12,6)),
"sword":([(3,9),(6,6),(9,4),(12,5),(13,6),(11,8),(7,10),(4,11)],[(4,9),(1,6),(2,10),(1,14),(4,11)],[(5,7),(6,2),(8,4),(9,5)],[(7,10),(8,13),(10,8)],(11,5)),
"eel":([(1,12),(3,8),(6,9),(8,11),(10,9),(10,6),(12,3),(14,3),(14,6),(12,8),(12,11),(9,13),(6,12),(4,10),(2,13)],[(2,11),(1,8),(1,14),(3,12)],[(7,10),(8,7),(9,9),(10,6),(11,4),(12,4)],[(11,8),(13,10),(12,7)],(13,4)),
"ray":([(2,7),(5,5),(8,3),(10,4),(14,8),(11,10),(8,9),(5,11),(2,9)],[(6,9),(5,12),(2,13),(1,14),(4,14),(8,11)],[(2,7),(1,4),(6,5)],[(10,7),(14,5),(14,8)],(9,5)),
"moon":([(4,8),(4,5),(6,3),(9,2),(12,4),(14,7),(12,10),(9,12),(6,12),(4,10)],[(4,8),(1,6),(2,10),(1,13),(5,11)],[(5,5),(5,1),(8,3),(10,2),(11,4)],[(6,11),(6,14),(10,12)],(12,6)),
"sturgeon":([(3,9),(6,6),(10,4),(13,4),(14,6),(12,8),(8,10),(4,12)],[(4,9),(1,5),(2,10),(1,14),(4,12)],[(5,7),(6,4),(8,5),(9,3),(11,4)],[(8,10),(8,13),(11,8)],(12,5)),
"koi":([(4,9),(6,5),(10,3),(13,4),(14,6),(13,8),(10,10),(6,12),(4,11)],[(5,9),(1,6),(2,10),(1,14),(4,12),(6,11)],[(5,7),(5,3),(8,4),(10,2),(11,4)],[(7,10),(6,14),(9,13),(11,9)],(12,5)),
"dragon":([(2,11),(4,8),(6,8),(8,10),(10,8),(10,5),(12,3),(14,4),(13,7),(12,10),(9,13),(6,11),(4,11),(2,13)],[(3,10),(1,7),(1,14),(3,13)],[(4,8),(4,5),(6,7),(7,5),(9,9),(10,3),(12,2),(13,4)],[(6,10),(6,14),(8,12),(10,14),(11,10)],(12,5)),
"titan":([(3,8),(5,4),(9,3),(12,3),(14,5),(14,8),(11,11),(6,12),(3,11)],[(4,8),(1,6),(2,10),(1,13),(4,11)],[(5,5),(5,2),(8,3),(9,1),(11,3),(12,2),(13,4)],[(6,11),(6,14),(10,12)],(12,6)),
"phoenix":([(4,8),(6,5),(9,4),(12,4),(14,6),(12,9),(8,11),(4,11)],[(5,8),(1,3),(2,8),(0,9),(2,11),(1,15),(5,11)],[(5,7),(4,2),(7,4),(8,1),(10,4),(11,2),(12,5)],[(6,10),(4,14),(8,12),(10,14),(11,9)],(12,5))}
# fish: silhouette, back, belly, fins, markings, pattern
DATA="""
perch perch 52653d b8b98a d99a53 3c4930 stripe
carp carp 82714b d9c297 957e4f 665136 scale
sardine slender 496a7d d6dee0 8d9da0 9fc7d6 stripe
bluegill bluegill 3f6273 c6ad74 667f87 20465c scale
anchovy slender 43596b e0d9c7 879aa0 b5c9d2 plain
mudfish mud 625844 b59c75 7c7051 3e3a32 spot
minnow slender 678579 d5d8ab 7a977d a1b68c plain
catfish cat 5a5d69 b4b0a1 797b82 403d49 spot
rainbow_trout trout 4b786f d6c2b5 7a9292 c48082 rainbow
pike pike 4d653b c6c8a0 687f43 bbbf7f spot
clownfish clown c96125 ffbb61 d87535 f7e9ce band
silver_bass perch 758b92 d5d6c6 77908c 475963 stripe
lionfish lion 8f4c38 f2c8a0 d59164 542f2a band
swordfish sword 355877 91b5ba 547c9b 263c54 plain
cavefish mud 8b858f d9d0ce b6abb3 6c6779 plain
snowfin trout 638c9d e2eee9 a5c9d3 b6dce1 spot
golden_koi koi b16c28 fbe0a0 e6b75a fff0cd koi
frostfin titan 3b8caa c8e7e8 81c8df e0f8ff crystal
glowfish bluegill 246c65 b6dc92 609e62 e5fda4 spot
ghost_carp carp 51646b c6d9cd 859a93 e0e7ce plain
emerald_trout trout 2c7355 a8d9b2 58a46a e1ce74 spot
thunderfin pike 465e96 b0ccd3 7694cb f2cb68 lightning
obsidian_eel eel 44394c 9381a5 60516f b489cd spot
coral_ray ray 99516d f3ae9c d27e8b f9d09e spot
crystal_salmon trout 5d77ab d7d2ef 9d99d8 ddf7f1 crystal
magma_eel eel 733b36 f4b552 c65a32 ffda69 lightning
moonfish moon 536287 dce3ed 8e9dbd f8e7b6 moon
voidfin moon 362d55 8b79ae 625484 d39fdf spot
phantom_pike pike 4f6878 b8d5d5 8198ad d1e6e1 stripe
ancient_sturgeon sturgeon 54645d b4bc9d 778876 d8d5b9 armor
dragon_koi dragon 974a38 eac779 c67846 f9e0a3 armor
abyssal_leviathan dragon 24465b 7da4b2 416883 a7d6df armor
infernal_serpent eel 8a3026 e6a14c c25932 ffe199 lightning
royal_koi koi 9a3e45 f3d7ac c8696d f8c86b koi
glacial_titan titan 306a8c b7e2e8 649cc4 e5f5f8 crystal
storm_serpent dragon 454e91 a4bbdf 6679b5 f1d785 lightning
celestial_koi koi 50518f d6d5f1 9692c6 f1d49a koi
eternal_leviathan dragon 3b365b a4a0c9 706f9e 9de1dc armor
phoenix_fish phoenix a63e2e f4c56a d96d38 ffe5a0 band
chronofish moon 735a45 ddc793 b99c65 f5e5bb moon
infinity_koi koi 467a82 c5e9d8 7bb8b6 f1d49a koi
starborn_leviathan dragon 413860 a9b8de 6f79b1 f5d9ad armor
origin_fish titan 355f67 b6d3bb 769e91 e8dda6 armor
the_last_fish moon 625978 e1d7ed a7a0bc f8e8d0 moon
"""
def fish(row):
    name,shape,back,belly,fin,mark,pattern=row.split()
    back,belly,fin,mark=map(rgb,(back,belly,fin,mark))
    b,t,d,v,eye=SHAPES[shape];im={};body=mask(b)
    for part in (t,d,v):
        cells=mask(part)
        for x,y in cells:
            edge=any((x+dx,y+dy) not in cells for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
            put(im,x,y,shade(fin,.60 if edge else 1.08 if (x+y)%3==0 else .9))
    for x,y in body:
        local=[yy for xx,yy in body if xx==x];z=(y-min(local))/max(1,max(local)-min(local))
        c=mix(back,belly,max(0,min(1,(z-.10)*1.25)))
        edge=any((x+dx,y+dy) not in body for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
        if edge:c=shade(c,.65)
        elif pattern in ("stripe","band") and (x+(y//3))%4==0:c=mix(c,mark,.87)
        elif pattern=="rainbow" and .35<z<.7:c=mix(c,mark,.86)
        elif pattern in ("spot","scale","armor") and (x*3+y*5)%7==0:c=mix(c,mark,.75)
        elif pattern=="koi" and ((x-6)**2+(y-8)**2<5 or (x-10)**2+(y-5)**2<5):c=mix(c,mark,.88)
        elif pattern in ("crystal","lightning") and (x+y*2)%6==0:c=mix(c,mark,.8)
        elif pattern=="moon" and 6<=x<=10 and (x-8)**2+(y-7)**2<8 and x<9:c=mix(c,mark,.9)
        elif (x+y)%5==0:c=mix(c,belly,.13)
        put(im,x,y,c)
    x,y=eye;put(im,x,y,rgb("202026"));put(im,x,y-1,mix(mark,belly,.5))
    if shape=="cat":
        line(im,13,7,15,8,shade(belly,.72));line(im,13,8,14,10,shade(belly,.72))
    if shape=="sword":line(im,12,6,15,4,shade(back,.75))
    if shape=="ray":put(im,7,5,rgb("26303a"))
    if shape not in ("eel","ray","dragon") and (10,8) in body:put(im,10,8,shade(back,.68))
    png(ITEM/(name+".png"),im)
for row in DATA.strip().splitlines():fish(row)
# Distinct reel-and-grip rod silhouettes.
RODS={
"wooden_fishing_rod":("8b613d","d7b27a","655347"),
"copper_fishing_rod":("a65438","efb28a","46756a"),
"iron_fishing_rod":("7e858a","d6dbe0","75533c"),
"golden_fishing_rod":("b57a23","f9d66b","754638"),
"diamond_fishing_rod":("2d9c97","b7f2e7","3e5f65"),
"emerald_fishing_rod":("287f50","9be0a6","574b3f"),
"netherite_fishing_rod":("514650","a5979e","382f38"),
"infernal_fishing_rod":("9a4233","ffbc66","493738"),
"glacial_fishing_rod":("4d8faa","dbf5f5","43596e"),
"abyssal_fishing_rod":("454b83","aaa9dd","254455"),
"celestial_fishing_rod":("7665a4","d7d2fa","d6b66e"),
"rod_of_eternity":("83659a","efd7a9","51436d"),
"primordial_fishing_rod":("417c84","bbf1dc","a27e45")}
for n,(a,b,c) in RODS.items():
    a,b,c=map(rgb,(a,b,c));im={};dark=shade(a,.45)
    line(im,1,14,13,2,dark);line(im,2,14,14,2,dark);line(im,2,13,13,2,a);line(im,3,12,12,3,b)
    for x,y in [(2,13),(3,12),(4,11),(5,10)]:put(im,x,y,c);put(im,x-1,y,shade(c,.55))
    box(im,5,9,3,3,dark);put(im,6,10,b);put(im,7,10,a);put(im,6,11,a)
    line(im,13,2,14,4,rgb("666d70"));line(im,14,4,14,9,rgb("a0a9ab"))
    put(im,14,10,shade(c,.6));put(im,13,10,b);put(im,13,11,a);put(im,14,11,a)
    png(ITEM/(n+".png"),im)
# Better utility icons: metal hooks, spools, floats, crates and varied bait.
def palette(n):
    for key,col in [("wood","95663e"),("copper","c78457"),("gold","dcb044"),("diamond","69c5c1"),("crystal","9cc7dc"),("iron","a8adb3"),("void","7162a0"),("abyssal","595c89"),("cosmic","a18cbd"),("celestial","d5c9ed"),("eternal","c3ad81"),("molten","cf7040"),("infernal","c26a3d"),("frozen","9dcfe5"),("frost","88bcd4"),("guardian","7c9a65"),("lunar","a4b0cb")]:
        if key in n:return rgb(col)
    return rgb("b1a28e")
for p in ITEM.glob("*.png"):
    n=p.stem;c=palette(n);d=shade(c,.45);h=mix(c,rgb("ffffff"),.42);im={}
    if n.endswith("_hook"):
        line(im,10,2,10,10,d);line(im,11,3,11,10,c);line(im,11,10,8,13,c);line(im,8,13,4,11,d);line(im,4,11,3,7,d);line(im,3,7,6,9,h);line(im,5,11,8,12,h);box(im,9,1,3,3,d);put(im,10,2,h)
    elif n.endswith("_line") or n.endswith("_reel"):
        poly(im,[(3,4),(11,2),(13,4),(13,10),(11,13),(4,13),(2,11),(2,6)],d);box(im,4,5,7,7,c)
        for y in range(5,12,2):line(im,4,y,10,y,h)
        box(im,3,3,9,2,h);box(im,3,12,9,2,shade(c,.72));line(im,11,7,14,10,c);put(im,14,11,h)
    elif n.endswith("_bobber"):
        poly(im,[(6,3),(10,3),(13,7),(13,10),(10,13),(6,13),(3,10),(3,7)],d);poly(im,[(6,4),(10,4),(12,7),(12,10),(10,12),(6,12),(4,10),(4,7)],c);box(im,5,5,6,3,h);line(im,4,9,12,9,d);box(im,7,1,2,3,d);put(im,7,2,h)
    elif n.endswith("_crate"):
        poly(im,[(1,5),(9,2),(14,5),(14,12),(7,15),(1,12)],d);poly(im,[(2,5),(9,3),(13,5),(7,8)],h);poly(im,[(2,6),(6,9),(6,13),(2,11)],shade(c,.8));poly(im,[(8,9),(13,6),(13,11),(8,14)],c);line(im,2,8,6,11,d);line(im,8,11,13,8,d);box(im,7,9,2,3,rgb("d3bf86"))
    elif n in ("earthworm","glow_worm","maggot"):
        c=rgb("ac705f") if n=="earthworm" else rgb("b6d59a") if n=="glow_worm" else rgb("d9c6a0");d=shade(c,.5);h=shade(c,1.25)
        pts=[(2,11),(4,8),(7,8),(9,10),(12,7),(12,4),(14,3)]
        for (x,y),(X,Y) in zip(pts,pts[1:]):line(im,x,y,X,Y,d);line(im,x,y-1,X,Y-1,c)
        for x,y in pts:put(im,x,y-1,h)
    elif n.endswith("_bait"):
        if n=="minnow_bait":continue
        poly(im,[(3,5),(8,3),(12,5),(13,9),(10,12),(5,13),(2,10)],d);poly(im,[(4,6),(8,4),(11,6),(12,9),(9,11),(5,12),(3,10)],c)
        for x,y in [(5,6),(7,5),(9,8),(5,10),(8,11)]:put(im,x,y,h)
    else:continue
    png(p,im)
# Boss atlas tiles: skin, armor, fins, luminous feature, dark face, accent.
BOSSES={
"river_guardian":("65775c","52605b","778c69","d6d99c","3d4c43","91aa63"),
"sunken_captain":("435763","8daba8","567982","acd7bd","293940","b29d60"),
"frostjaw":("6896ad","b5dce1","5b8bad","ecfcff","364e67","d8f4f4"),
"drowned_king":("476f6b","425d69","b57480","a8e3d3","263e49","d8b15f"),
"magma_colossus":("51474a","756167","aa5944","ffce6a","30272b","d27144"),
"void_angler":("433b65","6c5a88","8876b0","b2ede4","272137","d6b9b8"),
"timekeeper":("847052","aa9265","7f735b","e7c779","3f393b","d6ba80"),
"primordial_leviathan":("3b596c","607a8d","726c9d","b8f1df","263844","c5b47c")}
for name,palette_ in BOSSES.items():
    im={};rng=random.Random(name)
    for tile,hex_ in enumerate(palette_):
        c=rgb(hex_);ox=(tile%4)*128;oy=(tile//4)*128
        for y in range(128):
            for x in range(128):
                f=.93+((x//3+y//3)%3)*.035+rng.choice([-.04,0,0,.03])
                if tile in (0,1,2):
                    if (y%7==0 and (x+(y//7)*3)%9<6) or (tile==1 and x%13==0):f*=.79
                    elif y%7==1 and x%9<5:f*=1.11
                if tile==3:f=1.0 if (x+y)%5 else .84
                if tile==5 and (x%5==0 or y%7==0):f*=.75
                im[ox+x,oy+y]=shade(c,f)
    png(ENTITY/(name+".png"),im,512,256)
print("Created 44 fish, 13 rods, refreshed tackle, and 8 original boss texture atlases.")
