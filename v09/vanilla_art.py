from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import colorsys,math,json
ROOT=Path("FishingFrontier-Expanded-source")
AS=ROOT/"src/main/resources/assets/fishingfrontier"
ITEM=AS/"textures/item"
def rgb(s):return tuple(bytes.fromhex(s))
def mix(a,b,t):return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def shade(a,f):return tuple(max(0,min(255,round(v*f))) for v in a)
def rgba(c):return (*c,255)
def pal(a,b,c):
 a,b,c=map(rgb,(a,b,c));return [shade(a,.46),a,b,c,mix(c,(255,255,255),.48)]
# Rebuild existing icons at 16px with opaque pixels, compact palettes and readable clusters.
# Use 2x2 area coverage to keep thin silhouettes; no smooth interpolation.
for p in ITEM.glob("*.png"):
 im=Image.open(p).convert("RGBA")
 if im.size!=(16,16):im=im.resize((16,16),Image.Resampling.BOX)
 px=im.load()
 for y in range(16):
  for x in range(16):
   r,g,b,a=px[x,y]
   if a<100:px[x,y]=(0,0,0,0)
   else:px[x,y]=(r,g,b,255)
 # Reduce accidental colors from resizing without destroying deliberate palette accents.
 im=im.quantize(colors=28,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).convert("RGBA")
 px=im.load()
 for y in range(16):
  for x in range(16):
   r,g,b,a=px[x,y];px[x,y]=(r,g,b,255) if a>=128 else (0,0,0,0)
 im.save(p)
# Explicit native-resolution drawing primitives. Every highlight is a pixel cluster.
def canvas():return Image.new("RGBA",(16,16))
def poly(d,pts,p):d.polygon(pts,fill=rgba(p))
def line(d,pts,p,width=1):d.line(pts,fill=rgba(p),width=width)
def rect(d,xy,p):d.rectangle(xy,fill=rgba(p))
def dot(d,x,y,p):d.point((x,y),fill=rgba(p))
def save(im,id):im.save(ITEM/(id+".png"))
# Species-specific fish silhouettes from the original authoring data.
source=Path("overhaul/art.py").read_text();scope={}
exec(source[source.index("SHAPES={"):source.index("def fish(row):")],scope)
for row in scope["DATA"].strip().splitlines():
 name,shape,back,belly,fin,mark,pattern=row.split()
 back,belly,fin,mark=map(rgb,(back,belly,fin,mark));b,t,d,v,eye=scope["SHAPES"][shape]
 im=canvas();dr=ImageDraw.Draw(im);out=mix(shade(back,.54),(33,29,39),.25)
 for part in (t,d,v):
  poly(dr,part,out)
  m=Image.new("L",(16,16));ImageDraw.Draw(m).polygon(part,fill=255);inner=m.filter(ImageFilter.MinFilter(3))
  for y in range(16):
   for x in range(16):
    if inner.getpixel((x,y)):dot(dr,x,y,fin if y<9 else shade(fin,.82))
 body=Image.new("L",(16,16));ImageDraw.Draw(body).polygon(b,fill=255);inside=body.filter(ImageFilter.MinFilter(3))
 for x in range(16):
  ys=[y for y in range(16) if body.getpixel((x,y))]
  for y in ys:
   z=(y-min(ys))/max(1,max(ys)-min(ys))
   c=out
   if inside.getpixel((x,y)):
    c=mix(back,belly,.13 if z<.33 else .47 if z<.68 else .92)
    if pattern in ("stripe","band") and x%4==1:c=mark if pattern=="band" else mix(c,mark,.72)
    elif pattern=="rainbow" and .35<z<.7:c=mark
    elif pattern in ("spot","scale","armor") and (x+2*y)%7==1:c=mix(c,mark,.55)
    elif pattern=="koi" and ((x-6)**2+(y-8)**2<4 or (x-10)**2+(y-5)**2<3):c=mark
    elif pattern in ("crystal","lightning") and (x+y*2)%6==0:c=mark
    elif pattern=="moon" and 6<=x<=9 and (x-8)**2+(y-7)**2<6:c=mark
   dot(dr,x,y,c)
 ex,ey=eye;dot(dr,ex,ey,(25,27,32))
 if body.getpixel((ex,ey-1)):dot(dr,ex,ey-1,mix(mark,belly,.55))
 if shape=="cat":line(dr,[(13,7),(15,8)],shade(belly,.72))
 if shape=="sword":line(dr,[(12,6),(15,4)],out)
 save(im,name)
