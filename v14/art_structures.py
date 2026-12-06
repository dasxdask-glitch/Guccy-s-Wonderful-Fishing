from pathlib import Path
from PIL import Image,ImageDraw
import json,math,hashlib,nbtlib
from nbtlib import Compound,List,Int,String
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
FA=F/"src/main/resources/assets/fishingfrontier";BA=B/"src/main/resources/assets/frontierbosses"
# Reuse the already verified 1.21.1 resource loader, not the old item painter.
scope={}
exec(Path("v13/art.py").read_text().split("for tier,palette in",1)[0],scope)
vanilla=scope["vanilla"];rgb=scope["rgb"];mix=scope["mix"];shade=scope["shade"]
fish=scope["fish"];before=scope["before"]
def armor_color(src,palette):
 a,b,c=map(rgb,palette);out=src.copy();result=[]
 for r,g,bl,alpha in src.getdata():
  if not alpha:result.append((0,0,0,0));continue
  t=max(0,min(1,((r*.299+g*.587+bl*.114)/255-.06)/.70))
  col=mix(a,b,t*2) if t<.5 else mix(b,c,(t-.5)*2)
  result.append((*col,alpha))
 out.putdata(result);return out
for tier,palette in {"tideforged":("173c43","448e91","c2f2d9"),"astral":("352947","8b72a9","e4cdf3")}.items():
 for part in ["helmet","chestplate","leggings","boots"]:
  src=vanilla("item/netherite_"+part);out=armor_color(src,palette)
  assert src.getchannel("A").tobytes()==out.getchannel("A").tobytes()
  out.save(FA/"textures/item"/(tier+"_"+part+".png"))
 for layer in (1,2):
  src=vanilla("models/armor/netherite_layer_"+str(layer))
  armor_color(src,palette).save(FA/"textures/models/armor"/(tier+"_layer_"+str(layer)+".png"))
# Original 16px templates and lures.
def draw(id,rows,colors):
 im=Image.new("RGBA",(16,16));px=im.load()
 for y,row in enumerate(rows):
  assert len(row)<=16 and y<16,(id,row)
  for x,k in enumerate(row):
   if k!=".":px[x,y]=(*rgb(colors[k]),255)
 im.save(FA/"textures/item"/(id+".png"))
