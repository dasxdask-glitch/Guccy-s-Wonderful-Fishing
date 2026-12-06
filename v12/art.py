from pathlib import Path
from PIL import Image,ImageDraw
import json,re
F=Path("FishingFrontier-Expanded-source"); B=Path("FrontierBosses-source")
FA=F/"src/main/resources/assets/fishingfrontier"; BA=B/"src/main/resources/assets/frontierbosses"
BJ=B/"src/main/java/dev/frontierbosses"
# Keep old IDs only for world compatibility; no trophies in creative or new loot.
p=BJ/"Bosses.java";s=p.read_text();line='  VanillaRewards.drop(w,m,FrontierBosses.item(Expansion.TROPHIES[id]),1);\n';assert line in s;p.write_text(s.replace(line,"",1))
p=BJ/"FrontierBosses.java";s=p.read_text();old='CONTENT.values().forEach(x->o.accept(x.get()))';assert old in s;s=s.replace(old,'CONTENT.forEach((id,x)->{if(!id.endsWith("_trophy"))o.accept(x.get());})');p.write_text(s)
for root in (F,B):
 for p in (root/"src/main/resources/data").rglob("*.json"):
  if p.parent.name=="recipe" and p.stem.endswith("_trophy"):p.unlink()
# Original, hand-placed native pixels, not resized concept renders.
def rgb(h):return tuple(bytes.fromhex(h))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def shade(a,t):return tuple(max(0,min(255,round(x*t))) for x in a)
def draw(path,rows,colors):
 im=Image.new("RGBA",(16,16));px=im.load()
 for y,row in enumerate(rows.strip().splitlines()):
  x,run=row.split(":");x=int(x)
  for j,k in enumerate(run):
   if k!=".":
    assert x+j<16 and y<16,(path,x,j,y)
    px[x+j,y]=(*colors[k],255)
 im.save(path)
# Each locator has a visible needle, face, bezel, engraved markers and hanging loop.
compass="""
6:OOO
5:OHLLO
5:OLOLO
3:OOHHHOOO
2:OHHCCCHHSO
1:OHCDDDDDCSSO
1:OHDLLNDLDCSO
0:OHC DLDNNLDCSO
0:OHCDLNNDDLDCSO
0:OSCDLNRDDLDCSO
1:OSCDD R RDDCSO
1:OSCDDRRDDCSO
2:OSCDDDDDCSO
3:OSSCCCCSSO
4:OOOOOOO
"""
# Fixed 15-row dial; remove readability separators.
compass=compass.replace(" ","")
# The dial stays identical in scale across the locator family, but the case,
# needle, marker and face have distinct region-inspired palettes.
relics=[
("mossy_idol","486341","93aa6f","d4deb0","d9c18a","e3d787"),
("cursed_anchor","344a52","81969b","c7d7d2","7bd8c5","e5ead7"),
("frozen_relic","426681","92c1d9","d9f3f5","e8ffff","7be0ef"),
("abyssal_sigil","42395e","8274a6","c7b9d8","8ee1d8","dbb981"),
("molten_heart","613b31","bb7750","edbb7b","ffcf62","ee8451"),
("astral_pearl","4f426f","9583bd","d7c6ec","f4df92","a8eddd"),
("broken_hourglass","745438","be9959","e9d39c","fff0b0","b2dbd4"),
("heart_of_the_seven_seas","315968","70a5aa","d0e7dc","f5d580","7df3dc")]
for id,base,metal,light,needle,mark in relics:
 b,m,h,n,l=map(rgb,(base,metal,light,needle,mark))
 colors={"O":shade(b,.50),"S":shade(m,.67),"H":h,"C":m,"D":shade(b,.85),"L":l,"N":n,"R":shade(n,.62)}
 for A in (FA,BA):
  p=A/"textures/item"/(id+".png")
  if p.exists():draw(p,compass,colors)
