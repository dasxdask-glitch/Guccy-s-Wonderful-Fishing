from pathlib import Path
import math,re
s=Path("v06/arenas.py").read_text()
names=["river_guardian","sunken_captain","frostjaw","drowned_king","magma_colossus","void_angler","timekeeper","primordial_leviathan"]
for i,(old,new) in enumerate(zip([120,180,250,400,500,750,1000,1000],[80,110,150,210,260,320,380,520])):
    s=s.replace('"'+names[i]+'",'+str(old)+')','"'+names[i]+'",'+str(new)+')',1)
for name,new in zip(["river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne"],[37,43,43,45,43,47,45,59]):
    s=re.sub(r'(\("'+name+r'",[^\n]+?)(\d+)(,\d+,"(?:surface|ocean|nether)")',lambda m:m[1]+str(new)+m[3],s,count=1)
s=s.replace('h=19 if i==7 else 17','h=29 if i==7 else 25')
detail=r'''
    def B(x,y,z,id):b.set(x,y,z,block(id))
    def F(x,y,z,X,Y,Z,id):b.fill(x,y,z,X,Y,Z,block(id))
    for x in range(n):
        for z in range(n):
            d=math.hypot(x-m,z-m)
            if radius-4<d<radius-2 and (x+z)%2==0:B(x,1,z,accent)
            if abs(d-(radius-7))<.55 and (x+z)%3==0:B(x,1,z,light)
    for k in range(4):
        dx,dz=[(1,0),(0,1),(-1,0),(0,-1)][k];px,pz=-dz,dx
        def at(u,v,y,id):B(m+dx*u+px*v,y,m+dz*u+pz*v,id)
        for side in (-1,1):
            for y in range(2,11):
                for v in (side*3,side*4):at(radius-2,v,y,trim if y in (2,3,9,10) else floor)
            for y in (4,8):at(radius-3,side*3,y,light)
        for v in range(-4,5):
            for u in (radius-2,radius-3):
                at(u,v,10,trim);at(u,v,11,floor)
                if abs(v)>2:at(u,v,9,accent)
        for v in range(-2,3):at(radius-2,v,12,accent)
        at(radius-2,0,13,light)
    if i==0:
        for k in range(4):
            ang=math.pi/4+k*math.pi/2;x=round(m+math.cos(ang)*(radius-4));z=round(m+math.sin(ang)*(radius-4))
            F(x-1,2,z-1,x+1,13,z+1,"dark_oak_log")
            for y in (11,13,15):
                for X in range(x-4,x+5):
                    for Z in range(z-4,z+5):
                        if abs(X-x)+abs(Z-z)<=5-(y-11)//2:b.set(X,y,Z,"minecraft:dark_oak_leaves",{"persistent":"true"})
    elif i==1:
        for side in (-1,1):
            x=m+side*(radius-4)
            for z in range(m-9,m+10):
                width=2 if abs(z-m)<7 else 1
                F(x-width,2,z,x+width,4,z,"dark_oak_planks")
                B(x-side*width,5,z,"dark_oak_fence")
                if z%3==0:B(x+side*width,5,z,"soul_lantern")
            F(x,5,m,x,19,m,"stripped_dark_oak_log");F(x,16,m-6,x,16,m+6,"dark_oak_planks")
            for z in range(m-5,m+6):
                for y in range(11,16):
                    if (z+y)%7!=0 and not(abs(z-m)>3 and y<13):B(x,y,z,"gray_wool" if z%4 else "light_gray_wool")
    elif i==2:
        for k in range(8):
            ang=k*math.pi/4;x=round(m+math.cos(ang)*(radius-3));z=round(m+math.sin(ang)*(radius-3))
            for y in range(3,19+(k%2)*3):
                w=2 if y<8 else 1 if y<14 else 0
                for X in range(x-w,x+w+1):
                    for Z in range(z-w,z+w+1):
                        if abs(X-x)+abs(Z-z)<=w+1:B(X,y,Z,"blue_ice" if (X+Z+y)%4==0 else "packed_ice")
        for a in range(0,181,5):
            x=m+round(10*math.cos(math.radians(a)));y=9+round(10*math.sin(math.radians(a)))
            F(x-1,y,m+radius-5,x+1,y+1,m+radius-3,"packed_ice")
            B(x,y,m+radius-6,"sea_lantern" if a%20==0 else "blue_ice")
    elif i in (3,7):
        for side in (-1,1):
            z=m+side*(radius-4)
            for x in range(m-12,m+13,6):
                F(x-1,2,z-1,x+1,4,z+1,"dark_prismarine")
                H=16 if i==3 else 20
                F(x,5,z,x,H,z,"prismarine_bricks");F(x-1,H,z-1,x+1,H+1,z+1,"dark_prismarine");B(x,H+2,z,"sea_lantern")
            for a in range(0,181,4):
                x=m+round(12*math.cos(math.radians(a)));y=(11 if i==3 else 14)+round(9*math.sin(math.radians(a)))
                F(x-1,y,z-1,x+1,y+1,z+1,"prismarine_bricks");B(x,y,z-side*2,"gold_block" if i==7 else "sea_lantern")
        if i==7:
            z=m+radius-6
            F(m-6,2,z-1,m+6,3,z+3,"prismarine_bricks");F(m-4,4,z,m+4,6,z+3,"dark_prismarine")
            F(m-3,7,z+1,m+3,17,z+3,"prismarine_bricks")
            for k in range(-3,4):F(m+k,18,z+2,m+k,22-abs(k),z+2,"gold_block")
    elif i==4:
        for side in (-1,1):
            x=m+side*(radius-4)
            F(x-2,2,m-7,x+2,8,m-3,"polished_blackstone_bricks");F(x-1,4,m-8,x+1,6,m-8,"shroomlight")
            F(x-2,2,m+3,x+2,4,m+8,"polished_basalt");F(x-1,5,m+4,x+1,7,m+7,"polished_blackstone");F(x-3,8,m+3,x+3,9,m+8,"polished_blackstone")
            for z in range(m-9,m+10,3):F(x,10,z,x,13,z,"iron_bars")
            F(x,14,m-10,x,14,m+10,"polished_blackstone_bricks")
    elif i==5:
        for k in range(4):
            ang=k*math.pi/2+math.pi/4;x=round(m+math.cos(ang)*(radius-5));z=round(m+math.sin(ang)*(radius-5))
            F(x-1,2,z-1,x+1,5,z+1,"obsidian")
            for q in range(0,360,10):
                X=x+round(5*math.cos(math.radians(q)));Y=12+round(5*math.sin(math.radians(q)))
                F(X,Y,z,X,Y,z+1,"purpur_block")
            F(x,9,z,x,15,z,"end_rod");B(x,12,z,"sea_lantern")
    elif i==6:
        for side in (-1,1):
            z=m+side*(radius-5)
            F(m-8,3,z,m+8,18,z+1,"cut_sandstone")
            for q in range(0,360,10):
                x=m+round(6*math.cos(math.radians(q)));y=11+round(6*math.sin(math.radians(q)))
                B(x,y,z-side,"waxed_cut_copper")
            F(m,11,z-side,m+4,11,z-side,"gold_block");F(m,11,z-side,m,15,z-side,"gold_block")
    # Keep all chest loot and boss placement from the base template.
'''
s=s.replace("    save_arena(b,name,boss,hp)",detail+"\n    save_arena(b,name,boss,hp)",1)
exec(compile(s,"v07/arena_detail_generated.py","exec"))
