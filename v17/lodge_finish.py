from pathlib import Path
import nbtlib
from nbtlib import Compound,List,Int,String
D=Path("FishingFrontier-Expanded-source/src/main/resources/data/fishingfrontier/structure")
for name in ("fishing_outpost","abandoned_cabin"):
 p=D/(name+".nbt");n=nbtlib.load(p,gzipped=True);w,h,d=map(int,n["size"]);m=w//2
 pal=n["palette"];blocks={tuple(map(int,b["pos"])):b for b in n["blocks"]}
 def put(x,y,z,id,props=None):
  assert 0<=x<w and 0<=y<h and 0<=z<d
  st=Compound({"Name":String("minecraft:"+id)})
  if props:st["Properties"]=Compound({k:String(v) for k,v in props.items()})
  if st not in pal:pal.append(st)
  blocks[x,y,z]=Compound({"pos":List[Int]([x,y,z]),"state":Int(pal.index(st))})
 # Larger two-wide windows, explicitly connected to the neighboring walls.
 for z in (6,12):
  for x in (m-3,m-2,m+2,m+3):
   for y in (3,4):put(x,y,z,"glass_pane",{"east":"true","west":"true","north":"false","south":"false","waterlogged":"false"})
 for x in (m-4,m+4):
  for z in (7,8,10,11):
   for y in (3,4):put(x,y,z,"glass_pane",{"north":"true","south":"true","east":"false","west":"false","waterlogged":"false"})
 for z in (6,12):
  for x in (m-1,m+1):
   if (x,7,z) in blocks and str(pal[int(blocks[x,7,z]["state"])]["Name"])=="minecraft:glass_pane":
    put(x,7,z,"glass_pane",{"east":"true","west":"true","north":"false","south":"false","waterlogged":"false"})
 # Porch: tie the slope into the main roof with a high inner edge and
 # low outer edge, no disconnected lip or floating stairs.
 if name=="fishing_outpost":
  x1=m+4
  for z in range(6,13):
   for x,y in [(x1+1,5),(x1+2,5),(x1+3,4),(x1+4,4)]:
    put(x,y,z,"dark_oak_stairs",{"facing":"west","half":"bottom","shape":"straight","waterlogged":"false"})
   put(x1+2,4,z,"spruce_slab",{"type":"top","waterlogged":"false"})
  for z in (7,11):
   for y in range(2,4):put(x1+3,y,z,"stripped_spruce_log",{"axis":"y"})
  for z in range(7,12):put(x1+3,3,z,"stripped_spruce_log",{"axis":"z"})
 n["blocks"]=List[Compound](list(blocks.values()));n.save(p,gzipped=True)
 print("Connected and enlarged lodge windows and repaired porch roof:",name)