# Individually shaped tools, with more exotic endgame heads instead of palette swaps.
for prefix,colors in {"tideforged":("315e69","54a8a4","c3eee0"),"astral":("493d6a","8675b1","f1d592")}.items():
 o,a,b,c,h=pal(*colors);astral=prefix=="astral";wood=rgb("705340") if not astral else rgb("493b60")
 for part in ("sword","pickaxe","axe","shovel","hoe"):
  im=canvas();d=ImageDraw.Draw(im)
  line(d,[(2,13),(10,5)],o,3);line(d,[(2,13),(10,5)],wood,2)
  for x,y in [(3,12),(5,10),(7,8)]:dot(d,x,y,b if astral else c)
  if part=="sword":
   pts=[(5,9),(8,5),(12,2),(15,0),(14,4),(12,8),(8,11)] if astral else [(5,9),(7,6),(11,3),(15,1),(14,5),(11,8),(8,11)]
   poly(d,pts,o);poly(d,[(7,9),(9,6),(13,3),(12,6),(8,10)],b);line(d,[(8,8),(13,3)],h);line(d,[(4,7),(8,11)],o,3);line(d,[(4,7),(8,11)],c);dot(d,6,9,b)
  elif part=="pickaxe":
   pts=[(3,3),(7,1),(12,1),(15,4),(15,8),(13,6),(11,4),(7,3),(4,5),(2,6)] if astral else [(2,4),(5,2),(10,1),(13,2),(15,5),(14,8),(12,5),(9,4),(5,5),(3,7)]
   poly(d,pts,o);line(d,[(4,4),(8,2),(12,3),(14,5)],b,2);line(d,[(5,3),(8,2),(11,2)],h);dot(d,10,5,c)
  elif part=="axe":
   pts=[(7,3),(11,1),(15,2),(15,6),(12,10),(8,10),(9,6)] if astral else [(7,3),(12,1),(15,3),(14,7),(11,10),(7,9),(9,6)]
   poly(d,pts,o);poly(d,[(10,3),(13,2),(14,4),(12,8),(9,9),(11,5)],b);line(d,[(13,3),(13,6),(11,8)],h);dot(d,10,4,c)
  elif part=="shovel":
   poly(d,[(9,3),(13,1),(15,3),(14,7),(10,10),(7,7)],o);poly(d,[(10,4),(13,2),(14,4),(12,7),(10,8),(9,7)],b);line(d,[(10,4),(13,2)],h);dot(d,12,5,c)
  else:
   pts=[(6,3),(10,1),(14,1),(15,3),(12,5),(9,4),(7,7)] if astral else [(6,3),(11,1),(15,2),(14,4),(11,5),(8,4),(7,7)]
   poly(d,pts,o);line(d,[(7,4),(11,2),(14,2)],b,2);line(d,[(11,2),(13,2)],h);dot(d,8,4,c)
  save(im,prefix+"_"+part)
 for part in ("helmet","chestplate","leggings","boots"):
  im=canvas();d=ImageDraw.Draw(im)
  if part=="helmet":
   poly(d,[(2,5),(4,2),(6,2),(8,0 if astral else 1),(10,2),(12,2),(14,5),(14,12),(11,12),(11,9),(5,9),(5,12),(2,12)],o)
   poly(d,[(3,5),(5,3),(8,2),(11,3),(13,5),(13,10),(12,9),(12,7),(4,7),(4,10),(3,10)],b);line(d,[(4,4),(7,3),(10,3)],h);line(d,[(3,7),(6,7),(8,6),(10,7),(13,7)],c);dot(d,8,4,c)
  elif part=="chestplate":
   poly(d,[(1,3),(4,1),(6,3),(9,3),(11,1),(14,3),(15,7),(12,9),(12,14),(4,14),(4,9),(0,7)],o)
   poly(d,[(2,4),(4,2),(6,4),(9,4),(11,2),(13,4),(14,6),(11,8),(11,13),(5,13),(5,8),(1,6)],b)
   line(d,[(2,4),(4,3),(6,5),(9,5),(11,3),(13,4)],h);poly(d,[(6,6),(8,5),(10,6),(8,10)],c);line(d,[(5,11),(8,12),(11,11)],a);dot(d,8,6,h)
  elif part=="leggings":
   poly(d,[(3,1),(12,1),(13,4),(12,14),(9,14),(8,7),(7,14),(3,14),(2,4)],o)
   poly(d,[(4,2),(11,2),(12,4),(11,13),(10,13),(9,6),(6,6),(5,13),(4,13),(3,4)],b)
   line(d,[(4,3),(11,3)],c);line(d,[(4,5),(6,6)],h);line(d,[(10,6),(11,5)],h);line(d,[(4,9),(5,9)],a);line(d,[(10,9),(11,9)],a)
  else:
   for x in (2,9):
    poly(d,[(x,2),(x+4,2),(x+4,9),(x+5,10),(x+5,13),(x-1,13),(x-1,10),(x,8)],o)
    rect(d,(x+1,3,x+3,9),b);rect(d,(x,10,x+4,12),b);line(d,[(x,4),(x+3,4)],c);line(d,[(x,10),(x+3,10)],h);dot(d,x+2,7,c)
  save(im,prefix+"_"+part)
