from pathlib import Path
import json,math,random,nbtlib
from nbtlib import Compound,List,Int,String
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
D=F/"src/main/resources/data/fishingfrontier"
BD=B/"src/main/resources/data/frontierbosses"
def write(p,v):p.write_text(json.dumps(v,indent=2))
# Random-spread distances in chunks. No change to vanilla structure sets.
spacing={
"fishing_outpost":(92,48),"abandoned_cabin":(104,56),
"sunken_sanctuary":(116,64),"frozen_shrine":(120,68),
"astral_observatory":(112,60),"temple_of_the_seven_seas":(160,88),
"river_guardian_grove":(112,64),"phantom_shipyard":(104,56),
"frostjaw_glacier":(128,72),"drowned_king_palace":(136,76),
"magma_forge":(116,64),"void_angler_vault":(128,72),
"timekeeper_citadel":(136,76),"leviathan_throne":(176,96)}
for root in (D,BD):
 for p in (root/"worldgen/structure_set").glob("*.json"):
  if p.stem not in spacing:continue
  d=json.loads(p.read_text());a,b=spacing[p.stem]
  d["placement"]["spacing"]=a;d["placement"]["separation"]=b
  write(p,d)
# The search algorithm already reads the actual placement spacing. Expand
# the search grid from 25x25 to 33x33 to compensate for rare biomes.
for root,ns in [(F,"fishingfrontier"),(B,"frontierbosses")]:
 j=root/"src/main/java/dev"/ns
 for name in ("ArenaLocator","WorldgenSmoke"):
  p=j/(name+".java");s=p.read_text()
  for v in ("dx","dz","x","z"):
   s=s.replace(v+"=-12;",v+"=-16;").replace(v+"<=12;",v+"<=16;")
  s=s.replace("new ArrayList<>(625)","new ArrayList<>(1089)")
  p.write_text(s)
# Rewards are tied to the structure theme. One additional independent
# valuable roll; template chances remain modest.
def item(id,weight,lo=1,hi=1):
 e={"type":"minecraft:item","name":id if ":" in id else "minecraft:"+id,"weight":weight}
 if lo!=1 or hi!=1:e["functions"]=[{"function":"minecraft:set_count","count":{"type":"minecraft:uniform","min":lo,"max":hi}}]
 return e
def pool(entries,rolls=1,chance=None):
 p={"rolls":rolls,"entries":entries}
 if chance is not None:p["conditions"]=[{"condition":"minecraft:random_chance","chance":chance}]
 return p
def ff(id,weight,lo=1,hi=1):return item("fishingfrontier:"+id,weight,lo,hi)
common=[item("string",6,2,5),item("bread",5,1,3),item("iron_ingot",4,1,3),item("coal",5,2,5),item("emerald",2,1,2),ff("fish_scales",8,2,4),ff("earthworm",5,2,5),ff("golden_scale",2)]
themes={
"fishing_outpost":(3,.30,.15,0,[ff("iron_hook",2),ff("minnow_bait",5,2,4),ff("wooden_crate",2),item("name_tag",1)]),
"abandoned_cabin":(3,.35,.18,0,[ff("glow_worm",5,2,4),ff("reinforced_line",2),ff("iron_crate",2),item("gold_ingot",3,1,2)]),
"sunken_sanctuary":(4,.45,.28,.025,[ff("abyssal_pearl",4,1,2),ff("golden_scale",4,1,2),item("prismarine_shard",6,2,5),item("nautilus_shell",2),ff("golden_crate",2)]),
"frozen_shrine":(4,.40,.25,.02,[ff("frozen_crystal",5,1,3),ff("crystal_bobber",2),item("packed_ice",5,2,6),ff("iron_crate",2)]),
"astral_observatory":(4,.55,.25,.10,[ff("celestial_fragment",5,1,2),ff("void_bait",4,2,4),item("ender_pearl",5,1,3),item("amethyst_shard",4,2,4),ff("celestial_crate",1)]),
"temple_of_the_seven_seas":(5,.65,.38,.07,[ff("abyssal_pearl",5,1,2),ff("celestial_fragment",3,1,2),ff("leviathan_scale",1),ff("abyssal_crate",2),item("prismarine_crystals",5,2,5)])}
for name,(rolls,chance,tide,astral,extras) in themes.items():
 valuable=[item("gold_ingot",5,1,3),item("emerald",4,1,3),item("diamond",2),item("experience_bottle",3,1,3),ff("golden_scale",4,1,2)]
 if name in ("astral_observatory","temple_of_the_seven_seas"):
  valuable.append(item("netherite_scrap",1));valuable.append(item("heart_of_the_sea",1))
 pools=[pool(common+extras,rolls),pool(valuable,chance=chance),pool([ff("tideforged_upgrade_template",1)],chance=tide)]
 if astral:pools.append(pool([ff("astral_upgrade_template",1)],chance=astral))
 write(D/"loot_table/chests"/(name+".json"),{"type":"minecraft:chest","pools":pools})
