"""Curated pixel material atlases and distinctive inventory sprites."""
from pathlib import Path
import math,struct,zlib
AS=Path("FishingFrontier-Expanded-source/src/main/resources/assets/fishingfrontier")
def rgb(s):return tuple(bytes.fromhex(s))
def blend(a,b,t):return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def shade(a,f):return tuple(max(0,min(255,round(x*f))) for x in a)
def png(p,im,w,h):
    def chunk(t,v):return struct.pack(">I",len(v))+t+v+struct.pack(">I",zlib.crc32(t+v)&0xffffffff)
    rows=b"".join(b"\0"+b"".join(bytes((*im[x,y],255)) if (x,y) in im else b"\0\0\0\0" for x in range(w)) for y in range(h))
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b""))
# Six purposefully designed materials per boss: hide, armor, fin, light, shadow, trim.
bosses={
"river_guardian":("657361","7d8580","617e58","d2f3a5","313e35","a9b477","stone"),
"sunken_captain":("214e59","8a9290","316c6b","b3f0d7","20333c","c4a66a","cloth"),
"frostjaw":("5787ac","b4dce6","83bccc","e8ffff","233e60","f1f8f6","ice"),
"drowned_king":("2d6d70","3a526e","b56a78","b7f5d6","1e3348","d7b76c","coral"),
"magma_colossus":("39353b","5d5255","ad4a30","ffd36a","261c24","e47232","lava"),
"void_angler":("332d57","5b4b78","7869a2","a6f9e7","1b1933","c3a9d8","void"),
"timekeeper":("5f5145","98784a","685d50","ffe0a2","302e33","ddbc6e","brass"),
"primordial_leviathan":("24566b","417c89","665b8d","aff9e4","182f40","d5b66e","dragon")}
for id,vals in bosses.items():
    cols=list(map(rgb,vals[:6]));kind=vals[6];im={}
    for tile,c in enumerate(cols):
        ox=(tile%4)*128;oy=(tile//4)*128
        # Work in 64 logical pixels, doubled exactly to preserve intentional pixel clusters.
        for y in range(64):
            for x in range(64):
                xx=x%16;yy=y%16
                f=.94
                if tile==3:
                    col=blend(c,(255,255,255),.36 if (xx in (5,6,7,8,9,10) and yy in (5,6,7,8,9,10)) else .07)
                    if xx in (0,15) or yy in (0,15):col=shade(c,.74)
                elif tile==4:
                    col=shade(c,1.08 if yy in (2,3,4) else .88 if yy>12 else 1)
                elif kind in ("stone","coral","dragon"):
                    # Broad interlocking scales/stone plates, with restrained shadowed edges.
                    row=y//8;sx=(x+(row%2)*6)%12;sy=y%8
                    f=.65 if sy==7 or sx==0 else 1.18 if sy==0 or sx==1 else 1.02 if sy<4 else .89
                    col=shade(c,f)
                    if kind=="stone" and tile==0 and ((x//8+y//8)%4==0):col=blend(col,cols[2],.55)
                    if kind=="coral" and tile in (2,5) and sx in (3,4,5) and sy<3:col=blend(col,cols[3],.22)
                    if kind=="dragon" and tile in (1,5) and sx in (1,2) and sy<5:col=blend(col,cols[5],.28)
                elif kind=="lava":
                    crack=(x+(y//5)*3)%17 in (0,1) or (y+(x//7)*2)%19==0
                    col=blend(cols[5],cols[3],.55) if crack and tile in (0,1) else shade(c,1.18 if xx in (2,3) or yy==1 else .76 if xx in (14,15) or yy==15 else .96)
                elif kind=="ice":
                    d=(x+2*y)%13
                    col=shade(c,1.22 if d in (1,2,3) else .76 if d==0 else 1.0)
                    if tile==1 and d in (2,3):col=blend(col,cols[3],.32)
                elif kind=="cloth":
                    col=shade(c,1.13 if xx in (2,3,4) else .78 if xx in (12,13,14,15) else 1)
                    if tile==1 or tile==5:
                        if yy in (1,14):col=blend(c,cols[5],.7)
                        elif xx in (0,15):col=shade(c,.64)
                    if tile==0 and yy==12:col=blend(c,cols[5],.34)
                elif kind=="brass":
                    col=shade(c,1.2 if xx==1 or yy==1 else .68 if xx in (0,15) or yy in (0,15) else .88 if yy>10 else 1.03)
                    if xx in (3,12) and yy in (3,12):col=blend(c,cols[3],.35)
                    if tile==5 and (xx==8 or yy==8):col=blend(c,cols[3],.25)
                else:
                    # Dark void hide with occasional grouped stars and luminous rib accents.
                    col=shade(c,1.11 if yy<4 else .84 if yy>11 else 1)
                    if (x//4+y//4*3)%11==0 and x%4==1 and y%4==1:col=blend(c,cols[3],.44)
                    if tile==2 and (x+y)%11 in (1,2):col=blend(col,cols[3],.15)
                for dy in (0,1):
                    for dx in (0,1):im[ox+x*2+dx,oy+y*2+dy]=col
    png(AS/"textures/entity"/(id+".png"),im,512,256)
def sprite(name,shape,colors):
    a,b,c=map(rgb,colors);dark=shade(a,.45);im={}
    for y,row in enumerate(shape):
        for x,key in enumerate(row):
            if key!=".":im[x,y]={"o":dark,"a":a,"b":b,"c":c,"h":blend(c,(255,255,255),.5),"s":shade(b,.7)}[key]
    png(AS/"textures/item"/(name+".png"),im,16,16)
# 16x16 hand-authored silhouettes; matching material and charm shapes are deliberately distinct.
charm=[
".......oo.......","......oabo......","......ocbo......",".......oo.......",
".....oooooo.....","....oabbbbso....","...oabbccbbso...","..oabccchcbso..",
"..oabchhhcbso..","..oabccchcbso..","...oabbccbbso...","....oabbbsso....",
".....oooooo.....","......obbo......",".......oo.......","................"]
# pad short rows automatically; original pixel silhouettes per material.
shapes={
"fish_scales":["................","................",".....ooo........","....oaboo.......","...oabccoo......","...obccbsso.....","....osssoo......","......ooo.......","..ooo...........","..oaboo.........","...obccoo.......","....obbsso......",".....ossso......","......ooo.......","................","................"],
"golden_scale":["................","......oo........",".....oabo.......","....oabbo.......","...oabccbo......","..oabchcbso.....","..obchhhcbso....","..obcchcbbso....","...obccbsso.....","....obbssso.....",".....ossso......","......ooo.......","................","................","................","................"],
"frozen_crystal":["................","........o.......",".......oho......","......ohcbo.....",".....ohccbo.....","....ohcccbso....","...oohcccbsso...","..oabooccbsso...","..obccboobsso...","...obccboosso...","....obcbsooo....",".....ossso......","......ooo.......","................","................","................"],
"molten_core":["................",".....oooo.......","....oaaaao......","...oabcbbao.....","..oabchhcbbo....","..oachhhhcbso...","..obchhhhcbso...","...obchhcbso....","...obccbbso.....","....oabbso......",".....ooso.......","......oo........","................","................","................","................"],
"abyssal_pearl":["................","................",".....oooo.......","...ooabbboo.....","..oabbcccbbso...","..oabchhhcbso...","..obchhhhcbso...","..obcchccbsso...","...obccbssso....","....obbssso.....",".....ooooo......","................","................","................","................","................"],
"celestial_fragment":["................",".......o........","......oho.......","......oho.......",".....ohcbo......","..oooohcboooo...","..oabccchccbo...","...obhchccso....","....obchcso.....",".....ocbso......","....oaboobo.....","...oabo..obo....","...ooo....oo....","................","................","................"],
"leviathan_scale":["................","......oo........",".....oabo.......","....oabcco......","...oabchcbo.....","..oabchhcbso....","..oabcccbbsso...","..obccbbbssso...","...obbbsssso....","....osssso......",".....osso.......","......oo........","................","................","................","................"]}
palettes={"fish_scales":("556d77","83a1a7","c7dbd5"),"golden_scale":("865826","d3a447","ffe1a0"),"frozen_crystal":("376b92","83c5dc","d7fbff"),"molten_core":("77392e","d66c32","ffd16b"),"abyssal_pearl":("3b527d","8275ad","b5f0d9"),"celestial_fragment":("51446f","a391c7","ffe1a2"),"leviathan_scale":("275768","4b9d9a","dec17b")}
for name,shape in shapes.items():sprite(name,shape,palettes[name])
for name,base in {"tide_charm":("35566c","4b9eaa","c3f6e1"),"frost_charm":("415d84","8ccee6","e8ffff"),"abyssal_charm":("463b71","8675b9","b6f3e5"),"star_charm":("795d47","bba064","fff0b6"),"ember_charm":("7f3b2e","d5783c","ffe090")}.items():sprite(name,charm,base)
print("Replaced noisy boss atlases with distinct curated material textures; added custom charms and material icons.")
