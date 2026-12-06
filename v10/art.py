from pathlib import Path
from PIL import Image,ImageDraw
import json,re,math
ROOT=Path("FishingFrontier-Expanded-source")
AS=ROOT/"src/main/resources/assets/fishingfrontier"
ITEM=AS/"textures/item"
def rgb(s):return tuple(bytes.fromhex(s))
def shade(c,f):return tuple(max(0,min(255,round(v*f))) for v in c)
def mix(a,b,t):return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def palette(a,b,c):
 a,b,c=map(rgb,(a,b,c));return dict(o=shade(a,.46),s=a,b=b,c=c,h=mix(c,(255,255,255),.58),w=rgb("79553c"),l=rgb("b89970"))
# Hand-authored 16px masks. Pad rows rather than resampling, preserving a crisp silhouette.
def draw(id,rows,colors,extra=None):
 im=Image.new("RGBA",(16,16));p=im.load();d=palette(*colors);d.update(extra or {})
 rows=rows.strip().split("/")
 for y,row in enumerate(rows):
  for x,k in enumerate(row):
   if k!="." and x<16 and y<16:p[x,y]=(*d[k],255)
 im.save(ITEM/(id+".png"))
# A vanilla-proportioned equipment family: brown handles, bevelled heads, matching armor.
gear={
"sword":"..............o./.............oco/............ocbo/...........ocbo./..........ocbo../.........ocbo.../........ocbo..../..oo...ocbo...../..obo.ocbo....../...obocbo......./....obbo......../...owoobo......./..owo..oo......./.owo............/.oo.............",
"pickaxe":".....oooooooo.../....occcccccbo../...ocbbbbbbbbbo./..ocboooobbbbo../..obo....obbo.../...o......obo.../..........wo..../.........wo...../........wo....../.......wo......./......wo......../.....wo........./....wo........../...wo.........../..oo............",
"axe":"........ooooo.../.......occccbo../......ochccbbo../......occcbbbo../......obbbbboo../.......ooooo..../........wo....../.......wo......./......wo......../.....wo........./....wo........../...wo.........../..oo............",
"shovel":"..........oooo../.........occcbo./........ochccbo./.......occcbbbo./.......obbbbbo../........obboo.../........owo...../.......owo....../......owo......./.....owo......../....owo........./...owo........../..owo.........../..oo............",
"hoe":"......oooooooo../.....occcccbbo../....ocbbboooo.../....oboo......../.....o..wo....../.......wo......./......wo......../.....wo........./....wo........../...wo.........../..oo............",
"helmet":"................/....oooooooo..../...occcccccbo.../..ochccccccbbo../..occcbbbbbbbo../..ocbbbsbbbbbo../..ocboooooobbo../..ocbo....obbo../..ocbo....obbo../..obbo....obso../..oooo....oooo..",
"chestplate":"................/.ooo......ooo.../occco....occco../occcooooooccco../occhccccchccbo../obccccccccbbbo../oobbbbccbbbboo../..occcbbccbo..../..occcbbccbo..../..occcbbccbo..../..obbbbbbbbo..../..obbbbbbbso..../..oooooooooo....",
"leggings":"................/..oooooooooooo../..occcccccccbo../..ochccccccboo../..obbbbbbbbbo.../..ocbbooocbbo.../..ocbo..ocbbo.../..ocbo..ocbbo.../..ocbo..ocbbo.../..obbo..obboo.../..obbo..obboo.../..oooo..ooooo...",
"boots":"................/................/..oooo..oooo..../..ocbo..ocbo..../..ocbo..ocbo..../..ocbo..ocbo..../..obbo..obbo..../..obbo..obbo..../..ocbo..ocbo..../.oocbo.oocbo..../occcboocccbo..../obbbboobbbbo..../oooooooooooo...."
}
for tier,c in [("tideforged",("245a60","4e9f9e","8bd7c5")),("astral",("48405d","807398","b8a5d2"))]:
 for part,rows in gear.items():
  draw(tier+"_"+part,rows,c,{"w":rgb("805b43" if tier=="tideforged" else "56404c")})
  if tier=="astral":
   p=ITEM/(tier+"_"+part+".png");im=Image.open(p);d=ImageDraw.Draw(im);gold=(*rgb("e3c47b"),255)
   x,y={"sword":(6,10),"pickaxe":(9,3),"axe":(10,4),"shovel":(11,4),"hoe":(9,2),"helmet":(7,4),"chestplate":(7,6),"leggings":(7,3),"boots":(4,4)}[part];d.point((x,y),fill=gold);im.save(p)
