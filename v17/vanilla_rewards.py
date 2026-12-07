from pathlib import Path
import json,io,zipfile,urllib.request,hashlib
from PIL import Image,ImageDraw
B=Path("FrontierBosses-source");A=B/"src/main/resources/assets/frontierbosses";I=A/"textures/item";M=A/"models/item"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
def write(p,d):p.write_text(json.dumps(d,indent=2))
# Exact vanilla item silhouettes, with original hand-placed embellishments.
def getjson(url):
 with urllib.request.urlopen(url,timeout=60) as f:return json.load(f)
manifest=getjson("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json")
meta=getjson(next(v["url"] for v in manifest["versions"] if v["id"]=="1.21.1"))
info=meta["downloads"]["client"]
with urllib.request.urlopen(info["url"],timeout=120) as f:raw=f.read()
assert hashlib.sha1(raw).hexdigest()==info["sha1"]
jar=zipfile.ZipFile(io.BytesIO(raw))
def native(name):
 # A few vanilla inventory models use block textures, and not every
 # vanilla item has its own flat PNG. Resolve both namespaces.
 for kind in ("item","block"):
  path="assets/minecraft/textures/"+kind+"/"+name+".png"
  if path in jar.namelist():
   return Image.open(io.BytesIO(jar.read(path))).convert("RGBA")
 raise KeyError(name)
def rgb(s):return tuple(bytes.fromhex(s))
palettes=[
("152c25","37624c","70ae80","d3e8b3"),
("222a37","485975","84a0b7","cae9ec"),
("203851","456b91","86c5e0","e2f5ff"),
("193b4e","346d85","61b8bd","d7e8ba"),
("492520","82432a","d4753d","ffdb85"),
("2c193d","594078","a47ac5","e3bcf5"),
("473626","87673b","c5a35b","f7e6ac"),
("203740","436875","7ebbbf","ffe0a2")]
def recolor(im,pal):
 colors=[rgb(x) for x in pal];out=im.copy();data=[]
 for r,g,b,a in im.getdata():
  if not a:data.append((0,0,0,0));continue
  t=(r*.299+g*.587+b*.114)/255*3
  n=min(2,int(t));f=t-n
  data.append((*[round(x+(y-x)*f) for x,y in zip(colors[n],colors[n+1])],a))
 out.putdata(data);return out
