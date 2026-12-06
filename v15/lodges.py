from pathlib import Path
import json,nbtlib
from nbtlib import Compound,List,Int,String
F=Path("FishingFrontier-Expanded-source")
D=F/"src/main/resources/data/fishingfrontier"
# Rebuild the two cabins in their original footprints. Keep center marker
# and full-size bounding box so the verified locator still works.
for name in ("fishing_outpost","abandoned_cabin"):
 p=D/"structure"/(name+".nbt");old=nbtlib.load(p,gzipped=True)
 w,h,d=map(int,old["size"]);m=w//2;zmid=d//2
 outpost=name=="fishing_outpost"
 palette=List[Compound]([]);blocks={}
 def put(x,y,z,id,props=None,loot=None):
  assert 0<=x<w and 0<=y<h and 0<=z<d,(name,x,y,z)
  st=Compound({"Name":String(id if ":" in id else "minecraft:"+id)})
  if props:st["Properties"]=Compound({k:String(v) for k,v in props.items()})
  if st not in palette:palette.append(st)
  b=Compound({"pos":List[Int]([x,y,z]),"state":Int(palette.index(st))})
  if loot:b["nbt"]=Compound({"id":String("minecraft:chest"),"LootTable":String("fishingfrontier:chests/"+loot)})
  blocks[x,y,z]=b
 def fill(x,y,z,X,Y,Z,id,props=None):
  for xx in range(x,X+1):
   for yy in range(y,Y+1):
    for zz in range(z,Z+1):put(xx,yy,zz,id,props)
 def stair(x,y,z,id,facing,half="bottom"):
  put(x,y,z,id,{"facing":facing,"half":half,"shape":"straight","waterlogged":"false"})
 def slab(x,y,z,id,half="bottom"):
  put(x,y,z,id,{"type":half,"waterlogged":"false"})
 def log(x,y,z,id="stripped_spruce_log",axis="y"):put(x,y,z,id,{"axis":axis})
 def lantern(x,y,z,hanging=False):put(x,y,z,"lantern",{"hanging":str(hanging).lower(),"waterlogged":"false"})
 # Compact 9-wide, 7-deep house; the outpost has a side porch and a dock.
 x0,x1=m-4,m+4;z0,z1=6,12
 # Low foundation with stepped entry and stone plinth.
 fill(x0,0,z0,x1,0,z1,"cobblestone")
 fill(x0,1,z0,x1,1,z1,"spruce_planks")
 for x in range(x0,x1+1):
  for z in (z0,z1):
   put(x,0,z,"mossy_cobblestone" if (x+z)%4==0 else "stone_bricks")
 for z in range(z0+1,z1):
  for x in (x0,x1):put(x,0,z,"stone_bricks")
 # Explicitly clear enclosed space, windows and roof volume.
 fill(x0,2,z0,x1,8,z1,"air")
 # Timber frame and contrasting plaster infill.
 wall="stripped_birch_log" if outpost else "spruce_planks"
 for z in (z0,z1):
  for x in range(x0,x1+1):
   for y in range(2,5):
    if x in (x0,x1,m):log(x,y,z)
    else:put(x,y,z,wall,{"axis":"y"} if outpost else None)
 for x in (x0,x1):
  for z in range(z0+1,z1):
   for y in range(2,5):
    if z==zmid:log(x,y,z)
    else:put(x,y,z,wall,{"axis":"y"} if outpost else None)
 # Horizontal beams, not a towering blank gable.
 for x in range(x0,x1+1):
  for z in (z0,z1):log(x,5,z,axis="x")
 for z in range(z0+1,z1):
  for x in (x0,x1):log(x,5,z,axis="z")
 # Two-block windows, shutters and sills.
 for x in (m-2,m+2):
  for z in (z0,z1):
   for y in (3,4):put(x,y,z,"glass_pane")
   slab(x,2,z-1 if z==z0 else z+1,"spruce_slab","top")
 for x in (x0,x1):
  for z in (z0+2,z1-2):
   for y in (3,4):put(x,y,z,"glass_pane")
   xx=x-1 if x==x0 else x+1
   slab(xx,2,z,"spruce_slab","top")
 # Real front door and small entrance stairs.
 for y,half in [(2,"lower"),(3,"upper")]:
  put(m,y,z0,"spruce_door",{"facing":"north","half":half,"hinge":"left","open":"false","powered":"false"})
 for x in range(m-1,m+2):stair(x,0,z0-2,"cobblestone_stairs","south")
 fill(m-2,1,z0-1,m+2,1,z0-1,"spruce_planks")
 # Steep, compact stair roof with gabled ends and a slab ridge.
 for z in range(z0-1,z1+2):
  for x in range(x0-1,x1+2):
   distance=abs(x-m)
   if distance==0:slab(x,10,z,"dark_oak_slab")
   else:
    y=10-distance
    stair(x,y,z,"dark_oak_stairs","east" if x<m else "west")
    if z in (z0-1,z1+1):stair(x,y,z,"spruce_stairs","east" if x<m else "west")
  for x in range(x0,x1+1):
   if z in (z0,z1):
    for y in range(6,10-abs(x-m)):
     if x==m:log(x,y,z)
     elif y==7 and abs(x-m)==1:put(x,y,z,"glass_pane")
     else:put(x,y,z,"spruce_planks")
 # Furnished room: usable stations, chest, bed and shelves.
 put(x0+1,2,z1-1,"fishingfrontier:fishermans_workbench")
 put(x1-1,2,z1-1,"fishingfrontier:fish_processor")
 put(m,2,z1-1,"chest",{"facing":"north","type":"single","waterlogged":"false"},loot=name)
 put(x0+1,2,z0+1,"barrel",{"facing":"up","open":"false"})
 put(x1-1,2,z0+1,"fishingfrontier:fish_market" if outpost else "crafting_table")
 put(x0+1,2,zmid,"blue_bed",{"facing":"south","part":"foot","occupied":"false"})
 put(x0+1,2,zmid+1,"blue_bed",{"facing":"south","part":"head","occupied":"false"})
 slab(x1-1,3,zmid,"spruce_slab","top")
 put(x1-1,2,zmid,"bookshelf")
 log(m,5,zmid,axis="x");lantern(m,4,zmid,True)
 # Chimney with masonry cap and no campfire smoke overload.
 for y in range(2,11):put(x1-1,y,z1,"stone_bricks")
 put(x1-1,11,z1,"stone_brick_wall")
 # Narrow dock and fishing platform, not the old giant square plinth.
 for z in range(1,z0-1):
  for x in range(m-1,m+2):put(x,1,z,"spruce_planks")
 for x in range(m-2,m+3):
  for z in range(1,3):put(x,1,z,"spruce_planks")
 for x in (m-2,m+2):
  for z in (1,2):
   log(x,0,z);put(x,2,z,"spruce_fence")
 for x in (m-2,m+2):
  log(x,0,4);put(x,1,4,"spruce_planks");put(x,2,4,"spruce_fence");lantern(x,3,4)
 # Small covered market porch, supported by visible beams.
 if outpost:
  for x in range(x1+1,x1+4):
   for z in range(7,12):
    put(x,1,z,"spruce_planks")
    stair(x,5 if x==x1+1 else 4,z,"spruce_stairs","west")
  for z in (7,11):
   for y in range(0,4):log(x1+3,y,z)
  put(x1+2,2,9,"fishingfrontier:fishing_quest_board")
  put(x1+2,2,10,"barrel",{"facing":"up","open":"false"})
  lantern(x1+3,3,8)
 else:
  put(x0-1,1,z0,"mossy_cobblestone")
  put(x1+1,1,z1,"mossy_cobblestone")
  put(x1+1,2,z1,"spruce_fence")
 # Physical center marker must remain directly beneath the locator destination.
 put(m,0,zmid,"lodestone")
 put(m,1,zmid,"spruce_planks")
 put(m,2,zmid,"air");put(m,3,zmid,"air")
 # Maintain the original declared template dimensions without giant platforms.
 # The corner air markers preserve the bounding box.
 for pos in [(0,0,0),(w-1,0,d-1),(0,h-1,0),(w-1,h-1,d-1)]:
  if pos not in blocks:put(*pos,"air")
 old["palette"]=palette;old["blocks"]=List[Compound](list(blocks.values()))
 old["entities"]=List[Compound]([])
 old.save(p,gzipped=True)
 print("Rebuilt",name,len(blocks),"blocks; framed walls, stair roof, chimney, dock, working stations and verified center marker.")
 # Surface placement now follows the terrain at the foundation.
 p2=D/"worldgen/structure"/(name+".json");js=json.loads(p2.read_text())
 js["terrain_adaptation"]="beard_thin"
 # The beard adaptation expands the aggregate bounding box, which would
 # invalidate the current center-marker locator. Keep rigid placement instead.
 js["terrain_adaptation"]="none"
 p2.write_text(json.dumps(js,indent=2))
# Update only Fishing Frontier's version: boss content is unchanged.
p=F/"build.gradle";p.write_text(p.read_text().replace("version = '1.1.1'","version = '1.1.2'"))
p=F/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(p.read_text().replace('version="1.1.1"','version="1.1.2"'))
