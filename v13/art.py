from pathlib import Path
from PIL import Image,ImageDraw
import colorsys,math,json,io,zipfile,urllib.request,hashlib
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
FA=F/"src/main/resources/assets/fishingfrontier";BA=B/"src/main/resources/assets/frontierbosses"
fish={row.split()[0] for row in Path("overhaul/art.py").read_text().split('DATA="""',1)[1].split('"""',1)[0].strip().splitlines()}
before={id:hashlib.sha256((FA/"textures/item"/(id+".png")).read_bytes()).hexdigest() for id in fish}
def rgb(h):return tuple(bytes.fromhex(h))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def shade(a,t):return tuple(max(0,min(255,round(x*t))) for x in a)
def rgba(c):return (*c,255)
# Use the version-matched game resource as the source for recolored equipment.
# Keep the original alpha silhouette and wood grip; change every metal shade.
def read_json(url):
 with urllib.request.urlopen(url,timeout=60) as f:return json.load(f)
manifest=read_json("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json")
meta=read_json(next(v["url"] for v in manifest["versions"] if v["id"]=="1.21.1"))
info=meta["downloads"]["client"]
with urllib.request.urlopen(info["url"],timeout=120) as f:raw=f.read()
assert hashlib.sha1(raw).hexdigest()==info["sha1"]
jar=zipfile.ZipFile(io.BytesIO(raw))
def vanilla(path):return Image.open(io.BytesIO(jar.read("assets/minecraft/textures/"+path+".png"))).convert("RGBA")
def recolor(im,palette):
 # Diamond metal has a cyan/green hue. Preserve handle, seams, alpha and geometry.
 a,b,c=map(rgb,palette);out=im.copy();pixels=[]
 for r,g,bl,alpha in im.getdata():
  if not alpha:pixels.append((0,0,0,0));continue
  h,s,v=colorsys.rgb_to_hsv(r/255,g/255,bl/255)
  if .32<h<.65 and s>.10 or max(r,g,bl)-min(r,g,bl)<12:
   lum=(r*.299+g*.587+bl*.114)/255
   t=max(0,min(1,(lum-.08)/.88))
   col=mix(a,b,t*2) if t<.5 else mix(b,c,(t-.5)*2)
   pixels.append((*col,alpha))
  else:pixels.append((r,g,bl,alpha))
 out.putdata(pixels);return out
for tier,palette in {"tideforged":("173c43","448e91","c2f2d9"),"astral":("352947","8b72a9","e4cdf3")}.items():
 for part in ["sword","pickaxe","axe","shovel","hoe","helmet","chestplate","leggings","boots"]:
  src=vanilla("item/diamond_"+part)
  result=recolor(src,palette)
  assert result.getchannel("A").tobytes()==src.getchannel("A").tobytes()
  result.save(FA/"textures/item"/(tier+"_"+part+".png"))
 for layer in [1,2]:
  src=vanilla("models/armor/diamond_layer_"+str(layer))
  recolor(src,palette).save(FA/"textures/models/armor"/(tier+"_layer_"+str(layer)+".png"))
# Independently authored 32px item icons: larger shapes with deliberate
# material shading, inset bevels and asymmetrical highlight clusters.
def colors(p):
 a,b,c=map(rgb,p);return [shade(a,.48),a,shade(b,.75),b,c,mix(c,(255,255,255),.56)]
