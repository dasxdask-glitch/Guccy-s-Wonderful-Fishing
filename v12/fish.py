from pathlib import Path
from PIL import Image
import base64,zlib,colorsys
# Actual 16px sprites extracted from the approved original fish illustration.
PACKED="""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"""
raw=zlib.decompress(base64.b64decode(PACKED))
assert len(raw)==27*173
sprites=[]
for i in range(27):
 row=raw[i*173:(i+1)*173]
 p=[(0,0,0,0)]+[tuple(row[j:j+3])+(255,) for j in range(0,45,3)]
 idx=[n for b in row[45:] for n in (b>>4,b&15)]
 c=Image.new("RGBA",(16,16));c.putdata([p[j] for j in idx]);sprites.append(c)
rows=Path("overhaul/art.py").read_text().split('DATA="""',1)[1].split('"""',1)[0].strip().splitlines()
item=Path("FishingFrontier-Expanded-source/src/main/resources/assets/fishingfrontier/textures/item")
mapping={"perch":0,"carp":1,"sardine":2,"bluegill":3,"anchovy":4,"mudfish":5,"minnow":6,"catfish":7,"rainbow_trout":8,"pike":9,"clownfish":10,"silver_bass":11,"lionfish":12,"swordfish":13,"cavefish":14,"snowfin":15,"golden_koi":16,"frostfin":17,"glowfish":18,"ghost_carp":19,"emerald_trout":20,"thunderfin":21,"obsidian_eel":22,"coral_ray":23,"crystal_salmon":24,"magma_eel":25,"moonfish":26}
# Use the remaining species' individual palettes and suitable anatomical bases.
# These 17 variants are distinct recolors of the approved shapes, not 17 new illustrations.
extra={"voidfin":26,"phantom_pike":9,"ancient_sturgeon":13,"dragon_koi":10,"abyssal_leviathan":22,"infernal_serpent":25,"royal_koi":10,"glacial_titan":17,"storm_serpent":22,"celestial_koi":10,"eternal_leviathan":22,"phoenix_fish":12,"chronofish":26,"infinity_koi":10,"starborn_leviathan":22,"origin_fish":18,"the_last_fish":26}
for row in rows:
 name,form,back,belly,fin,mark,pattern=row.split()
 if name in mapping:c=sprites[mapping[name]].copy()
 else:
  c=sprites[extra[name]].copy();data=[]
  a=tuple(bytes.fromhex(back));b=tuple(bytes.fromhex(belly));m=tuple(bytes.fromhex(mark))
  for j,(r,g,bl,alpha) in enumerate(c.getdata()):
   if not alpha:data.append((0,0,0,0));continue
   v=(r*.299+g*.587+bl*.114)/255
   if v<.23:rgb=tuple(round(x*(.35+v)) for x in a)
   else:
    t=max(0,min(1,(v-.23)/.65))
    rgb=tuple(round(x*(1-t)+y*t) for x,y in zip(a,b))
    if pattern in ("crystal","lightning","armor","spot") and .3<v<.7 and (j+j//16)%9==0:rgb=tuple(round(x*.5+y*.5) for x,y in zip(rgb,m))
   data.append((*rgb,255))
  c.putdata(data)
 c.save(item/(name+".png"))
print("Installed all 44 fish sprites using 27 approved native-pixel designs and 17 themed variants.")