# Rare loot: clear silhouettes at a glance, inspired by vanilla's ingots, gems and relics.
def gem(id,colors,kind):
 o,a,b,c,h=pal(*colors);im=canvas();d=ImageDraw.Draw(im)
 if kind=="crystal":
  poly(d,[(4,12),(2,8),(5,3),(8,1),(12,4),(13,9),(9,14),(6,14)],o);poly(d,[(4,8),(6,4),(8,2),(11,5),(12,9),(8,13),(6,12)],b);poly(d,[(6,4),(8,2),(8,8),(5,10)],c);line(d,[(8,3),(8,7)],h);line(d,[(9,9),(11,7)],a)
 elif kind=="fang":
  poly(d,[(9,1),(13,2),(14,5),(12,9),(8,12),(2,15),(4,10),(6,5)],o);poly(d,[(9,2),(12,3),(13,5),(10,9),(5,13),(7,6)],b);line(d,[(9,3),(7,7),(5,11)],h);line(d,[(12,4),(11,7),(8,10)],a)
 elif kind=="scale":
  poly(d,[(7,1),(11,2),(14,6),(13,10),(8,14),(4,12),(1,8),(3,4)],o);poly(d,[(7,2),(11,3),(13,6),(12,10),(8,13),(4,11),(2,8),(4,5)],b);poly(d,[(7,3),(11,4),(10,7),(6,9),(4,7)],c);line(d,[(5,5),(7,4),(10,4)],h);line(d,[(5,10),(8,11),(11,9)],a)
 elif kind=="pearl":
  d.ellipse((2,2,13,13),fill=rgba(o));d.ellipse((3,3,12,12),fill=rgba(b));d.ellipse((4,4,10,9),fill=rgba(c));rect(d,(5,4,7,5),h);line(d,[(5,11),(10,11),(11,9)],a)
 elif kind=="heart":
  poly(d,[(1,5),(3,2),(6,2),(8,4),(10,2),(13,2),(15,5),(14,9),(8,15),(2,9)],o);poly(d,[(2,5),(4,3),(6,3),(8,5),(10,3),(12,3),(14,5),(13,8),(8,13),(3,8)],b);poly(d,[(4,5),(6,4),(8,6),(10,4),(12,5),(8,11)],c);line(d,[(4,4),(6,4)],h);line(d,[(9,11),(12,8)],a)
 elif kind=="crown":
  poly(d,[(1,3),(4,7),(6,5),(8,1),(10,5),(12,7),(15,3),(14,11),(12,14),(3,14),(1,11)],o);poly(d,[(2,5),(4,8),(7,6),(8,3),(9,6),(12,8),(14,5),(13,11),(11,13),(4,13),(2,11)],b);line(d,[(3,11),(12,11)],c);dot(d,8,7,h);dot(d,5,9,c);dot(d,11,9,c)
 elif kind=="compass":
  d.ellipse((2,2,13,13),fill=rgba(o));d.ellipse((3,3,12,12),fill=rgba(b));d.ellipse((4,4,11,11),fill=rgba(a));rect(d,(7,0,8,2),o);poly(d,[(5,11),(7,5),(11,4),(9,10)],c);line(d,[(8,6),(10,5)],h);dot(d,7,8,o)
 elif kind=="hourglass":
  rect(d,(3,1,12,3),o);rect(d,(4,2,11,2),c);rect(d,(3,12,12,14),o);rect(d,(4,13,11,13),c);poly(d,[(4,3),(11,3),(11,5),(9,7),(11,10),(11,12),(4,12),(4,10),(6,7),(4,5)],o);poly(d,[(5,4),(10,4),(8,7),(10,11),(5,11),(7,7)],b);dot(d,7,7,h);rect(d,(6,10,9,11),c)
 elif kind=="lantern":
  rect(d,(6,1,9,3),o);rect(d,(4,3,11,4),c);rect(d,(3,4,12,12),o);rect(d,(5,5,10,11),b);rect(d,(7,6,8,10),h);rect(d,(4,12,11,14),o);line(d,[(5,13),(10,13)],c)
 elif kind=="ingot":
  poly(d,[(1,8),(6,3),(12,3),(15,7),(10,12),(3,12)],o);poly(d,[(2,8),(6,4),(12,4),(14,7),(10,11),(3,11)],b);poly(d,[(3,7),(6,4),(12,4),(10,7)],c);line(d,[(6,4),(11,4)],h);line(d,[(4,10),(10,10),(13,7)],a)
 elif kind=="sigil":
  poly(d,[(7,0),(11,4),(15,8),(11,12),(7,15),(3,11),(0,8),(3,4)],o);poly(d,[(7,2),(13,8),(7,13),(2,8)],b);poly(d,[(7,4),(10,8),(7,11),(5,8)],c);dot(d,7,7,h);line(d,[(3,8),(5,6)],a)
 else:
  poly(d,[(4,3),(7,1),(11,2),(13,5),(12,11),(9,14),(3,12),(1,7)],o);poly(d,[(5,4),(8,2),(11,3),(12,5),(11,10),(8,13),(4,11),(2,7)],b);poly(d,[(5,5),(8,3),(10,5),(8,9),(5,8)],c);line(d,[(5,5),(8,4)],h);dot(d,10,10,a)
 save(im,id)
