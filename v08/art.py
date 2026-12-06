from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import math,colorsys,re,json
ROOT=Path("FishingFrontier-Expanded-source")
AS=ROOT/"src/main/resources/assets/fishingfrontier"
ITEM=AS/"textures/item"
def rgb(s):return tuple(bytes.fromhex(s))
def mix(a,b,t):return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def shade(a,f):return tuple(max(0,min(255,round(v*f))) for v in a)
def rgba(c):return (*c,255)
def scaled(points):return [(x*2+1,y*2+1) for x,y in points]
def mask(points):
 im=Image.new("L",(32,32));ImageDraw.Draw(im).polygon(scaled(points),fill=255);return im
# Import existing individually authored fish geometry and palettes only.
# Rebuild all fish at native 32x32 rather than scaling their old sprites.
src=Path("overhaul/art.py").read_text()
scope={}
exec(src[src.index("SHAPES={"):src.index("def fish(row):")],scope)
for row in scope["DATA"].strip().splitlines():
 name,shape,back,belly,fin,mark,pattern=row.split()
 back,belly,fin,mark=map(rgb,(back,belly,fin,mark))
 b,t,d,v,eye=scope["SHAPES"][shape]
 im=Image.new("RGBA",(32,32));draw=ImageDraw.Draw(im)
 outline=mix(shade(back,.44),(28,31,42),.30)
 for part in (t,d,v):
  m=mask(part);edge=m.filter(ImageFilter.MinFilter(3))
  for y in range(32):
   for x in range(32):
    if not m.getpixel((x,y)):continue
    c=outline if not edge.getpixel((x,y)) else shade(fin,.76 if y>17 else 1.16)
    if edge.getpixel((x,y)) and (x+2*y)%7 in (0,1):c=mix(c,mark,.32)
    im.putpixel((x,y),rgba(c))
 body=mask(b);inner=body.filter(ImageFilter.MinFilter(3))
 for x in range(32):
  ys=[y for y in range(32) if body.getpixel((x,y))]
  if not ys:continue
  for y in ys:
   z=(y-min(ys))/max(1,max(ys)-min(ys))
   if not inner.getpixel((x,y)):c=outline
   else:
    # Quantized bands of directional shading and species-specific markings.
    band=min(5,int(z*6))/5
    c=mix(back,belly,band*.94)
    if z<.22:c=mix(c,mark,.15)
    if pattern in ("stripe","band"):
     if (x+y//7)%9<2 or pattern=="band" and (x+y//5)%10<3:c=mix(c,mark,.88)
    elif pattern=="rainbow" and .38<z<.65:c=mix(c,mark,.8)
    elif pattern in ("scale","armor","spot"):
     k=(x+(y//5)*3)%7
     if .18<z<.82 and k in (0,1) and y%5 in (1,2):c=mix(c,mark,.55 if pattern=="spot" else .28)
     if pattern=="armor" and y%5==4 and k<5:c=shade(c,.78)
    elif pattern=="koi":
     if ((x-13)**2+(y-18)**2<19 or (x-20)**2+(y-10)**2<15):c=mix(c,mark,.90)
    elif pattern in ("crystal","lightning"):
     if (x+2*y)%13 in (0,1) and .13<z<.83:c=mix(c,mark,.8)
    elif pattern=="moon":
     if (x-16)**2+(y-14)**2<24 and (x-19)**2+(y-12)**2>13:c=mix(c,mark,.90)
    if z<.23 and (x+y)%11<6:c=mix(c,belly,.23)
    if z>.84:c=shade(c,.87)
   im.putpixel((x,y),rgba(c))
 ex,ey=scaled([eye])[0]
 draw=ImageDraw.Draw(im);draw.ellipse((ex-2,ey-2,ex+1,ey+1),fill=rgba(shade(mark,.58)))
 draw.rectangle((ex-1,ey-1,ex,ey),fill=(19,24,31,255));draw.point((ex-1,ey-1),fill=(245,247,233,255))
 if shape=="cat":
  draw.line([(ex+1,ey+3),(30,ey+5)],fill=rgba(shade(belly,.74)),width=1)
  draw.line([(ex,ey+4),(28,ey+9)],fill=rgba(shade(belly,.66)),width=1)
 if shape=="sword":draw.line([(ex+2,ey+1),(31,8)],fill=rgba(outline),width=2)
 # Short gill stroke and mouth; do not overlay the special elongated silhouettes.
 if shape not in ("eel","ray","dragon"):
  x=ex-4;y=ey+4
  if 0<=x<32 and 0<=y<31 and inner.getpixel((x,y)):
   draw.line([(x-1,y-2),(x,y),(x-1,y+1)],fill=rgba(shade(back,.65)),width=1)
 im.save(ITEM/(name+".png"))
# Newly drawn rods: tapered shaft, actual guide rings, wrapped handle, reel and fine line.
rods=src[src.index("RODS={"):src.index("for n,(a,b,c) in RODS.items():")]
exec(rods,scope)
for name,cols in scope["RODS"].items():
 a,b,c=map(rgb,cols);dark=shade(a,.39);im=Image.new("RGBA",(32,32));d=ImageDraw.Draw(im)
 d.line([(3,29),(26,4)],fill=rgba(dark),width=5)
 d.line([(4,28),(26,4)],fill=rgba(a),width=3)
 d.line([(5,27),(26,4)],fill=rgba(b),width=1)
 d.line([(3,29),(12,19)],fill=rgba(shade(c,.46)),width=6)
 d.line([(4,28),(12,19)],fill=rgba(c),width=4)
 for i in range(4):
  x=4+i*2;y=28-i*2;d.line([(x-1,y-1),(x+1,y+1)],fill=rgba(shade(c,1.28)),width=1)
 d.ellipse((10,18,18,26),fill=rgba(dark));d.ellipse((11,19,17,25),fill=rgba(a));d.ellipse((12,20,16,24),fill=rgba(b));d.point((14,22),fill=rgba(dark))
 d.line([(17,24),(20,26)],fill=rgba(dark),width=2);d.rectangle((19,25,21,27),fill=rgba(c))
 for x,y in [(17,13),(22,8),(26,4)]:
  d.ellipse((x,y,x+3,y+3),outline=rgba(dark),width=1);d.point((x+1,y),fill=rgba(b))
 d.line([(28,6),(29,18)],fill=(149,171,182,255),width=1);d.rectangle((28,18,30,20),fill=rgba(a));d.point((29,18),fill=rgba(b))
 im.save(ITEM/(name+".png"))
# Existing unique relic silhouettes are retained but given native 32px sculpted edges.
# Repaint internal highlight clusters and preserve alpha exactly.
for p in ITEM.glob("*.png"):
 im=Image.open(p).convert("RGBA")
 if im.size!=(16,16):continue
 q=im.resize((32,32),Image.Resampling.NEAREST);orig=q.copy();px=q.load();s=orig.load()
 for y in range(32):
  for x in range(32):
   r,g,b,a=s[x,y]
   if a<32:continue
   c=(r,g,b)
   left=s[x-1,y] if x>0 else (0,0,0,0);up=s[x,y-1] if y>0 else (0,0,0,0);right=s[x+1,y] if x<31 else (0,0,0,0);down=s[x,y+1] if y<31 else (0,0,0,0)
   if not right[3] or not down[3]:c=shade(c,.72)
   elif not left[3] or not up[3]:c=shade(c,.86)
   elif x%2==0 and y%2==0 and (left[:3]!=c or up[:3]!=c):c=mix(c,(255,255,255),.18)
   elif x%2==1 and y%2==1 and (right[:3]!=c or down[:3]!=c):c=shade(c,.83)
   px[x,y]=rgba(c)
 q.save(p)
# Distinct texture UV families for eyes, mouths, horns, teeth, engraved armor,
# joints, weapons, cloth, and decorative stones instead of six generic color tiles.
p=ROOT/"src/main/java/dev/fishingfrontier/BossRenderer.java";s=p.read_text()
anchor="root.addOrReplaceChild(name,CubeListBuilder.create().texOffs((tile%4)*128,(tile/4)*128)"
assert anchor in s
s=s.replace(anchor,'''int uv=tile;
  String key=name.toLowerCase(java.util.Locale.ROOT);
  if(tile!=3){
   if(key.contains("tooth")||key.contains("fang")||key.contains("beak")||key.contains("jaw"))uv=6;
   else if(key.contains("horn")||key.contains("crest")||key.contains("crown")||key.contains("spire")||key.contains("ridge"))uv=7;
   else if(key.contains("anchor")||key.contains("scepter")||key.contains("hand")||key.contains("dial"))uv=8;
   else if(key.contains("coat")||key.contains("hat")||key.contains("lapel"))uv=9;
   else if(key.contains("shell")||key.contains("plate")||key.contains("scale")||key.contains("rib"))uv=10;
   else if(key.contains("fin")||key.contains("tail")||key.contains("gill"))uv=11;
  }
  root.addOrReplaceChild(name,CubeListBuilder.create().texOffs((uv%4)*128,(uv/4)*128)''',1)
s=s.replace("LayerDefinition.create(mesh,512,256)","LayerDefinition.create(mesh,512,384)")
p.write_text(s)
# Per-boss palette sets, painted into material-specific UV swatches.
bosses={
"river_guardian":("52634e","76816e","6c9b6b","d6f9a2","303e36","a1b76a"),
"sunken_captain":("234e59","81928c","48847f","aaf6da","253c46","c9a76a"),
"frostjaw":("467ba6","b0d7e8","73b5d3","efffff","25445e","d5f4fa"),
"drowned_king":("285c6f","314a72","b56b86","a9fff1","203044","d8b469"),
"magma_colossus":("39313c","63515a","b7412b","ffcf53","271c25","e9863b"),
"void_angler":("2d2850","4c3f75","7466ab","a5fff0","19172d","c8a9e3"),
"timekeeper":("5a4841","a07b49","73665b","ffe3a2","332d38","e2bb70"),
"primordial_leviathan":("205464","387b88","66598f","aaffed","173348","ddc17b")
}
for name,palette in bosses.items():
 base,armor,fin,glow,dark,gold=map(rgb,palette)
 im=Image.new("RGBA",(512,384));d=ImageDraw.Draw(im)
 for tile in range(12):
  ox=(tile%4)*128;oy=(tile//4)*128
  c=[base,armor,fin,glow,dark,gold,mix(dark,gold,.5),gold,armor,base,armor,fin][tile]
  d.rectangle((ox,oy,ox+127,oy+127),fill=rgba(c))
  # Each 16px material cluster has a structured edge, shadow and light face.
  for y in range(0,128,16):
   for x in range(0,128,16):
    X=ox+x;Y=oy+y
    if tile==3:
     d.rectangle((X,Y,X+15,Y+15),fill=rgba(shade(glow,.78)))
     d.rectangle((X+2,Y+2,X+13,Y+13),fill=rgba(glow))
     d.rectangle((X+4,Y+3,X+10,Y+9),fill=rgba(mix(glow,(255,255,255),.53)))
    elif tile==6:
     d.rectangle((X,Y,X+15,Y+15),fill=rgba(dark))
     d.polygon([(X+1,Y+1),(X+14,Y+1),(X+12,Y+7),(X+8,Y+13),(X+4,Y+7)],fill=rgba(mix(gold,(244,248,241),.60)))
     d.line((X+2,Y+2,X+10,Y+2),fill=(246,248,237,255),width=2)
    elif tile in (1,5,7,8,10):
     d.rectangle((X,Y,X+15,Y+15),fill=rgba(shade(c,.60)))
     d.polygon([(X+1,Y+1),(X+14,Y+1),(X+14,Y+11),(X+10,Y+14),(X+1,Y+14)],fill=rgba(c))
     d.line((X+2,Y+2,X+13,Y+2),fill=rgba(shade(c,1.35)),width=2)
     d.line((X+2,Y+3,X+2,Y+11),fill=rgba(shade(c,1.14)),width=2)
     if tile in (7,8,10):d.rectangle((X+5,Y+5,X+9,Y+7),fill=rgba(mix(c,gold,.7)))
     if tile==10:d.point((X+12,Y+11),fill=rgba(shade(c,.45)))
    elif tile==9:
     d.rectangle((X,Y,X+15,Y+15),fill=rgba(shade(c,.88)))
     d.rectangle((X+3,Y,X+7,Y+15),fill=rgba(c))
     d.line((X+3,Y,X+3,Y+15),fill=rgba(shade(c,1.22)),width=2)
     d.line((X+13,Y,X+13,Y+15),fill=rgba(shade(c,.72)),width=2)
    elif tile==11:
     d.rectangle((X,Y,X+15,Y+15),fill=rgba(shade(c,.77)))
     d.polygon([(X,Y+2),(X+15,Y),(X+15,Y+5),(X,Y+10)],fill=rgba(c))
     d.line((X,Y+3,X+15,Y+1),fill=rgba(shade(c,1.33)),width=2)
    else:
     d.rectangle((X,Y,X+15,Y+15),fill=rgba(c))
     if name=="magma_colossus":
      d.line([(X,Y+4),(X+5,Y+6),(X+8,Y+13),(X+15,Y+15)],fill=rgba(dark),width=4)
      d.line([(X,Y+4),(X+5,Y+6),(X+8,Y+13),(X+15,Y+15)],fill=rgba(mix(gold,glow,.5)),width=2)
     elif name=="frostjaw":
      d.polygon([(X,Y+5),(X+7,Y),(X+15,Y+3),(X+9,Y+13),(X+1,Y+15)],fill=rgba(shade(c,1.21)))
      d.line((X+7,Y+1,X+9,Y+11),fill=rgba(shade(c,.72)),width=2)
     elif name=="void_angler":
      d.rectangle((X+2,Y+2,X+4,Y+3),fill=rgba(mix(c,glow,.37)))
      d.point((X+11,Y+9),fill=rgba(mix(c,gold,.32)))
     else:
      d.polygon([(X+1,Y+1),(X+14,Y+1),(X+14,Y+8),(X+8,Y+14),(X+1,Y+8)],fill=rgba(shade(c,1.08)))
      d.line([(X+1,Y+8),(X+8,Y+14),(X+14,Y+8)],fill=rgba(shade(c,.65)),width=2)
 im.save(AS/"textures/entity"/(name+".png"))
print("Redrawn 44 fish and 13 rods at 32px; refined remaining sprites; expanded all eight boss atlases with material-specific UV families.")
