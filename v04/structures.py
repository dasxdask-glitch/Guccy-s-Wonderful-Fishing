"""Generate original structure templates and native Minecraft jigsaw worldgen data."""
from pathlib import Path
import gzip,struct,json,math,random
RES=Path("FishingFrontier-Expanded-source/src/main/resources/data/fishingfrontier")
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2))
def S(s):
    v=s.encode();return struct.pack(">H",len(v))+v
def I(i):return struct.pack(">i",i)
def tag(t,n,v):return bytes([t])+S(n)+v
def comp(*tags):return b"".join(tags)+b"\0"
def lst(t,seq):return bytes([t])+I(len(seq))+b"".join(seq)
class Build:
    def __init__(self,w,h,d):self.size=(w,h,d);self.blocks={}
    def set(self,x,y,z,id,props=None,loot=None):
        if 0<=x<self.size[0] and 0<=y<self.size[1] and 0<=z<self.size[2]:
            self.blocks[x,y,z]=(id,tuple(sorted((props or {}).items())),loot)
    def fill(self,x,y,z,X,Y,Z,id):
        for a in range(x,X+1):
            for b in range(y,Y+1):
                for c in range(z,Z+1):self.set(a,b,c,id)
    def chest(self,x,y,z,loot):self.set(x,y,z,"minecraft:chest",{"facing":"south","type":"single","waterlogged":"false"},loot)
    def save(self,name):
        palette=list(dict.fromkeys((id,props) for id,props,loot in self.blocks.values()))
        entries=[]
        for id,props in palette:
            p=[tag(8,"Name",S(id))]
            if props:p.append(tag(10,"Properties",comp(*(tag(8,k,S(v)) for k,v in props))))
            entries.append(comp(*p))
        bs=[]
        for pos,(id,props,loot) in sorted(self.blocks.items(),key=lambda v:(v[0][1],v[0][0],v[0][2])):
            p=[tag(9,"pos",lst(3,[I(i) for i in pos])),tag(3,"state",I(palette.index((id,props))))]
            if loot:p.append(tag(10,"nbt",comp(tag(8,"id",S("minecraft:chest")),tag(8,"LootTable",S("fishingfrontier:chests/"+loot)))))
            bs.append(comp(*p))
        data=tag(10,"",comp(tag(3,"DataVersion",I(3955)),tag(9,"size",lst(3,[I(i) for i in self.size])),tag(9,"palette",lst(10,entries)),tag(9,"blocks",lst(10,bs)),tag(9,"entities",lst(10,[]))))
        p=RES/"structure"/(name+".nbt");p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(gzip.compress(data,mtime=0))