# Distinct special silhouettes: a hook, a crown, a fang, a clockwork mechanism,
# a lava core, a lantern and a carved miniature dragon trophy.
shapes={
"hook":"..........ooo.../.........ocbbo../.........ob.bo../..........obo.../..........obo.../..........obo.../..........obo.../...o......obo.../..oco.....obo.../..ocbo....obo.../...obbo..obbo.../....obbbbbo...../......oooo......",
"fang":"..........ooo.../.........occbo../........ochcbo../.......ochcbbo../......ochcbbo.../.....ochcbbo..../....ochcbbo...../...ochcbbo....../..ochcbbo......./..ocbboo......../..ooo...........",
"crown":"................/.o.....o....o.../oco...oco..oco../ocbo.ocbo.ocbo../ocbboocboocbbo../occcbooboccbbo../occhccbccchcbo../occcccchccccbo../.obbbbbbbbbbso../.ooooooooooooo..",
"scale":".......ooo....../......occbo...../.....occcbo...../....ochccbo...../...occccbbo...../..occccbbbo...../..occcbbbso...../...ocbbbso....../....obsso......./.....ooo........",
"core":"......ooo......./....oocccoo...../...occcccbbo..../..occcchccbbo.../..occhhhhcbbo.../..occhhhcbbso.../..occcchccbso.../...obbccbbso..../....oobbsso...../......ooo.......",
"heart":"................/...ooo...ooo..../..occcoooccbo.../.ochcccchccbbo../.ochcccccccboo../.occccccccbbo.../..occccccbbo..../...occccbbso..../....occbbso...../.....obbso....../......ooo.......",
"lantern":"......ooo......./.....ocbbo....../.....ob.bo....../.....ooooo....../...ooooooooo..../...occcccbbo..../...obocchobo..../...obochhobo..../...obochhobo..../...obocchobo..../...occcccbbo..../...ooooooooo....",
"clock":"...oooooooooo.../...occcccccbo.../....oooooooo..../....occcccbo..../.....occcbo...../......ocbo....../.......oo......./......ocbo....../.....occcbo...../....ochcccbo..../....occcccbo..../....oooooooo..../...occcccccbo.../...oooooooooo...",
"compass":".......oo......./......ocbo....../.......oo......./.....oooooo...../...oocccccboo.../..ocbbbbbbbbo.../..ocbsbcbbsbo.../..ocbbchcbsbo.../..ocbbhcbbsbo.../..ocbsbbbsbbo.../...obbbbbboo..../.....ooooo......",
"crystal":"........oo....../.......ocbo...../......ochcbo..../.....ochccbo..../....ochcccbo..../...oohcccbbso.../...ocobcbbso..../...occbobbso..../....occbobso..../.....obbosso..../......ossso...../.......ooo......",
"trophy":"...oo......oo.../..ocbo....ocbo../...ocbo..ocbo.../....ocboocbo..../....occhccbo..../...ocbccccbbo.../...ochccchbbo.../....occcccbo..../.....obbbo....../......obo......./......obo......./....oocbboo...../...occcccbbo..../...obbbbbboo..../...ooooooooo....",
"gear":"......ooo......./...oo.ocb.oo..../...ocooooocbo.../....occccbo...../..oocchcccboo.../..occobobccbo.../..ocbo.oobbbo.../..oobbbbbbboo.../....obbbbbo...../...obooooobbo.../...oo.obbooo..../......ooo.......",
"ingot":"................/................/......ooooooo.../.....ochccccbo../....occcccccbo../...occcccccbo.../..occcccccbo..../.ochcccccbbo..../.obbbbbbbbbo..../..obbbbbbooo..../...ooooooo......",
"worm":"................/..........ooo.../.........ocbo.../.........obbo.../........ocbo..../....ooo.ocbo..../...occcocbo...../..ocbbcbbo....../..obo.oboo....../..obo.........../...obo........../....oo..........",
"shrimp":"................/....ooooo......./...occccboo...../..ochcccbbbo..../..obccccccbo..../...obboocbbo..../....oo.ocbo...../..oo..ocbo....../.ocboocbo......./..obbbo........./...ooo..........",
"crumb":"................/................/....ooo........./...ocbbo..oo..../...obbo..ocbo.../....oo...obbo.../........oo....../..ooo.........../.ocbbo....ooo.../.obbo....ocbbo../..oo.....obbo.../..........oo....",
"bobber":".......oo......./.......co......./......ocbo....../.....occcbo...../....occcccbo..../...occccccbbo.../...occccccbbo.../...obbbbbbbbo.../...ollllllllo.../....ollllllo..../.....ollllo...../......oooo......",
"spool":"................/...oooooooooo.../..occcccccccbo../...oooooooooo.../...obccccccbo.../...obccccccbo.../...obbbbbbbbo.../...obccccccbo.../...obbbbbbbbo.../...oooooooooo.../..occcccccccbo../...oooooooooo.../..........ob..../...........ob.../............o...",
"crate":"................/......ooo......./....oocccoo...../..oocccccccoo.../.occcccccccccbo./.obboooccobbooo./.obcbboobbccbo../.obcbboobcccbo../.obccboobcccbo../.obccboobcccbo../.obbbboobbccbo../..obbbobbbbbbo../....oooobbboo.../......oooo......",
"coin":"................/.....ooooo....../...oocccccoo..../..occccccbbbo.../..occhccbcbbbo../.occcbcbbccbbbo./.occcbchbccbbo../.occcbchbccbbo../.occccbccbbbbo../..occcccbbbbo.../...obbbbbbbo..../.....ooooo......"
}
special={
"guardian_scale":("scale","4b6442","80905b","b4ca8a"),
"captains_hook":("hook","4a4b52","92999a","cbd2c8"),
"frostjaw_fang":("fang","527a8c","a7c7d2","e7f4e8"),
"abyssal_crown":("crown","54416c","917bb1","e0cc8c"),
"infernal_essence":("heart","743022","c95d33","ffd175"),
"void_lantern":("lantern","332a4c","72649d","afefce"),
"chrono_core":("gear","755136","bca267","f4d18c"),
"primordial_essence":("core","246271","66b4b1","e9d694"),
"leviathan_trophy":("trophy","3c6271","6ca69e","ead396"),
"crown_of_the_seven_seas":("crown","81602e","cba257","f4d98c"),
"cursed_anchor":("compass","38545a","859a97","b7dfd1"),
"broken_hourglass":("clock","795b3e","bda36d","f6d79e"),
"frozen_relic":("crystal","376a89","87bcd1","e4f6ec"),
"molten_heart":("heart","843a28","ce6931","ffd181"),
"heart_of_the_seven_seas":("heart","35616d","73b0ac","eed394"),
"celestial_fragment":("crystal","5d477e","a192c4","f3dfb2"),
"leviathan_scale":("scale","355d70","6d979d","c5c58a"),
"fish_scales":("scale","496e73","85aaa6","c4d9c0"),
"golden_scale":("scale","8c632d","c9a24f","f8dd85"),
"frozen_crystal":("crystal","47758f","8ab8d2","d5eae8"),
"molten_core":("core","8a3c2b","d2773f","ffcc72"),
"tideforged_ingot":("ingot","245a60","4e9f9e","8bd7c5"),
"astral_alloy":("ingot","48405d","807398","b8a5d2")
}
for id,(shape,*c) in special.items():draw(id,shapes[shape],c)
# Bait, line, bobber and crate designs read as their actual object.
materials={"wood":("60432d","99704a","cfac79"),"iron":("606367","a6afb2","e2e4dd"),"gold":("855b28","c79a40","f4d77c"),"diamond":("286c71","56bdb6","b2e9dc"),"copper":("854f39","be805b","e7b08a"),"abyssal":("45446d","7778a0","b0acd0"),"celestial":("675384","9e8bc5","e1ceec"),"champion":("7a613a","bfa066","e5cd8a"),"crystal":("4f7892","8db9c9","d5e9e9")}
def colors(id):
 for k,p in materials.items():
  if k in id:return p
 return ("605443","a29979","d4c8a7")