def canvas():return Image.new("RGBA",(32,32))
def poly(d,pts,c):d.polygon(pts,fill=rgba(c))
def line(d,pts,c,w=1):d.line(pts,fill=rgba(c),width=w)
def rect(d,xy,c):d.rectangle(xy,fill=rgba(c))
def ellipse(d,xy,c):d.ellipse(xy,fill=rgba(c))
def art(kind,palette,variant=0):
 o,a,s,b,c,h=colors(palette);im=canvas();d=ImageDraw.Draw(im)
 if kind=="compass":
  # Antique metal ring and distinct needle, tick marks, inset glass.
  ellipse(d,(12,0,19,7),o);ellipse(d,(14,2,17,5),c);ellipse(d,(15,3,16,4),a)
  ellipse(d,(2,4,29,31),o);ellipse(d,(4,6,27,29),a);ellipse(d,(5,6,26,27),b);ellipse(d,(7,8,24,26),o);ellipse(d,(8,9,23,25),shade(a,.72))
  for k in range(8):
   t=k*math.pi/4;x=round(15.5+7*math.sin(t));y=round(17+7*math.cos(t));rect(d,(x,y,x+1,y+1),c)
  for k in range(5):line(d,[(5+k,13-k),(6+k,12-k)],h,1)
  t=math.pi*(variant%8)/4-.65
  v=(math.cos(t),math.sin(t));w=(-v[1],v[0]);q=lambda x,y:(round(15.5+v[0]*x+w[0]*y),round(17+v[1]*x+w[1]*y))
  poly(d,[q(-8,0),q(0,-3),q(9,0),q(0,3)],o);poly(d,[q(0,-2),q(8,0),q(0,2)],h);poly(d,[q(-7,0),q(0,-2),q(0,2)],rgb("b84d4d"));ellipse(d,(14,15,17,18),c)
 elif kind=="crate":
  poly(d,[(2,9),(16,2),(30,9),(30,24),(16,31),(2,24)],o)
  poly(d,[(4,9),(16,4),(28,9),(16,15)],c)
  poly(d,[(4,11),(15,17),(15,28),(4,23)],b);poly(d,[(17,17),(28,11),(28,23),(17,28)],s)
  for k in (0,5,10):
   line(d,[(4,12+k),(15,18+k)],a,1);line(d,[(17,18+k),(28,12+k)],a,1)
  for x in (6,12):
   line(d,[(x,13),(x,24+x//6)],c,2)
  for x in (20,26):line(d,[(x,15-(x-20)//2),(x,26-(x-20)//2)],a,2)
  poly(d,[(12,15),(16,17),(20,15),(20,22),(16,24),(12,22)],o);poly(d,[(13,16),(16,18),(19,16),(19,21),(16,23),(13,21)],rgb("d1aa68"));rect(d,(15,19,17,21),o)
 elif kind=="fang":
  poly(d,[(20,1),(27,3),(30,8),(26,16),(19,24),(4,31),(7,22),(12,12)],o)
  poly(d,[(20,3),(26,5),(28,8),(24,15),(17,23),(7,28),(10,22),(15,12)],b)
  poly(d,[(20,4),(23,5),(21,13),(16,20),(9,26),(13,15)],c)
  line(d,[(20,5),(16,13),(11,22)],h,2);line(d,[(25,8),(23,15),(18,21)],s,2)
 elif kind=="hook":
  ellipse(d,(19,1,29,11),o);ellipse(d,(21,3,27,9),c);ellipse(d,(23,5,25,7),o)
  line(d,[(24,9),(24,22),(21,27),(15,29),(8,27),(4,22),(4,15)],o,6)
  line(d,[(23,10),(23,21),(20,26),(15,27),(9,25),(6,21),(6,16)],b,4)
  line(d,[(22,10),(22,21),(19,25),(14,26)],h,1)
  poly(d,[(2,13),(10,18),(5,18),(2,19)],o);poly(d,[(4,15),(8,17),(5,17)],c)
 elif kind=="crown":
  poly(d,[(1,5),(8,13),(12,8),(16,1),(20,8),(24,13),(31,5),(28,24),(25,29),(7,29),(3,24)],o)
  poly(d,[(4,9),(8,16),(13,10),(16,4),(19,10),(24,16),(28,9),(26,23),(24,26),(8,26),(5,23)],b)
  line(d,[(4,10),(8,17),(13,11),(16,5),(19,11),(24,17),(28,10)],c,2)
  rect(d,(8,23,24,25),h);rect(d,(8,26,24,27),s)
  for x,y in [(8,19),(16,16),(24,19)]:
   poly(d,[(x,y-3),(x+3,y),(x,y+3),(x-3,y)],o);poly(d,[(x,y-2),(x+2,y),(x,y+2),(x-2,y)],rgb("82d9c7"));rect(d,(x-1,y-1,x,y),h)
 elif kind=="lantern":
  ellipse(d,(12,0,20,7),o);ellipse(d,(14,2,18,5),c);ellipse(d,(15,3,17,4),a)
  poly(d,[(9,6),(23,6),(27,11),(26,27),(23,31),(9,31),(5,27),(5,11)],o)
  rect(d,(8,11,23,26),a);rect(d,(10,12,21,24),b);rect(d,(12,13,19,23),c)
  poly(d,[(16,12),(19,16),(18,21),(16,24),(13,20),(13,16)],h)
  for x in (8,22):rect(d,(x,11,x+2,26),s);line(d,[(x,11),(x,25)],c,1)
  rect(d,(8,7,23,10),b);line(d,[(9,8),(22,8)],h,1);rect(d,(8,27,23,29),b);line(d,[(9,27),(22,27)],c)
 elif kind=="scale":
  poly(d,[(15,1),(23,3),(29,10),(28,18),(22,25),(16,31),(7,26),(2,18),(3,10),(8,4)],o)
  poly(d,[(15,3),(22,5),(27,11),(26,18),(21,23),(16,28),(8,24),(4,18),(5,11),(9,6)],b)
  poly(d,[(15,4),(22,6),(24,11),(18,19),(11,22),(6,17),(8,10)],c)
  line(d,[(9,9),(14,6),(21,7)],h,2);line(d,[(8,20),(16,24),(24,18)],s,2);line(d,[(10,15),(15,13),(20,14)],b,2)
 elif kind=="crystal":
  poly(d,[(17,1),(23,4),(29,12),(25,22),(18,30),(10,28),(3,21),(5,10),(10,5)],o)
  poly(d,[(17,3),(22,6),(27,12),(23,21),(17,28),(11,26),(5,20),(7,11),(11,7)],b)
  poly(d,[(17,3),(20,8),(17,17),(11,24),(7,19),(8,12),(12,7)],c)
  poly(d,[(20,8),(26,12),(22,21),(17,28),(17,17)],s)
  line(d,[(17,4),(19,8),(16,16)],h,2);line(d,[(8,12),(11,8)],h,1);line(d,[(18,18),(22,13),(25,12)],c,1)
  if variant%2:poly(d,[(7,13),(11,10),(11,22),(7,19)],h)
 elif kind=="heart":
  poly(d,[(2,9),(5,4),(10,2),(16,6),(21,2),(27,4),(31,10),(29,18),(16,31),(3,18)],o)
  poly(d,[(4,9),(7,6),(10,4),(16,9),(22,4),(26,6),(28,10),(27,17),(16,28),(5,17)],b)
  poly(d,[(6,10),(10,6),(16,11),(22,6),(26,10),(24,16),(16,24),(8,16)],c)
  line(d,[(7,9),(10,7),(13,10)],h,2);line(d,[(17,24),(23,18),(26,14)],s,2)
 elif kind=="gear":
  for k in range(8):
   t=k*math.pi/4;x=round(16+12*math.cos(t));y=round(16+12*math.sin(t));rect(d,(x-3,y-3,x+3,y+3),o);rect(d,(x-2,y-2,x+2,y+2),b)
  ellipse(d,(3,3,29,29),o);ellipse(d,(5,5,27,27),b);ellipse(d,(7,7,25,25),c);ellipse(d,(10,10,22,22),o);ellipse(d,(12,12,20,20),s);ellipse(d,(14,14,18,18),h)
  line(d,[(7,12),(10,8),(15,7)],h,2)
 elif kind=="ingot":
  poly(d,[(1,16),(12,5),(25,5),(31,13),(20,25),(5,25)],o)
  poly(d,[(3,16),(13,7),(24,7),(28,13),(18,21),(6,21)],c);poly(d,[(6,21),(18,21),(28,13),(28,16),(19,23),(6,23)],s)
  line(d,[(5,15),(13,8),(23,8)],h,2);line(d,[(10,18),(20,18),(25,13)],b,2)
 elif kind=="spool":
  ellipse(d,(5,1,27,9),o);ellipse(d,(7,3,25,7),c);rect(d,(8,8,24,24),o);rect(d,(10,9,22,23),b)
  for y in range(9,24,3):line(d,[(10,y+1),(22,y)],c,1);line(d,[(10,y+2),(22,y+1)],s,1)
  ellipse(d,(5,23,27,31),o);ellipse(d,(7,24,25,28),b);line(d,[(9,25),(23,25)],h,1);line(d,[(23,17),(29,21),(29,26)],c,2)
 elif kind=="rod":
  line(d,[(3,29),(27,3)],o,5);line(d,[(4,28),(27,3)],b,3);line(d,[(5,27),(27,3)],c,1);line(d,[(3,29),(11,20)],rgb("59402f"),6);line(d,[(3,28),(11,20)],rgb("a07851"),3)
  for k in range(4):line(d,[(4+2*k,28-2*k),(6+2*k,29-2*k)],rgb("cfac82"),1)
  ellipse(d,(9,16,19,26),o);ellipse(d,(11,18,17,24),b);ellipse(d,(13,19,16,22),c);line(d,[(17,24),(21,25)],o,2);rect(d,(20,24,22,26),a)
  for x,y in [(18,13),(23,8),(27,3)]:ellipse(d,(x,y,x+3,y+3),o);rect(d,(x+1,y+1,x+2,y+2),h)
  line(d,[(29,5),(30,18)],rgb("9da9a7"),1);rect(d,(29,18,31,20),b)
 elif kind=="worm":
  pts=[(3,25),(5,21),(9,19),(14,21),(19,19),(21,14),(20,9),(24,5),(28,4)]
  line(d,pts,o,6);line(d,pts,b,4);line(d,[(4,24),(6,21),(10,20),(14,22),(19,18),(20,13),(20,9),(24,5)],c,1)
  for x,y in [(7,20),(14,20),(20,17),(21,10),(25,5)]:rect(d,(x,y,x+1,y+1),s)
 elif kind=="bobber":
  rect(d,(14,1,17,7),o);rect(d,(15,2,16,5),c);ellipse(d,(4,6,27,29),o);ellipse(d,(6,8,25,27),b);ellipse(d,(8,9,23,18),c);rect(d,(7,17,24,19),s);poly(d,[(7,20),(24,20),(22,25),(16,27),(10,25)],rgb("e4ddc9"));line(d,[(9,12),(12,10),(16,10)],h,2)
 elif kind=="charm":
  ellipse(d,(12,0,19,7),o);ellipse(d,(14,2,17,5),c)
  poly(d,[(16,5),(26,10),(29,19),(23,28),(16,31),(7,27),(3,19),(6,10)],o)
  poly(d,[(16,7),(24,12),(26,19),(22,26),(16,28),(9,25),(5,19),(8,12)],b)
  poly(d,[(16,10),(22,16),(16,25),(10,16)],a);poly(d,[(16,12),(20,16),(16,22),(12,16)],c);line(d,[(16,13),(13,16)],h,2);line(d,[(8,13),(11,10),(15,8)],h,1)
 elif kind=="pearl":
  ellipse(d,(3,3,28,28),o);ellipse(d,(5,5,26,26),s);ellipse(d,(6,5,24,24),b);ellipse(d,(8,7,21,20),c);ellipse(d,(9,8,15,13),h);line(d,[(9,23),(16,25),(23,21)],a,2)
 else:
  # Irregular material chunk, rather than a round medallion.
  poly(d,[(7,4),(18,1),(25,6),(30,14),(27,23),(18,30),(8,26),(2,18),(3,10)],o)
  poly(d,[(8,6),(18,3),(23,8),(28,14),(25,22),(18,27),(9,24),(4,18),(5,11)],b)
  poly(d,[(8,7),(18,4),(23,9),(18,18),(11,22),(6,16)],c)
  poly(d,[(18,18),(23,9),(28,14),(25,22),(18,27),(11,24)],s);line(d,[(8,9),(16,5),(21,8)],h,2);line(d,[(8,18),(12,14),(17,15)],a,1)
 return im
palettes={
"wood":("60432d","99704a","cfac79"),"iron":("606367","a6afb2","e2e4dd"),"gold":("855b28","c79a40","f4d77c"),"diamond":("286c71","56bdb6","b2e9dc"),"copper":("854f39","be805b","e7b08a"),"abyssal":("45446d","7778a0","b0acd0"),"celestial":("675384","9e8bc5","e1ceec"),"champion":("7a613a","bfa066","e5cd8a"),"crystal":("4f7892","8db9c9","d5e9e9"),"frozen":("3b6787","83b8d5","ddf8ff"),"frost":("3b6787","83b8d5","ddf8ff"),"molten":("793b2d","d16832","ffcf70"),"infernal":("71342d","ca5137","ffcc71"),"void":("392d55","7762a8","bde9dc"),"astral":("493d6a","8675b1","e1d4ef"),"primordial":("315968","70a5aa","e5d394"),"netherite":("3d3544","776777","b8a7ae"),"tide":("245a60","4e9f9e","8bd7c5"),"star":("795d47","bba064","fff0b6"),"ember":("71342d","ca5137","ffcc71"),"guardian":("486341","93aa6f","d4deb0"),"lunar":("596079","98a8bf","d5dfed"),"eternal":("64516f","a391b2","ead8c2")}
def pal(id):
 for k,p in palettes.items():
  if k in id:return p
 return ("605443","a29979","d4c8a7")
relics=["mossy_idol","cursed_anchor","frozen_relic","abyssal_sigil","molten_heart","astral_pearl","broken_hourglass","heart_of_the_seven_seas"]
relic_pal=["guardian","iron","frozen","abyssal","molten","astral","gold","primordial"]
special={
"guardian_scale":("scale","guardian"),"captains_hook":("hook","iron"),"frostjaw_fang":("fang","frozen"),"abyssal_crown":("crown","abyssal"),"infernal_essence":("heart","infernal"),"void_lantern":("lantern","void"),"chrono_core":("gear","gold"),"primordial_essence":("heart","primordial"),"crown_of_the_seven_seas":("crown","gold"),"fish_scales":("scale","tide"),"golden_scale":("scale","gold"),"leviathan_scale":("scale","primordial"),"frozen_crystal":("crystal","frozen"),"celestial_fragment":("crystal","celestial"),"abyssal_pearl":("pearl","abyssal"),"pearl_of_renewal":("pearl","tide"),"molten_core":("chunk","molten"),"tideforged_ingot":("ingot","tide"),"astral_alloy":("ingot","astral"),"essence_of_eternity":("crystal","eternal")}
for A in (FA,BA):
 for p in (A/"textures/item").glob("*.png"):
  id=p.stem
  if id in fish or id.startswith(("tideforged_","astral_")) and id.split("_")[-1] in ["sword","pickaxe","axe","shovel","hoe","helmet","chestplate","leggings","boots"] or id.endswith("_trophy"):continue
  variant=0;palette=pal(id);kind=None
  if id in relics:variant=relics.index(id);kind="compass";palette=palettes[relic_pal[variant]]
  elif id in special:kind,key=special[id];palette=palettes[key]
  elif id.endswith("_crate"):kind="crate"
  elif id.endswith("_hook"):kind="hook"
  elif id.endswith(("_line","_reel")):kind="spool"
  elif id.endswith("_bobber"):kind="bobber"
  elif id.endswith("_charm"):kind="charm"
  elif id.endswith("_fishing_rod") or id=="rod_of_eternity":kind="rod"
  elif id in ("earthworm","glow_worm","maggot"):kind="worm";palette=("6f3f39","ae7161","d49b7b") if id=="earthworm" else ("55743c","89ad59","d3e6a3") if id=="glow_worm" else ("8c7958","c3ae85","e4d7b4")
  elif id.endswith("_bait") and id!="minnow_bait":kind="chunk"
  elif id=="fishing_compass":kind="compass"
  if kind:art(kind,palette,variant).save(p)
# No edits to any of the approved fish.
assert before=={id:hashlib.sha256((FA/"textures/item"/(id+".png")).read_bytes()).hexdigest() for id in fish}
def preview(paths,out):
 paths=list(paths);cols=8;im=Image.new("RGB",(cols*100,((len(paths)+cols-1)//cols)*86),(192,192,192));d=ImageDraw.Draw(im)
 for i,p in enumerate(paths):
  x=(i%cols)*100;y=i//cols*86;icon=Image.open(p).convert("RGBA");icon=icon.resize((64,64),Image.Resampling.NEAREST);im.paste(icon,(x+18,y),icon)
  words=p.stem.split("_");lines=[""]
  for word in words:
   if len(lines[-1])+len(word)>15 and lines[-1]:lines.append("")
   lines[-1]+=(" " if lines[-1] else "")+word
  for j,line0 in enumerate(lines[:2]):d.text((x+3,y+65+j*10),line0,fill=(32,32,32))
 im.save(out)
preview(sorted((FA/"textures/item").glob("*.png")),"fishing-frontier-textures.png")
preview([p for p in sorted((BA/"textures/item").glob("*.png")) if not p.stem.endswith("_trophy")],"frontier-bosses-textures.png")
preview([BA/"textures/item"/(id+".png") for id in relics],"frontier-compasses.png")
preview([p for p in sorted((FA/"textures/item").glob("*.png")) if p.stem not in fish and not p.stem.endswith("_trophy")],"frontier-equipment-and-materials.png")
for root in (F,B):
 p=root/"build.gradle";p.write_text(p.read_text().replace("version = '1.0.1'","version = '1.0.2'"))
 p=root/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(p.read_text().replace('version="1.0.1"','version="1.0.2"'))
print("Approved 44 fish unchanged. Recolored vanilla-proportioned equipment and worn armor; original higher-detail material and utility sprites.")
