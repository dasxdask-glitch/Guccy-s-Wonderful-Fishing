from pathlib import Path
import re,hashlib
from PIL import Image,ImageDraw
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
J=F/"src/main/java/dev/fishingfrontier";BJ=B/"src/main/java/dev/frontierbosses"
def edit(p,fn):p.write_text(fn(p.read_text()))
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
(J/"LureEffects.java").write_text('''package dev.fishingfrontier;
import net.minecraft.world.item.ItemStack;
final class LureEffects {
 static String installed(ItemStack rod){return Profile.attached(rod,"lure");}
 static int luck(ItemStack rod){return switch(installed(rod)){
  case "spinner_lure"->6;case "spoon_lure"->8;case "crystal_jig"->12;default->0;};}
 static int xp(ItemStack rod,int base){return installed(rod).equals("spinner_lure")?base+Math.max(1,base/4):base;}
 static float treasure(ItemStack rod){return installed(rod).equals("spoon_lure")?.015f:0;}
 static int quality(ItemStack rod,int roll){return installed(rod).equals("crystal_jig")?Math.min(99,roll+15):roll;}
 static String description(String id){return switch(id){
  case "spinner_lure"->"+25% fishing XP | +6 catch luck";
  case "spoon_lure"->"+1.5 percentage points treasure chance | +8 luck";
  case "crystal_jig"->"+15 quality roll | +12 catch luck";
  default->"No lure installed";};}
}
''')
for name in ("FishingEvents","SpecialFishing"):
 p=J/(name+".java");s=p.read_text()
 s,n=re.subn(r'Profile\.attachment\((held|q\.stack),"lure",Expansion\.LURES\)\*6',r'LureEffects.luck(\1)',s)
 assert n>=1,name
 p.write_text(s)
p=J/"CatchRewards.java";s=p.read_text()
s=rep(s,"Progression.quality(rng.nextInt(100))","Progression.quality(LureEffects.quality(rod,rng.nextInt(100)))")
s=rep(s,"Profile.xp(p,f.xp()*3)","Profile.xp(p,LureEffects.xp(rod,f.xp()*3))")
s=rep(s,".025f+Profile.perk(p,1)*.003f",".025f+Profile.perk(p,1)*.003f+LureEffects.treasure(rod)")
p.write_text(s)
p=J/"ItemDescriptions.java";s=p.read_text()
for old,new in [
("Install in a Tackle Box. Adds 6 to a rod's catch luck.","Install in a Tackle Box. +25% fishing XP and +6 catch luck."),
("Install in a Tackle Box. Adds 12 to a rod's catch luck.","Install in a Tackle Box. +1.5 percentage points treasure chance and +8 catch luck."),
("Install in a Tackle Box. Adds 18 to a rod's catch luck.","Install in a Tackle Box. +15 to fish quality rolls and +12 catch luck.")]:s=rep(s,old,new)
s=rep(s,'  if(note!=null)lines.add','  if(st.getItem() instanceof FrontierRod&&!LureEffects.installed(st).isEmpty())lines.add(Component.literal(LureEffects.description(LureEffects.installed(st))).withStyle(ChatFormatting.AQUA));\n  if(note!=null)lines.add')
p.write_text(s)
# The player sees each lure's effect in the tackle menu before installation.
p=J/"FrontierClient.java";s=p.read_text()
s=rep(s,'txt(g,Expansion.title(r.id())+" ("+r.slot()+")",31,y+5,WHITE);','txt(g,Expansion.title(r.id())+" ("+r.slot()+")",31,y+2,WHITE);if(r.slot().equals("lure"))txt(g,LureEffects.description(r.id()),31,y+11,MUTED);')
p.write_text(s)
# Nerf active boss reward buffs and shared cooldown. No boss HP/attack changes.
p=BJ/"BossRewardItem.java";s=p.read_text()
spec={
"guardian_scale":("Water Breathing for 20 seconds","WATER_BREATHING",400,0),
"captains_hook":("Swiftness I for 10 seconds","MOVEMENT_SPEED",200,0),
"frostjaw_fang":("Resistance I for 6 seconds","DAMAGE_RESISTANCE",120,0),
"abyssal_crown":("Conduit Power for 15 seconds","CONDUIT_POWER",300,0),
"infernal_essence":("Fire Resistance for 15 seconds","FIRE_RESISTANCE",300,0),
"void_lantern":("Slow Falling for 15 seconds","SLOW_FALLING",300,0),
"chrono_core":("Haste I for 12 seconds","DIG_SPEED",240,0),
"primordial_essence":("Regeneration I for 8 seconds","REGENERATION",160,0),
"leviathan_scale":("Resistance I for 8 seconds","DAMAGE_RESISTANCE",160,0)}
for id,(desc,effect,ticks,amp) in spec.items():
 s,n=re.subn(r'case "'+id+r'"->"[^"]+";',f'case "{id}"->"{desc}";',s,count=1);assert n==1,id
 s,n=re.subn(r'case "'+id+r'"->server\.addEffect\([^;]+;',f'case "{id}"->server.addEffect(new MobEffectInstance(MobEffects.{effect},{ticks},{amp}));',s,count=1);assert n==1,id
