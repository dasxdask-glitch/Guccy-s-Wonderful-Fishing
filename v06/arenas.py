from pathlib import Path
import math,json,struct
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources/data/fishingfrontier"
# Reuse only the NBT serialization helpers, not the old generation pass.
exec(Path("v04/structures.py").read_text().split('def cabin(name,outpost):')[0])
# ID, biome tag, floor, trim, accent, light, size, spacing, height mode, entity ID, health.
ARENAS=[
("river_guardian_grove",["river","plains","meadow"],"mossy_stone_bricks","mossy_cobblestone","moss_block","sea_lantern",31,24,"surface","river_guardian",120),
("phantom_shipyard",["swamp","mangrove_swamp"],"dark_oak_planks","stripped_dark_oak_log","dark_prismarine","soul_lantern",35,28,"surface","sunken_captain",180),
("frostjaw_glacier",["snowy_plains","snowy_taiga","ice_spikes","frozen_river","snowy_slopes"],"packed_ice","stone_bricks","blue_ice","sea_lantern",35,28,"surface","frostjaw",250),
("drowned_king_palace",["deep_ocean","deep_cold_ocean","deep_lukewarm_ocean","deep_frozen_ocean"],"prismarine_bricks","dark_prismarine","tube_coral_block","sea_lantern",37,30,"ocean","drowned_king",400),
("magma_forge",["nether_wastes","basalt_deltas","crimson_forest"],"polished_blackstone_bricks","polished_basalt","magma_block","shroomlight",35,28,"nether","magma_colossus",500),
("void_angler_vault",["end_highlands","end_midlands"],"end_stone_bricks","purpur_block","obsidian","end_rod",39,28,"surface","void_angler",750),
("timekeeper_citadel",["desert","badlands","wooded_badlands"],"cut_sandstone","smooth_sandstone","waxed_cut_copper","ochre_froglight",35,30,"surface","timekeeper",1000),
("leviathan_throne",["deep_ocean","deep_cold_ocean","deep_frozen_ocean","deep_lukewarm_ocean"],"dark_prismarine","prismarine_bricks","gold_block","sea_lantern",49,44,"ocean","primordial_leviathan",1000),
]
# Add the boss directly to the structure NBT, not as a summonable altar.
def save_arena(b,name,boss,hp):
    original=Build.save
    # Serialize through the existing helper, then replace the exact empty root entity list.
    original(b,name)
    import gzip
    p=RES/"structure"/(name+".nbt")
    data=gzip.decompress(p.read_bytes())
    mid=b.size[0]//2
    pos=(mid+.5,3.0,mid+.5)
    nbt=comp(tag(8,"id",S("fishingfrontier:"+boss)),tag(1,"PersistenceRequired",b"\1"),tag(1,"NoGravity",b"\1"),tag(5,"Health",struct.pack(">f",hp)),tag(9,"Tags",lst(8,[S("ff_arena")])))
    e=comp(tag(9,"pos",lst(6,[struct.pack(">d",x) for x in pos])),tag(9,"blockPos",lst(3,[I(mid),I(3),I(mid)])),tag(10,"nbt",nbt))
    old=tag(9,"entities",lst(10,[]))
    assert data.count(old)==1
    data=data.replace(old,tag(9,"entities",lst(10,[e])),1)
    p.write_bytes(gzip.compress(data,mtime=0))