def cabin(name,outpost):
    b=Build(19 if outpost else 13,12,17);w,_,d=b.size
    b.fill(1,0,1,w-2,0,d-2,"minecraft:cobblestone")
    b.fill(1,1,1,w-2,1,d-2,"minecraft:spruce_planks")
    # Open fishing pier at front, lodge at back.
    x0=3;x1=w-4;z0=5;z1=d-4
    for x in (x0,x1):
        for z in (z0,z1):b.fill(x,2,z,x,6,z,"minecraft:stripped_spruce_log")
    for x in range(x0+1,x1):
        for y in range(2,6):
            if (x==w//2 and y<=3):continue
            for z in (z0,z1):
                if z==z0 and x==w//2:continue
                b.set(x,y,z,"minecraft:glass" if y==4 and x%3==0 else "minecraft:spruce_planks")
    for z in range(z0+1,z1):
        for y in range(2,6):
            for x in (x0,x1):b.set(x,y,z,"minecraft:glass" if y==4 and z%3==0 else "minecraft:spruce_planks")
    for k in range((x1-x0)//2+2):
        for z in range(z0-1,z1+2):
            for x in (x0-1+k,x1+1-k):b.set(x,6+k,z,"minecraft:dark_oak_planks")
    for x in (2,w-3):
        for z in (2,4):b.fill(x,2,z,x,3,z,"minecraft:spruce_fence")
    b.set(x0+1,2,z1-1,"minecraft:crafting_table")
    b.set(x1-1,2,z1-1,"fishingfrontier:fish_processor")
    if outpost:b.set(x0+1,2,z0+1,"fishingfrontier:fish_market");b.set(x1-1,2,z0+1,"fishingfrontier:fishing_quest_board")
    b.chest(w//2,2,z1-1,name);b.set(w//2,6,z0,"minecraft:lantern")
    b.save(name)
def temple(name,material,trim,light,size,underwater=False,ice=False,astral=False):
    n=size;mid=n//2;b=Build(n,15,n)
    for x in range(n):
        for z in range(n):
            dist=math.hypot(x-mid,z-mid)
            if dist<=mid-.2:
                b.set(x,0,z,material);b.set(x,1,z,trim if (x+z)%6==0 or abs(dist-mid+2)<.8 else material)
    for k in range(8):
        a=k*math.pi/4;x=round(mid+math.cos(a)*(mid-3));z=round(mid+math.sin(a)*(mid-3))
        b.fill(x-1,2,z-1,x+1,2,z+1,trim);b.fill(x,3,z,x,8,z,material);b.set(x,9,z,light);b.set(x,10,z,trim)
        if ice:b.set(x,11,z,"minecraft:packed_ice");b.set(x,12,z,"minecraft:blue_ice")
        if astral:b.fill(x,11,z,x,13,z,"minecraft:purpur_pillar")
    for x in range(mid-3,mid+4):
        for z in range(mid-3,mid+4):
            if abs(x-mid)==3 or abs(z-mid)==3:b.set(x,2,z,trim)
    b.set(mid,2,mid,"fishingfrontier:relic_altar")
    b.chest(mid-2,2,mid+2,name);b.chest(mid+2,2,mid+2,name)
    for a in range(0,360,10):
        x=round(mid+math.cos(math.radians(a))*(mid-4));z=round(mid+math.sin(math.radians(a))*(mid-4))
        if a%30==0:b.set(x,7,z,light)
        else:b.set(x,7,z,trim)
    if underwater:
        for x,z in [(mid-4,mid-4),(mid+4,mid+4),(mid-4,mid+4),(mid+4,mid-4)]:
            b.set(x,2,z,"minecraft:sea_lantern")
    b.save(name)
cabin("fishing_outpost",True);cabin("abandoned_cabin",False)
temple("sunken_sanctuary","minecraft:prismarine_bricks","minecraft:dark_prismarine","minecraft:sea_lantern",23,True)
temple("frozen_shrine","minecraft:packed_ice","minecraft:stone_bricks","minecraft:sea_lantern",25,ice=True)
temple("astral_observatory","minecraft:end_stone_bricks","minecraft:purpur_block","minecraft:end_rod",25,astral=True)
temple("temple_of_the_seven_seas","minecraft:dark_prismarine","minecraft:prismarine_bricks","minecraft:sea_lantern",35,True)
defs={
"fishing_outpost":(["river","beach","stony_shore"],28,9,"WORLD_SURFACE_WG",["fish_scales","earthworm","iron_hook","mossy_idol"]),
"abandoned_cabin":(["swamp","forest","taiga","birch_forest"],32,10,"WORLD_SURFACE_WG",["golden_scale","glow_worm","cursed_anchor","fish_scales"]),
"sunken_sanctuary":(["deep_ocean","deep_cold_ocean","deep_lukewarm_ocean"],36,12,"OCEAN_FLOOR_WG",["abyssal_pearl","abyssal_sigil","golden_scale","fish_scales"]),
"frozen_shrine":(["snowy_plains","snowy_taiga","ice_spikes","frozen_river"],36,12,"WORLD_SURFACE_WG",["frozen_crystal","frozen_relic","fish_scales","golden_scale"]),
"astral_observatory":(["end_highlands","end_midlands"],36,12,"WORLD_SURFACE_WG",["celestial_fragment","astral_pearl","golden_scale","void_bait"]),
"temple_of_the_seven_seas":(["deep_ocean","deep_frozen_ocean"],64,20,"OCEAN_FLOOR_WG",["abyssal_pearl","celestial_fragment","golden_scale","abyssal_crate"])}
for salt,(name,(biomes,spacing,separation,height,loot)) in enumerate(defs.items(),950041):
    write(RES/"tags/worldgen/biome/has_structure"/(name+".json"),{"replace":False,"values":["minecraft:"+b for b in biomes]})
    write(RES/"worldgen/template_pool"/(name+".json"),{"fallback":"minecraft:empty","elements":[{"weight":1,"element":{"element_type":"minecraft:single_pool_element","location":"fishingfrontier:"+name,"processors":"minecraft:empty","projection":"rigid"}}]})
    write(RES/"worldgen/structure"/(name+".json"),{"type":"minecraft:jigsaw","biomes":"#fishingfrontier:has_structure/"+name,"step":"surface_structures","spawn_overrides":{},"terrain_adaptation":"none","start_pool":"fishingfrontier:"+name,"size":0,"start_height":{"absolute":0},"project_start_to_heightmap":height,"max_distance_from_center":80,"use_expansion_hack":False})
    write(RES/"worldgen/structure_set"/(name+".json"),{"structures":[{"structure":"fishingfrontier:"+name,"weight":1}],"placement":{"type":"minecraft:random_spread","spacing":spacing,"separation":separation,"salt":salt}})
    entries=[{"type":"minecraft:item","name":"fishingfrontier:"+id,"weight":1 if id.endswith(("idol","anchor","relic","sigil","pearl")) else 3,"functions":[{"function":"minecraft:set_count","count":{"type":"minecraft:uniform","min":1,"max":2}}]} for id in loot]
    entries.append({"type":"minecraft:item","name":"minecraft:iron_ingot","weight":3,"functions":[{"function":"minecraft:set_count","count":{"type":"minecraft:uniform","min":1,"max":4}}]})
    write(RES/"loot_table/chests"/(name+".json"),{"type":"minecraft:chest","pools":[{"rolls":4,"entries":entries}]})
print("Wrote six native jigsaw structures, biome tags, placement and chest loot.")