for p in ITEM.glob("*.png"):
 id=p.stem
 if id in special:continue
 if id.endswith("_crate"):draw(id,shapes["crate"],colors(id))
 elif id.endswith("_hook"):draw(id,shapes["hook"],colors(id))
 elif id.endswith(("_line","_reel")):draw(id,shapes["spool"],colors(id))
 elif id.endswith("_bobber"):draw(id,shapes["bobber"],colors(id))
 elif id in ("earthworm","glow_worm","maggot"):draw(id,shapes["worm"],{"earthworm":("6f3f39","ae7161","d49b7b"),"glow_worm":("55743c","89ad59","d3e6a3"),"maggot":("8c7958","c3ae85","e4d7b4")}[id])
 elif id=="shrimp_bait":draw(id,shapes["shrimp"],("814c3c","ce8970","f0c2a4"))
 elif id in ("bread_crumbs","insect_bait","golden_bait","frozen_bait","molten_bait","void_bait","cosmic_bait","primordial_bait"):
  draw(id,shapes["crumb"],colors(id) if id!="molten_bait" else ("8a3c2b","d2773f","ffcc72"))
 elif id in ("silver_coin","golden_coin"):draw(id,shapes["coin"],materials["iron" if id=="silver_coin" else "gold"])
# Material-aware worn armor repaint: clean shapes on the existing UVs, no resizing.
for p in (AS/"textures/models/armor").glob("*.png"):
 im=Image.open(p).convert("RGBA");px=im.load()
 for y in range(im.height):
  for x in range(im.width):
   r,g,b,a=px[x,y]
   if a and (x+y)%11==0 and y%4==0:px[x,y]=(*mix((r,g,b),rgb("e6c982") if "astral" in p.stem else rgb("b3e8d7"),.35),a)
 im.save(p)
# Generate a real contact sheet from the actual assets for review in Actions.
paths=sorted(ITEM.glob("*.png"))
w=12*96;h=((len(paths)+11)//12)*78
sheet=Image.new("RGB",(w,h),(216,216,216));d=ImageDraw.Draw(sheet)
for i,p in enumerate(paths):
 x=(i%12)*96;y=(i//12)*78;im=Image.open(p).convert("RGBA")
 assert im.size==(16,16),p
 icon=im.resize((48,48),Image.Resampling.NEAREST);sheet.paste(icon,(x+24,y+3),icon)
 words=p.stem.split("_");lines=[""]
 for word in words:
  if len(lines[-1])+len(word)>14 and lines[-1]:lines.append("")
  lines[-1]+=(" " if lines[-1] else "")+word
 for j,line in enumerate(lines[:2]):d.text((x+3,y+52+j*10),line,fill=(32,32,32))
sheet.save("frontier-textures.png")
print("Rendered actual contact sheet:",len(paths),"native-resolution sprites.")