loot={
"fish_scales":(("365f67","719a99","b2d8ca"),"scale"),"golden_scale":(("79501f","c8943e","f6df83"),"scale"),"guardian_scale":(("475341","80956b","c1d692"),"scale"),"leviathan_scale":(("274b67","619a9f","e3d69a"),"scale"),
"frozen_crystal":(("3b6088","82b7da","d8f6ff"),"crystal"),"frozen_relic":(("3e6790","9ed6e7","e9ffff"),"crystal"),"frostjaw_fang":(("476a83","a6c8d9","effbff"),"fang"),"celestial_fragment":(("4a477e","8d87c4","f1dfaa"),"crystal"),
"abyssal_pearl":(("313958","6b73a2","bac9ea"),"pearl"),"astral_pearl":(("453a70","9b84c7","f4e3bf"),"pearl"),"pearl_of_renewal":(("3f6554","81c09c","d8f8d7"),"pearl"),"molten_core":(("7b3026","d75e2c","ffcb69"),"core"),"infernal_essence":(("663047","d45539","ffc75c"),"heart"),"molten_heart":(("793526","d76632","ffd875"),"heart"),
"primordial_essence":(("245765","4caaac","f5e1a3"),"heart"),"heart_of_the_seven_seas":(("2e5669","559baa","f2d594"),"heart"),"essence_of_eternity":(("5b3e76","9c79bc","ead1ed"),"sigil"),"mossy_idol":(("415d42","819c62","cad7a0"),"core"),"cursed_anchor":(("364c57","7d989b","b9e8d5"),"compass"),"fishing_compass":(("604a3c","b89a65","e2d5a5"),"compass"),"abyssal_sigil":(("423b6e","7e77b7","bce4d9"),"sigil"),"abyssal_crown":(("3f446e","8876b0","e4c87f"),"crown"),"crown_of_the_seven_seas":(("81592e","c7a04d","f6de8d"),"crown"),"void_lantern":(("343054","6d5f93","aff1e0"),"lantern"),"broken_hourglass":(("72563b","b48f58","e7c77f"),"hourglass"),"chrono_core":(("79572e","c09558","f5d992"),"hourglass"),"leviathan_trophy":(("315962","659c99","e5cf91"),"crown"),"tideforged_ingot":(("315e69","54a8a4","c3eee0"),"ingot"),"astral_alloy":(("493d6a","8675b1","f1d592"),"ingot")
}
for id,(colors,kind) in loot.items():gem(id,colors,kind)
# Give every registered item an opaque-pixel 16x16 texture. Block-item models
# can still point to vanilla-style block textures without requiring a sprite.
for p in ITEM.glob("*.png"):
 im=Image.open(p);assert im.size==(16,16),p
 assert im.convert("RGBA").getbbox(),p
print("Vanilla-style native 16px item artwork: "+str(len(list(ITEM.glob('*.png'))))+" sprites; custom gear, fish and rare loot redrawn.")