template=["................","....OOOOOOOO....","...OHHHHHHHBO...","..OHHBBBBBBBSO..","..OHBBSSSBBBSO..","..OHBSCGCSBBSO..","..OHBSCGCSBBSO..","..OHBCCGCCBBSO..","..OHBSCGCSBBSO..","..OHBBSCGBBBSO..","..OHBBSSSBBBSO..","..OHBBBBBBBBSO..","...OSBBBBBSSO...","....OOOOOOOO...."]
for id,p in [("tideforged_upgrade_template",{"O":"29444a","H":"a3dac7","B":"528f8d","S":"32666e","C":"d4e4cc","G":"e5bc70"}),("astral_upgrade_template",{"O":"302741","H":"b9a2d5","B":"8874a6","S":"584769","C":"e7d4ee","G":"efcf7e"})]:draw(id,template,p)
lure=["...........OO...","..........OHO...",".........OHO....","........OHO.....",".......OHBO.....","......OHBBO.....",".....OHCBSO.....","....OHCCBSO.....","...OHCBBSO......","..OHBBBSO.......","..OSSSOO........","...OOO..........","....OO..........","...O..O.........","...OOOO........."]
for id,p in [("spinner_lure",{"O":"45494d","H":"e2e4df","B":"9ca7ac","C":"bbc8c9","S":"686d72"}),("spoon_lure",{"O":"6f4a24","H":"ffe2a0","B":"c99745","C":"e6c46b","S":"977039"}),("crystal_jig",{"O":"34576c","H":"e0f6ff","B":"7eb3d1","C":"b4dce8","S":"547c9e"})]:draw(id,lure,p)
# Treasure chests with an isometric top, wood slats, reinforced rims and
# unique tier hardware. Draw at 32px, deliberately downsample to 16px.
def icon_crate(wood,metal,gem):
 im=Image.new("RGBA",(32,32));d=ImageDraw.Draw(im);w=rgb(wood);m=rgb(metal);g=rgb(gem)
 def p(points,c):d.polygon(points,fill=(*c,255))
 def l(points,c,width=1):d.line(points,fill=(*c,255),width=width)
 o=shade(w,.35)
 p([(1,9),(16,2),(31,9),(31,24),(16,31),(1,24)],o)
 p([(3,9),(16,4),(29,9),(16,15)],mix(w,(255,231,189),.26))
 p([(3,11),(15,17),(15,28),(3,23)],w)
 p([(17,17),(29,11),(29,23),(17,28)],shade(w,.66))
 for k in (0,5,10):
  l([(3,12+k),(15,18+k)],shade(w,.53))
  l([(17,18+k),(29,12+k)],shade(w,.45))
 # continuous lid and corner bands
 l([(2,10),(16,16),(30,10)],shade(m,.43),3);l([(3,10),(16,15),(29,10)],m,2)
 l([(3,12),(3,23),(15,29)],shade(m,.66),2);l([(29,12),(29,23),(17,29)],shade(m,.45),2)
 l([(16,17),(16,29)],shade(m,.55),2)
 l([(7,7),(20,13)],m,2);l([(12,5),(25,11)],m,2)
 l([(7,17),(7,25)],m,2);l([(24,15),(24,25)],shade(m,.85),2)
 p([(12,16),(16,17),(20,15),(20,22),(16,24),(12,22)],shade(m,.35))
 p([(13,17),(16,18),(19,17),(19,21),(16,23),(13,21)],m)
 d.rectangle((15,18,17,20),fill=(*g,255));d.point((15,18),fill=(*mix(g,(255,255,255),.65),255))
 return im
def compact(im):
 im=im.convert("RGBA").resize((16,16),Image.Resampling.BOX);data=[]
 for r,g,b,a in im.getdata():data.append((r,g,b,255) if a>=110 else (0,0,0,0))
 im.putdata(data);return im
crates={"wooden_crate":("91643d","84705a","baa36a"),"iron_crate":("795237","a2a9ae","e0d1a2"),"golden_crate":("80512c","d3ad55","fff0a8"),"diamond_crate":("426a65","8ad4c4","c2ffff"),"abyssal_crate":("374459","8076a4","8ee9dc"),"celestial_crate":("55456d","c5b5e3","e5d091"),"champions_crate":("563c2f","dfba69","b1f1dc")}
for id,p in crates.items():compact(icon_crate(*p)).save(FA/"textures/item"/(id+".png"))
# Lower resolution on boss reward icons, not the locators or fish.
drops="guardian_scale captains_hook frostjaw_fang abyssal_crown infernal_essence void_lantern chrono_core primordial_essence leviathan_scale crown_of_the_seven_seas".split()
for id in drops:
 p=BA/"textures/item"/(id+".png");compact(Image.open(p)).save(p)