# Vanilla-sized inventory icons. Use distinct silhouette features on each
# weapon and repeat the same motif across all its drawing/loading states.
# Ornament pixels are only attached to existing opaque metal/wood pixels.
weapons=[
("riverbound_bow","bow",0),("phantom_crossbow","crossbow",1),
("glacier_trident","trident",2),("royal_tide_trident","trident",3),
("ember_crossbow","crossbow",4),("void_bow","bow",5),
("chronos_crossbow","crossbow",6),("leviathan_trident","trident",7)]
def ornament(im,tier,kind):
 # Operate at actual vanilla 16px; scale any source to 16 only if necessary.
 if im.size!=(16,16):im=im.resize((16,16),Image.Resampling.NEAREST)
 px=im.load();d=ImageDraw.Draw(im);dark,mid,bright,glow=map(rgb,palettes[tier])
 opaque=[(x,y) for y in range(16) for x in range(16) if px[x,y][3]]
 # Select limb/metal pixels close to the desired motifs, not bowstrings.
 thick=[(x,y) for x,y in opaque if sum(0<=x+dx<16 and 0<=y+dy<16 and px[x+dx,y+dy][3]>0 for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)])>=2]
 def nearest(x,y):return min(thick or opaque,key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
 def point(x,y,c):
  if 0<=x<16 and 0<=y<16:d.point((x,y),fill=(*c,255))
 def fin(x,y,dx,dy):
  x,y=nearest(x,y);point(x,y,bright);point(x+dx,y+dy,mid);point(x+2*dx,y+2*dy,dark)
 def gem(x,y):
  x,y=nearest(x,y);point(x,y,glow)
  for dx,dy in [(0,1),(1,0)]:point(x+dx,y+dy,bright)
 if kind=="bow":
  if tier==0:
   fin(3,3,-1,0);fin(11,12,0,1);gem(11,6)
  else:
   fin(7,2,0,-1);fin(13,10,1,0);gem(12,5);gem(8,12)
 elif kind=="crossbow":
  if tier==1:
   fin(2,4,-1,0);fin(12,3,1,-1);gem(7,7)
  elif tier==4:
   fin(3,3,0,-1);fin(13,5,1,0);fin(9,8,1,0);gem(7,8)
  else:
   gem(7,5);gem(4,4);gem(11,4);fin(7,10,-1,0)
 else:
  # Three different fork heads: crystalline barbs, a broad royal crest,
  # and an asymmetric celestial crescent. Vanilla shaft remains intact.
  if tier==2:
   fin(8,3,-1,-1);fin(12,4,1,-1);gem(12,1)
  elif tier==3:
   fin(8,4,-1,0);fin(13,5,1,0);gem(10,4);gem(12,5)
  else:
   fin(8,3,-1,-1);fin(14,5,1,0);gem(11,3);gem(7,8)
 return im
for id,kind,tier in weapons:
 if kind=="trident":
  # Reuse the inventory sprite; existing handheld transforms are preserved.
  im=recolor(native("trident"),palettes[tier]);ornament(im,tier,kind).save(I/(id+".png"))
 else:
  # Current models refer to these original state filenames. Replace only
  # PNGs; retain client predicates, display transforms and gameplay.
  for p in sorted(I.glob(id+"*.png")):
   suffix=p.stem[len(id):]
   src=("bow" if kind=="bow" else "crossbow_standby") if not suffix else kind+suffix
   try:im=native(src)
   except KeyError:
    # Only existing referenced animation textures; don't invent a state.
    continue
   ornament(recolor(im,palettes[tier]),tier,kind).save(p)
# Distinct vanilla-style progression materials: each starts from a
# different object and gains individually placed details, not merely hue.
materials=[
("guardian_scale","turtle_scute",0),("captains_hook","tripwire_hook",1),
("frostjaw_fang","ghast_tear",2),("abyssal_crown","golden_helmet",3),
("infernal_essence","magma_cream",4),("void_lantern","soul_lantern",5),
("chrono_core","amethyst_shard",6),("primordial_essence","heart_of_the_sea",7),
("leviathan_scale","prismarine_shard",7),("crown_of_the_seven_seas","golden_helmet",7)]
# Deliberate custom pixel motifs: shell ridge, hook barb, pointed fang,
# crown prongs, ember cracks, lantern cage, clock dial and pearl star.
motifs=[
[(7,6,2),(8,5,3),(9,6,2),(8,7,3),(8,8,1),(8,9,1)],
[(11,5,3),(12,5,2),(13,6,1),(13,7,0),(12,8,2)],
[(9,3,3),(10,2,2),(11,1,0),(8,5,2),(7,7,3)],
[(4,3,0),(4,2,2),(8,1,3),(12,2,2),(12,3,0),(8,5,3),(7,6,2),(9,6,2)],
[(6,4,3),(7,5,3),(7,6,2),(8,7,3),(9,7,2),(10,8,3)],
[(6,5,2),(7,5,3),(9,5,3),(10,5,2),(7,8,3),(9,8,3)],
[(8,5,3),(8,6,3),(8,7,3),(9,7,2),(10,7,2),(7,9,3)],
[(8,3,2),(8,4,3),(6,6,3),(7,6,3),(8,6,3),(9,6,3),(10,6,2),(8,7,3),(8,8,2)],
[(9,3,3),(8,4,3),(7,5,2),(6,6,2),(7,8,3),(6,9,2)],
[(3,2,2),(5,3,3),(8,0,0),(8,1,3),(11,3,3),(13,2,2),(7,5,2),(8,5,3),(9,5,2)]
]
for (id,source,tier),motif in zip(materials,motifs):
 try:
  base=native(source)
 except KeyError:
  # Some 3D block-items have no suitable flat texture. Preserve the
  # previous original icon and simplify it instead of failing the build.
  base=Image.open(I/(id+".png")).convert("RGBA")
  print("Using existing original icon for",id,"(no flat vanilla asset:",source,")")
 im=recolor(base,palettes[tier]).resize((16,16),Image.Resampling.NEAREST)
 d=ImageDraw.Draw(im);colors=list(map(rgb,palettes[tier]))
 for x,y,c in motif:d.point((x,y),fill=(*colors[c],255))
 im.save(I/(id+".png"))
# Actual final artwork preview; no retired utility charms.
ids=[x[0] for x in weapons+materials]
sheet=Image.new("RGB",(6*128,3*112),(180,180,180));d=ImageDraw.Draw(sheet)
for i,id in enumerate(ids):
 x=i%6*128;y=i//6*112;im=Image.open(I/(id+".png")).convert("RGBA").resize((64,64),Image.Resampling.NEAREST)
 sheet.paste(im,(x+32,y+4),im);words=id.replace("_"," ").title().split()
 d.text((x+5,y+76)," ".join(words[:-1]),fill=(30,30,30));d.text((x+5,y+90),words[-1],fill=(30,30,30))
sheet.save("frontier-boss-rewards.png")
for path in [B/"build.gradle",B/"src/main/resources/META-INF/neoforge.mods.toml"]:
 path.write_text(rep(path.read_text(),"1.2.3","1.2.4"))
print("Vanilla-style original boss equipment and material motifs installed; weapon abilities and all fishing assets unchanged.")
