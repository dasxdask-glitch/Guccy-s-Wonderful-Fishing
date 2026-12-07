from pathlib import Path
from PIL import Image,ImageDraw
import base64,zlib,hashlib
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
A=F/"src/main/resources/assets/fishingfrontier";BA=B/"src/main/resources/assets/frontierbosses"
I=A/"textures/item"
fish={row.split()[0] for row in Path("overhaul/art.py").read_text().split('DATA="""',1)[1].split('"""',1)[0].strip().splitlines()}
before={id:hashlib.sha256((I/(id+".png")).read_bytes()).hexdigest() for id in fish}
# Nine original sprites extracted from approved art, recolored magenta.
packed="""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"""
raw=zlib.decompress(base64.b64decode(packed));assert len(raw)==9*512
colors=["000000","24152c","392041","502151","69265f","85266f","a3348b","c54aa9","df67c1","ec8bd4","f3b2e3","fce1f5","fff5fb","56344e","ac6394","d6a5bf"]
pal=[(0,0,0,0)]+[(*bytes.fromhex(c),255) for c in colors[1:]]
parts="sword pickaxe axe shovel hoe helmet chestplate leggings boots".split()
for k,part in enumerate(parts):
 indices=[v for b in raw[k*512:(k+1)*512] for v in (b>>4,b&15)]
 im=Image.new("RGBA",(32,32));im.putdata([pal[i] for i in indices]);im.save(I/("astral_"+part+".png"))
# Match worn armor colors to the inventory set, with star emblems on helmet
# and breastplate and magenta trim on the existing vanilla-shaped model.
for layer in (1,2):
 p=A/"textures/models/armor"/("astral_layer_"+str(layer)+".png");im=Image.open(p).convert("RGBA")
 data=[]
 for r,g,b,a in im.getdata():
  index=max(1,min(11,round((r*.35+g*.25+b*.4)/255*11)))
  data.append((*pal[index][:3],a) if a else (0,0,0,0))
 im.putdata(data);px=im.load()
 def star(x,y):
  for dx,dy,i in [(0,0,12),(1,0,10),(-1,0,10),(0,-1,10),(0,1,10),(0,2,7),(0,-2,7)]:
   xx=x+dx;yy=y+dy
   if 0<=xx<im.width and 0<=yy<im.height and px[xx,yy][3]:px[xx,yy]=pal[i]
 if layer==1:star(12,10);star(24,22);star(44,23)
 else:star(7,22);star(24,22)
 im.save(p)
# Refine treasure crates at 32px: rectangular chest, separate lid, horizontal
# seam, visible latch, wood grain and tiered metal corner fittings.
def rgb(h):return tuple(bytes.fromhex(h))
def shade(c,f):return tuple(max(0,min(255,round(v*f))) for v in c)
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
crates={"wooden_crate":("91643d","84705a","baa36a"),"iron_crate":("795237","a2a9ae","e0d1a2"),"golden_crate":("80512c","d3ad55","fff0a8"),"diamond_crate":("426a65","8ad4c4","c2ffff"),"abyssal_crate":("374459","8076a4","8ee9dc"),"celestial_crate":("55456d","c5b5e3","e5d091"),"champions_crate":("563c2f","dfba69","b1f1dc")}
def chest(wood,metal,gem):
 w,m,g=map(rgb,(wood,metal,gem));o=shade(w,.35)
 im=Image.new("RGBA",(32,32));d=ImageDraw.Draw(im)
 def poly(pts,c):d.polygon(pts,fill=(*c,255))
 def line(pts,c,width=1):d.line(pts,fill=(*c,255),width=width)
 poly([(1,8),(9,3),(30,7),(30,24),(22,29),(1,25)],o)
 poly([(3,9),(22,13),(22,27),(3,23)],w)
 poly([(24,13),(28,10),(28,23),(24,26)],shade(w,.70))
 # front and side of raised lid
 poly([(3,8),(9,5),(28,8),(22,12)],mix(w,(255,236,198),.32))
 poly([(3,9),(22,13),(22,16),(3,12)],shade(w,1.12))
 poly([(24,13),(28,10),(28,13),(24,16)],shade(w,.83))
 line([(2,13),(23,17),(29,13)],o,2)
 line([(3,14),(22,18)],shade(w,.61))
 # distinct horizontal grain bands on the front and right panels
 for k in (0,3,6):
  line([(4,16+k),(21,19+k)],shade(w,.77))
  line([(24,19+k),(28,16+k)],shade(w,.54))
 # top grain and metal reinforced corners
 line([(7,7),(25,10)],shade(w,.88));line([(10,6),(26,9)],shade(w,1.09))
 for x in (4,20):
  y=10+(x-4)//5
  line([(x,y),(x,y+3)],m,2);line([(x,y+6),(x,y+12)],shade(m,.82),2)
 line([(24,14),(24,25)],shade(m,.66),2)
 line([(27,12),(27,22)],shade(m,.55),2)
 # centered clasp bridging the lid seam
 poly([(10,12),(15,13),(15,20),(10,19)],shade(m,.38))
 poly([(11,13),(14,14),(14,18),(11,18)],m)
 d.point((11,14),fill=(*mix(m,(255,255,255),.55),255));d.point((12,16),fill=(*g,255));d.point((13,17),fill=(*o,255))
 return im
for id,c in crates.items():chest(*c).save(I/(id+".png"))
# Slightly simplify miscellaneous 32px icons, not approved fish, gear,
# crates or existing 16px icons. Preserve the silhouettes and dimensions.
for folder in (I,BA/"textures/item"):
 for p in folder.glob("*.png"):
  id=p.stem
  if id in fish or id in crates or id.startswith(("astral_","tideforged_")) and id.split("_")[-1] in parts:continue
  im=Image.open(p).convert("RGBA")
  if im.size!=(32,32):continue
  alpha=im.getchannel("A")
  out=im.convert("RGB").quantize(colors=22,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert("RGBA");out.putalpha(alpha);out.save(p)
assert before=={id:hashlib.sha256((I/(id+".png")).read_bytes()).hexdigest() for id in fish}
scope={"Image":Image,"ImageDraw":ImageDraw};src=Path("v13/art.py").read_text()
exec("def preview("+src.split("def preview(",1)[1].split("preview(sorted",1)[0],scope)
preview=scope["preview"]
preview(sorted(I.glob("*.png")),"fishing-frontier-textures.png")
preview([p for p in sorted(I.glob("*.png")) if p.stem not in fish and not p.stem.endswith(("_trophy","_charm"))],"frontier-equipment-and-materials.png")
preview([p for p in sorted((BA/"textures/item").glob("*.png")) if not p.stem.endswith("_trophy")],"frontier-bosses-textures.png")
preview([I/(id+".png") for id in crates],"frontier-crates.png")
preview([I/("astral_"+part+".png") for part in parts],"frontier-astral-set.png")
for root in (F,B):
 p=root/"build.gradle";p.write_text(p.read_text().replace("version = '1.1.3'","version = '1.1.4'"))
 p=root/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(p.read_text().replace('version="1.1.3"','version="1.1.4"'))
print("Installed approved original Astral sprites, matching worn armor color, genuine chest-style crate icons and slightly simplified miscellaneous item palettes.")