assert before=={id:hashlib.sha256((FA/"textures/item"/(id+".png")).read_bytes()).hexdigest() for id in fish}
# Repair exploration cabin interiors and doorways. Original templates did
# not explicitly clear most room air, allowing terrain or foliage inside.
# Keep the marker and bounding box in exactly the same position.
D=F/"src/main/resources/data/fishingfrontier"
for p in (D/"structure").glob("*.nbt"):
 n=nbtlib.load(p,gzipped=True);size=[int(x) for x in n["size"]];w,h,z=size;palette=n["palette"]
 blocks={tuple(int(x) for x in b["pos"]):b for b in n["blocks"]}
 def setb(x,y,z,name,props=None,overwrite=True):
  pos=(x,y,z)
  if not (0<=x<size[0] and 0<=y<size[1] and 0<=z<size[2]):return
  if not overwrite and pos in blocks:return
  st=Compound({"Name":String(name)})
  if props:st["Properties"]=Compound({k:String(v) for k,v in props.items()})
  if st not in palette:palette.append(st)
  blocks[pos]=Compound({"pos":List[Int](pos),"state":Int(palette.index(st))})
 for b in blocks.values():
  st=palette[int(b["state"])]
  if str(st["Name"])=="fishingfrontier:relic_altar":
   st["Name"]=String("minecraft:chiseled_stone_bricks");st.pop("Properties",None)
 if p.stem in ("fishing_outpost","abandoned_cabin"):
  x0=3;x1=w-4;z0=5;z1=z-4
  for x in range(x0+1,x1):
   for zz in range(z0+1,z1):
    for y in range(2,6):setb(x,y,zz,"minecraft:air",overwrite=False)
  for y in (2,3):setb(w//2,y,z0,"minecraft:air")
  # Actual workstation available inside the lodge instead of a vanilla table.
  setb(x0+1,2,z1-1,"fishingfrontier:fishermans_workbench")
  # Cap and fill roof ridge in its original footprint.
  for zz in range(z0-1,z1+2):
   for x in range(x0-1,x1+2):
    y=min(h-1,6+min(x-(x0-1),(x1+1)-x))
    setb(x,y,zz,"minecraft:dark_oak_planks")
  for x in range(x0,x1+1):
   ytop=min(h-1,6+min(x-(x0-1),(x1+1)-x))
   for y in range(6,ytop):
    for zz in (z0,z1):setb(x,y,zz,"minecraft:spruce_planks")
 n["blocks"]=List[Compound](list(blocks.values()));n.save(p,gzipped=True)
# Preserve arena markers, and clear the space directly above the ritual altar.
D=B/"src/main/resources/data/frontierbosses"
for p in (D/"structure").glob("*.nbt"):
 n=nbtlib.load(p,gzipped=True);w,h,z=map(int,n["size"]);palette=n["palette"];center=(w//2,z//2)
 blocks={tuple(map(int,b["pos"])):b for b in n["blocks"]}
 clear=Compound({"Name":String("minecraft:water" if p.stem in ("drowned_king_palace","leviathan_throne") else "minecraft:air")})
 if clear not in palette:palette.append(clear)
 for x in range(center[0]-2,center[0]+3):
  for zz in range(center[1]-2,center[1]+3):
   for y in range(2,min(6,h)):
    pos=(x,y,zz);blocks[pos]=Compound({"pos":List[Int](pos),"state":Int(palette.index(clear))})
 n["blocks"]=List[Compound](list(blocks.values()));n.save(p,gzipped=True)
# Update real preview sheets after all texture changes.
exec(Path("v13/art.py").read_text().split("def preview(",1)[1].split("preview(sorted",1)[0].join(["def preview(",""]),scope)
preview=scope["preview"]
preview(sorted((FA/"textures/item").glob("*.png")),"fishing-frontier-textures.png")
preview([p for p in sorted((BA/"textures/item").glob("*.png")) if not p.stem.endswith("_trophy")],"frontier-bosses-textures.png")
preview([p for p in sorted((FA/"textures/item").glob("*.png")) if p.stem not in fish and not p.stem.endswith(("_trophy","_charm"))],"frontier-equipment-and-materials.png")
preview([FA/"textures/item"/(id+".png") for id in crates],"frontier-crates.png")
for root in (F,B):
 p=root/"build.gradle";p.write_text(p.read_text().replace("version = '1.0.2'","version = '1.1.0'"))
 p=root/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(p.read_text().replace('version="1.0.2"','version="1.1.0"'))
print("Netherite-style armor, new crates, compact boss drops, template/lure sprites and repaired structure interiors.")