# Rebuild the old circular pillar temples as distinct, more detailed ruins.
# Maintain physical center lodestone and original declared bounding box.
for name in ("frozen_shrine","sunken_sanctuary","astral_observatory","temple_of_the_seven_seas"):
 p=D/"structure"/(name+".nbt");n=nbtlib.load(p,gzipped=True);w,h,d=map(int,n["size"]);m=w//2;zmid=d//2
 palette=List[Compound]([]);blocks={};rng=random.Random(name)
 underwater=name in ("sunken_sanctuary","temple_of_the_seven_seas")
 def put(x,y,z,id,props=None,chest=False):
  if not(0<=x<w and 0<=y<h and 0<=z<d):return
  state=Compound({"Name":String(id if ":" in id else "minecraft:"+id)})
  if props:state["Properties"]=Compound({k:String(v) for k,v in props.items()})
  if state not in palette:palette.append(state)
  b=Compound({"pos":List[Int]([x,y,z]),"state":Int(palette.index(state))})
  if chest:b["nbt"]=Compound({"id":String("minecraft:chest"),"LootTable":String("fishingfrontier:chests/"+name)})
  blocks[x,y,z]=b
 def stair(x,y,z,material,facing,half="bottom"):
  put(x,y,z,material,{"facing":facing,"half":half,"shape":"straight","waterlogged":str(underwater).lower()})
 def slab(x,y,z,material,half="bottom"):
  put(x,y,z,material,{"type":half,"waterlogged":str(underwater).lower()})
 def pillar(x,z,height,main,trim,cap):
  for xx in range(x-1,x+2):
   for zz in range(z-1,z+2):put(xx,2,zz,trim)
  for y in range(3,height):put(x,y,z,main if y%3 else trim)
  for xx in range(x-1,x+2):
   for zz in range(z-1,z+2):put(xx,height,zz,cap)
  put(x,height+1,z,trim)
 if name=="frozen_shrine":
  floor,trim,main,cap,light,stairs,slabs="stone_bricks","chiseled_stone_bricks","packed_ice","polished_andesite","sea_lantern","stone_brick_stairs","stone_brick_slab"
 elif name=="astral_observatory":
  floor,trim,main,cap,light,stairs,slabs="end_stone_bricks","purpur_block","purpur_pillar","purpur_block","end_rod","purpur_stairs","purpur_slab"
 else:
  floor,trim,main,cap,light,stairs,slabs="prismarine_bricks","dark_prismarine","prismarine","dark_prismarine","sea_lantern","prismarine_brick_stairs","prismarine_brick_slab"
 radius=m-2
 # Broken stone base, raised geometric walkways and perimeter.
 for x in range(1,w-1):
  for z in range(1,d-1):
   dx=x-m;dz=z-zmid;r=math.hypot(dx,dz)
   if r>radius:continue
   put(x,0,z,trim)
   put(x,1,z,trim if abs(r-(radius-2))<.8 or abs(dx)<=1 or abs(dz)<=1 else floor)
   # Explicitly clear traversable interiors.
   for y in range(2,7):put(x,y,z,"water" if underwater else "air")
   if r>radius-1.6 and abs(dx)>2 and abs(dz)>2:
    put(x,2,z,trim);slab(x,3,z,slabs)
   if name=="frozen_shrine" and r>4 and (x+z)%8==0:put(x,2,z,"snow",{"layers":"1"})
 # Eight architecturally framed columns rather than isolated thin poles.
 points=[]
 for k in range(8):
  a=k*math.pi/4;x=round(m+(radius-4)*math.cos(a));z=round(zmid+(radius-4)*math.sin(a))
  height=8+(k%2)
  if name=="frozen_shrine" and k in (1,5):height=5
  pillar(x,z,height,main,trim,cap);points.append((x,z,height))
  if light=="end_rod":put(x,height+2,z,light,{"facing":"up"})
  else:put(x,height+1,z,light)
  for xx,zz,facing in [(x-1,z,"east"),(x+1,z,"west"),(x,z-1,"south"),(x,z+1,"north")]:
   stair(xx,3,zz,stairs,facing,"top")
 # Four entrances with low stair approaches and double pillars.
 for dx,dz,facing in [(1,0,"west"),(-1,0,"east"),(0,1,"north"),(0,-1,"south")]:
  for k in (-1,0,1):
   x=m+dx*radius+(k if dx==0 else 0);z=zmid+dz*radius+(k if dz==0 else 0)
   stair(x,1,z,stairs,facing)
 # Central roofed sanctum with low walls, open doors and deliberate details.
 for x in range(m-4,m+5):
  for z in range(zmid-4,zmid+5):
   if abs(x-m)==4 or abs(z-zmid)==4:
    if (abs(x-m)==4 and abs(z-zmid)<=1) or (abs(z-zmid)==4 and abs(x-m)<=1):continue
    put(x,2,z,trim);slab(x,3,z,slabs)
 for x in (m-3,m+3):
  for z in (zmid-3,zmid+3):pillar(x,z,7,main,trim,cap)
 for x in range(m-4,m+5):
  for z in range(zmid-4,zmid+5):
   if abs(x-m)==4 or abs(z-zmid)==4:slab(x,8,z,slabs,"top")
   elif abs(x-m)<=2 and abs(z-zmid)<=2:put(x,9,z,cap)
 for x in range(m-3,m+4):
  for z in (zmid-3,zmid+3):put(x,7,z,trim)
 for z in range(zmid-2,zmid+3):
  for x in (m-3,m+3):put(x,7,z,trim)
 # Distinct silhouettes: ice spikes, astral rings, underwater arches.
 if name=="frozen_shrine":
  for x,z,height in points:
   for y in range(height+2,min(h,height+5)):put(x,y,z,"packed_ice")
   for xx,zz in ((x+1,z),(x,z+1)):put(xx,3,zz,"blue_ice")
  for x,z in [(m-5,zmid+2),(m+5,zmid-2)]:
   for k in range(3):put(x+k,2,z,"mossy_stone_bricks")
 elif name=="astral_observatory":
  for k in range(72):
   a=k*math.pi/36
   x=m+round(7*math.cos(a));y=7+round(5*math.sin(a))
   put(x,y,zmid,"purpur_block")
  put(m,10,zmid,"amethyst_block");put(m,11,zmid,"end_rod",{"facing":"up"})
 else:
  for x in (m-5,m+5):
   for z in range(zmid-4,zmid+5):
    put(x,6,z,trim)
  for z in (zmid-5,zmid+5):
   for x in range(m-4,m+5):put(x,6,z,trim)
  for k in range(4):
   a=k*math.pi/2;x=round(m+(radius-3)*math.cos(a));z=round(zmid+(radius-3)*math.sin(a))
   put(x,2,z,light)
 # Actual chest destinations remain near a clear central chamber.
 for x in (m-2,m+2):
  put(x,2,zmid+2,"chest",{"facing":"north","type":"single","waterlogged":str(underwater).lower()},True)
 put(m,0,zmid,"lodestone")
 put(m,1,zmid,trim)
 for y in (2,3):put(m,y,zmid,"water" if underwater else "air")
 for pos in [(0,0,0),(w-1,0,d-1),(0,h-1,0),(w-1,h-1,d-1)]:
  if pos not in blocks:put(*pos,"air")
 n["palette"]=palette;n["blocks"]=List[Compound](list(blocks.values()));n["entities"]=List[Compound]([])
 n.save(p,gzipped=True)
 print("Redesigned",name,len(blocks),"blocks; marker preserved.")
# Do not fill the boss arena chests or buff boss drops in this exploration update.
for root in (F,B):
 p=root/"build.gradle";p.write_text(p.read_text().replace("version = '1.1.2'","version = '1.1.3'"))
 p=root/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(p.read_text().replace('version="1.1.2"','version="1.1.3"'))
print("Wider worldgen spacing, improved exploration loot, redesigned four ruins.")