# New inventory equipment sprites: beveled highlights, real guard/pommel,
# alternating grip wrap, thicker axe heads and differentiated material accents.
gear={
"sword":"""
14:O
13:OHO
12:OHBO
11:OHBS
10:OHBS
9:OHBS
8:OHBS
2:O....OHBS
2:OCO.OHBS
3:OCCOHBS
4:OCCCSO
3:OWOCCO
2:OWO..O
1:OWO
0:OCO
0:OO
""",
"pickaxe":"""
6:OOOOOO
4:OOHHHHHCO
3:OHCCCCCCCSO
2:OHCBBOOBCSSO
2:OCBO....OCSO
2:OBO......OSO
3:O.....OWO..O
8:OWO
7:OWO
6:OWO
5:OWO
4:OWO
3:OWO
2:OWO
1:OCO
1:OO
""",
"axe":"""
9:OOOOO
7:OOHHHCO
6:OHCCCCCO
6:OHCCCBBSO
6:OCCCBBBSO
6:OSBBBSOO
7:OOOCOO
8:OWO
7:OWO
6:OWO
5:OWO
4:OWO
3:OWO
2:OWO
1:OCO
1:OO
""",
"shovel":"""
12:OOO
10:OOHHCO
9:OHCCCCO
8:OHCCCBSO
8:OHCCBBSO
8:OCCBBSO
8:OSBSOO
8:OWO
7:OWO
6:OWO
5:OWO
4:OWO
3:OWO
2:OWO
1:OCO
1:OO
""",
"hoe":"""
6:OOOOOOOO
4:OOHHHHHCO
3:OHCCCCCCSO
3:OCBOOOBSO
3:OSO...OO
4:O....OWO
8:OWO
7:OWO
6:OWO
5:OWO
4:OWO
3:OWO
2:OWO
1:OCO
1:OO
""",
"helmet":"""
0:................
5:OOOOOO
3:OOHHHHHCO
2:OHHCCCCCCCO
2:OHCCCCCCBBSO
1:OHHCCCBBCBBSO
1:OHCCOOOOCBBSO
1:OHCO....OCBSO
1:OCCO....OCBSO
1:OCBO....OBSSO
2:OSO.....OSO
2:OO.......OO
""",
"chestplate":"""
1:OOO......OOO
0:OHHCO....OHCCO
0:OHCCCOOOOHCCSO
0:OHCHHHHHHCCBSO
0:OCCCCCCCBCCBSO
1:OSCCCHHCBBSO
2:OHCCHCCBBSO
2:OHCCOCCBBSO
2:OCCCOCCBBSO
2:OCCCCCCBBSO
2:OSCCCCCBBBO
2:OSBBBBBBSSO
3:OOOOOOOOO
""",
"leggings":"""
2:OOOOOOOOOOOO
1:OHHHHHHHHHCCSO
1:OHCCCCCCCCBBSO
1:OCCCCOOCBBSO
1:OHCCO..OCBSO
1:OHCCO..OCBSO
1:OHCCO..OCBSO
1:OCCBO..OBBSO
1:OCCBO..OBSSO
1:OBBBO..OBSSO
2:OSSO....OSO
2:OOOO....OOOO
""",
"boots":"""
0:................
2:OOOO..OOOO
2:OHCO..OHCO
2:OHCO..OHCO
2:OCCO..OCBO
2:OCCO..OCBO
1:OHCCO.OHCCO
0:OHHCCO.OHCCCO
0:OCCCCO.OCCCBO
0:OBBBSO.OBBBSO
0:OOOOOO.OOOOOO
"""
}
for prefix,base,mid,light,trim in [
("tideforged","285859","559f99","b9e7d6","d2d3ac"),
("astral","49405c","8673a5","cab9e7","dfbf83")]:
 a,b,h,t=map(rgb,(base,mid,light,trim));colors={"O":shade(a,.46),"S":a,"B":shade(b,.86),"C":b,"H":h,"W":rgb("96734e" if prefix=="tideforged" else "735b52")}
 for part,rows in gear.items():
  p=FA/"textures/item"/(prefix+"_"+part+".png");draw(p,rows,colors)
  im=Image.open(p).convert("RGBA");px=im.load()
  # Deliberate trim and secondary highlight rather than a flat recolor.
  for x,y in {"helmet":[(6,5),(7,5),(8,5)],"chestplate":[(6,5),(7,5),(8,5)],"leggings":[(5,2),(6,2),(7,2)],"boots":[(3,3),(9,3)],"sword":[(5,10),(6,10)],"axe":[(10,4)],"hoe":[(8,2)],"pickaxe":[(8,2)],"shovel":[(11,3)]}[part]:
   if px[x,y][3]:px[x,y]=(*t,255)
  im.save(p)
# Crates are slatted wooden treasure boxes, not circular bundles.
crate="""
5:OOOOOOO
3:OOHHHHHCOO
1:OOHCCCCCCCSOO
0:OHHHHHHHHHCCSSO
0:OHOOOOOOOOOCSSO
0:OHBCBWBCBBOSSO
0:OHBCBWBCBBOSSO
0:OHBCBWBCBBOSSO
0:OHOOOOOOOOOCSSO
0:OHBCBBBCBBOSSO
0:OHBCBBBCBBOSSO
0:OSBBBBBBBBOSSO
1:OOOOOOOOOOOOO
"""
for p in (FA/"textures/item").glob("*_crate.png"):
 color="d4b16a" if "gold" in p.stem or "champion" in p.stem else "9da5a2" if "iron" in p.stem else "a37c50"
 if "diamond" in p.stem or "abyss" in p.stem:color="6aa9a5"
 if "celestial" in p.stem or "eternal" in p.stem:color="9c86bd"
 c=rgb(color);draw(p,crate,{"O":rgb("4c382a"),"H":mix(c,(255,239,201),.46),"C":c,"B":shade(c,.78),"S":shade(c,.57),"W":rgb("e2cb87")})
# Native preview sheet of exactly the assets that are packaged.
def preview(paths,out):
 paths=list(paths);cols=8;im=Image.new("RGB",(cols*96,((len(paths)+cols-1)//cols)*82),(191,191,191));d=ImageDraw.Draw(im)
 for i,p in enumerate(paths):
  x=i%cols*96;y=i//cols*82;icon=Image.open(p).convert("RGBA");assert icon.size==(16,16),p
  icon=icon.resize((48,48),Image.Resampling.NEAREST);im.paste(icon,(x+24,y+3),icon)
  words=p.stem.split("_");lines=[""]
  for word in words:
   if len(lines[-1])+len(word)>14 and lines[-1]:lines.append("")
   lines[-1]+=(" " if lines[-1] else "")+word
  for j,line in enumerate(lines[:2]):d.text((x+3,y+53+j*11),line,fill=(32,32,32))
 im.save(out)
preview(sorted((FA/"textures/item").glob("*.png")),"fishing-frontier-textures.png")
preview([p for p in sorted((BA/"textures/item").glob("*.png")) if not p.stem.endswith("_trophy")],"frontier-bosses-textures.png")
preview([BA/"textures/item"/(row[0]+".png") for row in relics],"frontier-compasses.png")
for root in (F,B):
 p=root/"build.gradle";p.write_text(p.read_text().replace("version = '1.0.0'","version = '1.0.1'"))
 p=root/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(p.read_text().replace('version="1.0.0"','version="1.0.1"'))
print("Removed new trophy rewards, hid legacy trophy IDs, redrew eight compass locators and equipment, exported exact previews.")