s=rep(s,'default->"Water Breathing, Resistance and Swiftness for 20 seconds";','default->"Resistance I and Swiftness I for 8 seconds";')
s=rep(s,'default->{server.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING,400,0));server.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,400,0));server.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,400,0));}','default->{server.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,160,0));server.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,160,0));}')
s=s.replace(",1800)",",3600)").replace("90-second cooldown","180-second cooldown")
p.write_text(s)
# Original native-pixel art: stamped metal coins and a hinged leather tackle case.
A=F/"src/main/resources/assets/fishingfrontier/textures/item"
fish={row.split()[0] for row in Path("overhaul/art.py").read_text().split('DATA="""',1)[1].split('"""',1)[0].strip().splitlines()}
before={id:hashlib.sha256((A/(id+".png")).read_bytes()).hexdigest() for id in fish}
def sprite(rows,colors):
 im=Image.new("RGBA",(16,16));px=im.load()
 for y,row in enumerate(rows):
  assert len(row)==16,(y,row)
  for x,k in enumerate(row):
   if k!=".":px[x,y]=(*bytes.fromhex(colors[k]),255)
 return im
coin=[
"................",
"......OOOO......",
"....OOHHHBOO....",
"...OHCCCCCBSO...",
"..OHCCBBCCBSSO..",
"..OHCBHHBCBSSO..",
".OHCBHCCSBCBSSO.",
".OHCBHCHSBCBSSO.",
".OHCBHCCSBCBSSO.",
".OHCBSSSSBCBSSO.",
"..OBCBBBBCCSSO..",
"..OSCCCCCCBSSO..",
"...OSSBBSSSOO...",
"....OOOOOOOO....",
"................",
"................"]
for p in A.glob("*coin*.png"):
 gold="gold" in p.stem
 c={"O":"65401c","H":"ffe49a","C":"e7bb55","B":"b88a35","S":"90632b"} if gold else {"O":"40454a","H":"f2f4ed","C":"c2c8c8","B":"969d9f","S":"696e75"}
 sprite(coin,c).save(p)
box=[
"................",
"......OOOO......",
".....OHBBSO.....",
".....OO..OO.....",
"...OOOOOOOOOO...",
"..OHCCCCCCBBSO..",
".OHCCCCCCCCBSSO.",
".OHBOOOOOOOOSSO.",
".OHBCBGGBCBBSSO.",
".OHBCBGGBCBBSSO.",
".OHBCBOOBCBBSSO.",
".OHBCCCCCCBBSSO.",
".OSBBBBBBBBSSSO.",
"..OOOOOOOOOOOO..",
"................",
"................"]
sprite(box,{"O":"42342a","H":"d7b283","C":"a47b52","B":"816141","S":"594739","G":"d7ca9a"}).save(A/"tackle_box.png")
assert before=={id:hashlib.sha256((A/(id+".png")).read_bytes()).hexdigest() for id in fish}
for root in (F,B):
 p=root/"build.gradle";p.write_text(p.read_text().replace("version = '1.1.0'","version = '1.1.1'"))
 p=root/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(p.read_text().replace('version="1.1.0"','version="1.1.1"'))
# Refresh the actual contact sheets.
scope={"Image":Image,"ImageDraw":ImageDraw}
src=Path("v13/art.py").read_text()
exec("def preview("+src.split("def preview(",1)[1].split("preview(sorted",1)[0],scope)
preview=scope["preview"]
preview(sorted(A.glob("*.png")),"fishing-frontier-textures.png")
preview([p for p in sorted(A.glob("*.png")) if p.stem not in fish and not p.stem.endswith(("_trophy","_charm"))],"frontier-equipment-and-materials.png")
print("Distinct installed lure bonuses, reduced boss talisman powers, native coin and tackle box art.")