def block(s):return "minecraft:"+s
def arena(i,row):
    name,biomes,floor,trim,accent,light,n,spacing,mode,boss,hp=row
    f,t,a,l=map(block,(floor,trim,accent,light))
    m=n//2;radius=m-1;h=19 if i==7 else 17;b=Build(n,h,n)
    # A clear flat fighting floor, explicit water/air interior, and raised outer walls.
    clear="minecraft:water" if mode=="ocean" else "minecraft:air"
    for x in range(n):
        for z in range(n):
            dx=x-m;dz=z-m;d=math.hypot(dx,dz)
            if d>radius:continue
            b.set(x,0,z,t)
            b.set(x,1,z,t if abs(d-radius+2)<1 or abs(d-6)<.7 or (dx==0 or dz==0) else f)
            for y in range(2,h-2 if mode=="nether" else 10):b.set(x,y,z,clear)
            # Four entrances remain open; battlements don't block the combat area.
            if radius-1.6<d<=radius and not (abs(dx)<=2 or abs(dz)<=2):
                for y in range(2,5 if i not in (1,4,7) else 7):b.set(x,y,z,t if y%3 else f)
                if (x+z)%4==0:b.set(x,5 if i not in (1,4,7) else 7,z,a)
    # Distinct large architectural silhouettes.
    for k in range(8):
        ang=k*math.pi/4;x=round(m+math.cos(ang)*(radius-4));z=round(m+math.sin(ang)*(radius-4))
        b.fill(x-1,2,z-1,x+1,2,z+1,t)
        height=8+(k%2)*2+(3 if i==7 else 0)
        b.fill(x,3,z,x,height,z,f);b.fill(x-1,height,z-1,x+1,height,z+1,t);b.set(x,height+1,z,l)
        if i==0:
            b.fill(x,3,z,x,7,z,"minecraft:stripped_oak_log")
            for dx in range(-2,3):
                for dz in range(-2,3):
                    if abs(dx)+abs(dz)<=3:b.set(x+dx,8,z+dz,"minecraft:oak_leaves",{"persistent":"true"})
        elif i==1:
            b.fill(x,3,z,x,12,z,"minecraft:stripped_dark_oak_log")
            for v in range(-3,4):b.set(x+v,11,z,"minecraft:dark_oak_planks")
            for v in range(-2,3):b.set(x+v,10,z,"minecraft:gray_wool")
        elif i==2:
            for y in range(4,13):b.set(x+1,y,z,"minecraft:blue_ice" if y>8 else "minecraft:packed_ice")
        elif i==3:
            b.fill(x-1,6,z-1,x+1,8,z+1,"minecraft:dark_prismarine")
            b.set(x,9,z,l)
        elif i==4:
            b.fill(x-1,3,z-1,x+1,6,z+1,"minecraft:polished_blackstone_bricks")
            b.set(x,7,z,"minecraft:shroomlight");b.set(x,8,z,"minecraft:iron_bars")
        elif i==5:
            b.fill(x,3,z,x,12,z,"minecraft:purpur_pillar")
            for j in range(3):b.set(x+(j-1),13,z,"minecraft:obsidian")
            b.set(x,14,z,l)
        elif i==6:
            for j in range(-2,3):b.set(x+j,10,z,"minecraft:waxed_cut_copper")
            b.set(x,11,z,"minecraft:lightning_rod")
        elif i==7:
            b.fill(x-1,3,z-1,x+1,12,z+1,"minecraft:prismarine_bricks")
            b.fill(x-2,12,z-2,x+2,12,z+2,t);b.set(x,13,z,l);b.set(x,14,z,a)
    # Central inlaid emblem, no altar activation.
    for x in range(m-5,m+6):
        for z in range(m-5,m+6):
            dx=x-m;dz=z-m
            if abs(math.hypot(dx,dz)-4)<.65 or (dx==0 and abs(dz)<=3) or (dz==0 and abs(dx)<=3):b.set(x,1,z,a)
    for dx,dz in [(-radius+4,0),(radius-4,0)]:
        b.chest(m+dx,2,m+dz,name)
    # Nether arena is a cleared underground hall with a solid roof and entry corridors.
    if mode=="nether":
        for x in range(n):
            for z in range(n):
                if math.hypot(x-m,z-m)<=radius:
                    b.set(x,15,z,t);b.set(x,16,z,f)
        for k in range(4):
            ang=k*math.pi/2;dx=round(math.cos(ang));dz=round(math.sin(ang))
            for u in range(radius-2,m+1):
                for side in (-1,0,1):
                    for y in range(2,6):b.set(m+dx*u-dz*side,y,m+dz*u+dx*side,"minecraft:air")
    save_arena(b,name,boss,hp)
    write(RES/"tags/worldgen/biome/has_structure"/(name+".json"),{"replace":False,"values":[block(x) for x in biomes]})
    write(RES/"worldgen/template_pool"/(name+".json"),{"fallback":"minecraft:empty","elements":[{"weight":1,"element":{"element_type":"minecraft:single_pool_element","location":"fishingfrontier:"+name,"processors":"minecraft:empty","projection":"rigid"}}]})
    structure={"type":"minecraft:jigsaw","biomes":"#fishingfrontier:has_structure/"+name,"step":"underground_structures" if mode=="nether" else "surface_structures","spawn_overrides":{},"terrain_adaptation":"none","start_pool":"fishingfrontier:"+name,"size":0,"start_height":{"absolute":48 if mode=="nether" else 0},"max_distance_from_center":80,"use_expansion_hack":False}
    if mode!="nether":structure["project_start_to_heightmap"]="OCEAN_FLOOR_WG" if mode=="ocean" else "WORLD_SURFACE_WG"
    write(RES/"worldgen/structure"/(name+".json"),structure)
    write(RES/"worldgen/structure_set"/(name+".json"),{"structures":[{"structure":"fishingfrontier:"+name,"weight":1}],"placement":{"type":"minecraft:random_spread","spacing":spacing,"separation":spacing//3,"salt":1078031+i*739}})
    materials=["fish_scales","golden_scale","frozen_crystal","abyssal_pearl","molten_core","celestial_fragment","golden_scale","celestial_fragment"]
    entries=[{"type":"minecraft:item","name":"fishingfrontier:"+materials[i],"weight":3,"functions":[{"function":"minecraft:set_count","count":{"type":"minecraft:uniform","min":1,"max":3}}]},{"type":"minecraft:item","name":"minecraft:iron_ingot","weight":2},{"type":"minecraft:item","name":"minecraft:golden_apple","weight":1}]
    write(RES/"loot_table/chests"/(name+".json"),{"type":"minecraft:chest","pools":[{"rolls":3,"entries":entries}]})
for i,row in enumerate(ARENAS):arena(i,row)
print("Created eight distinct arena structures with persistent pre-placed boss entities.")
