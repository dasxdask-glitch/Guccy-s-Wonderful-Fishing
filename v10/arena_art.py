from pathlib import Path
import math,json,nbtlib
from nbtlib import Compound,List,Int,String
ROOT=Path("FishingFrontier-Expanded-source")
RES=ROOT/"src/main/resources/data/fishingfrontier"
IDS=["river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne"]
REPLACE={"gold_block":"yellow_terracotta","iron_block":"polished_andesite","iron_bars":"nether_brick_fence","diamond_block":"cyan_terracotta","emerald_block":"green_terracotta","netherite_block":"polished_blackstone","lapis_block":"blue_terracotta","raw_iron_block":"tuff","raw_gold_block":"yellow_terracotta","raw_copper_block":"orange_terracotta","copper_block":"orange_terracotta","waxed_cut_copper":"orange_terracotta","cut_copper":"orange_terracotta","lightning_rod":"sandstone_wall","chest":"air","trapped_chest":"air","barrel":"air","ender_chest":"air","sea_lantern":"ochre_froglight","blue_ice":"packed_ice"}
for i,id in enumerate(IDS):
 p=RES/"structure"/(id+".nbt");n=nbtlib.load(p,gzipped=True)
 size=[int(v) for v in n["size"]];m=size[0]//2;z0=size[2]//2;rad=min(m,z0)-1
 palette=n["palette"]
 for st in palette:
  name=str(st["Name"]).removeprefix("minecraft:")
  if name in REPLACE or name.endswith("_ore"):
   st["Name"]=String("minecraft:"+REPLACE.get(name,"stone"));st.pop("Properties",None)
 blocks={}
 for b in n["blocks"]:
  pos=tuple(int(v) for v in b["pos"])
  if str(palette[int(b["state"])]["Name"])=="minecraft:air":b.pop("nbt",None)
  blocks[pos]=b
 def setb(x,y,z,name):
  if not(0<=x<size[0] and 0<=y<size[1] and 0<=z<size[2]):return
  state=Compound({"Name":String("minecraft:"+name)})
  if state not in palette:palette.append(state)
  blocks[x,y,z]=Compound({"pos":List[Int]([x,y,z]),"state":Int(palette.index(state))})
 def floor(x,z,name):setb(m+x,1,z0+z,name)
 # Separate floor motifs and structural silhouettes, with clear central combat space.
 for x in range(-rad+2,rad-1):
  for z in range(-rad+2,rad-1):
   d=math.hypot(x,z)
   if d>rad-2 or d<2:continue
   if i==0:
    if abs(x)<=1 or abs(z)<=1:floor(x,z,"mossy_stone_bricks")
    elif (x*x+z*z)%13<2:floor(x,z,"mossy_cobblestone")
   elif i==1:
    if abs(z)<=1 or abs(x) in (5,6):floor(x,z,"stripped_dark_oak_log")
    elif z%6==0:floor(x,z,"spruce_planks")
   elif i==2:
    if abs(x)==abs(z) or (abs(x)%6==0 and abs(z)%6==0):floor(x,z,"snow_block")
   elif i==3:
    if x%5==0 or z%5==0:floor(x,z,"dark_prismarine")
   elif i==4:
    if (abs(x) in (5,6) or abs(z) in (5,6)) and max(abs(x),abs(z))>5:floor(x,z,"red_terracotta")
   elif i==5:
    if abs(d-6)<.7 or abs(d-12)<.7:floor(x,z,"purpur_block")
    elif (x+2*z)%17==0:floor(x,z,"blackstone")
   elif i==6:
    a=math.atan2(z,x);q=round(a/(math.pi/6))
    if abs(d-10)<.7 or (d>9 and abs(a-q*math.pi/6)<.055):floor(x,z,"orange_terracotta")
   elif i==7:
    if abs(d-7)<.7 or abs(d-13)<.7 or abs(d-19)<.7:floor(x,z,"yellow_terracotta")
    elif abs(x)==abs(z):floor(x,z,"prismarine_bricks")
 # Arena-specific center designs surround, but don't replace, the altar/marker.
 accents=["mossy_stone_bricks","dark_oak_planks","packed_ice","dark_prismarine","polished_blackstone","purpur_block","cut_sandstone","prismarine_bricks"]
 for x,z in [(2,0),(-2,0),(0,2),(0,-2)]:
  floor(x,z,accents[i])
  setb(m+x,2,z0+z,"air" if i not in (3,7) else "water")
 n["blocks"]=List[Compound](list(blocks.values()))
 n.save(p,gzipped=True)
 loot=RES/"loot_table/chests"/(id+".json")
 if loot.exists():loot.write_text(json.dumps({"type":"minecraft:chest","pools":[]}))
 print("Arena palette and floor redesigned:",id)
