from pathlib import Path
import shutil,json,re
from PIL import Image,ImageDraw
ROOT=Path("FishingFrontier-Expanded-source"); B=Path("FrontierBosses-source")
FJ=ROOT/"src/main/java/dev/fishingfrontier"; FR=ROOT/"src/main/resources"
FA=FR/"assets/fishingfrontier";FD=FR/"data/fishingfrontier"
BJ=B/"src/main/java/dev/frontierbosses";BA=B/"src/main/resources/assets/frontierbosses";BD=B/"src/main/resources/data/frontierbosses"
ARENAS="river_guardian_grove phantom_shipyard frostjaw_glacier drowned_king_palace magma_forge void_angler_vault timekeeper_citadel leviathan_throne".split()
BOSSES="river_guardian sunken_captain frostjaw drowned_king magma_colossus void_angler timekeeper primordial_leviathan".split()
RELICS="mossy_idol cursed_anchor frozen_relic abyssal_sigil molten_heart astral_pearl broken_hourglass heart_of_the_seven_seas".split()
DROPS="guardian_scale captains_hook frostjaw_fang abyssal_crown infernal_essence void_lantern chrono_core primordial_essence".split()
TROPHIES=[x+"_trophy" for x in BOSSES[:-1]]+["leviathan_trophy"]
ITEMS=set(RELICS+DROPS+["leviathan_scale","leviathan_trophy","crown_of_the_seven_seas"])
CODE="FrontierBoss Bosses BossRenderer BossMusic AttackAudio ArenaLocator ArenaRitual StructureSearch SafeLocate WorldgenSmoke VanillaRewards".split()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
def js(p,d):write(p,json.dumps(d,indent=2))
def ns(s):return s.replace("fishingfrontier","frontierbosses").replace("FishingFrontier","FrontierBosses")
def copy(p,q):q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
def edit(p,fn):write(p,fn(p.read_text()))
def literal(xs):return ",".join(json.dumps(x) for x in xs)
for name in ["gradle.properties","settings.gradle","build.gradle"]:copy(ROOT/name,B/name)
edit(B/"settings.gradle",ns)
edit(B/"build.gradle",lambda s:ns(s.split("\nrepositories {")[0]).replace("version = '0.10.0'","version = '1.0.0'"))
s=(FR/"META-INF/neoforge.mods.toml").read_text()
s=re.sub(r'\[\[dependencies\.fishingfrontier\]\]\s*\nmodId="curios"[\s\S]*?(?=\[\[|\Z)','',s)
assert 'modId="curios"' not in s
s=ns(s).replace('version="0.10.0"','version="1.0.0"')
s=re.sub(r'displayName="[^"]*"','displayName="Frontier Bosses"',s);s=re.sub(r'description="[^"]*"','description="Standalone arena boss encounters."',s)
write(B/"src/main/resources/META-INF/neoforge.mods.toml",s)
for name in CODE:write(BJ/(name+".java"),ns((FJ/(name+".java")).read_text()))
for id in ARENAS:
 for folder in ["worldgen/structure","worldgen/structure_set","worldgen/template_pool","tags/worldgen/biome/has_structure","loot_table/chests"]:
  write(BD/folder/(id+".json"),ns((FD/folder/(id+".json")).read_text()))
 copy(FD/"structure"/(id+".nbt"),BD/"structure"/(id+".nbt"))
for id in ITEMS:
 copy(FA/"textures/item"/(id+".png"),BA/"textures/item"/(id+".png"))
 js(BA/"models/item"/(id+".json"),{"parent":"minecraft:item/generated","textures":{"layer0":"frontierbosses:item/"+id}})
for sub in ["textures/entity","sounds"]:shutil.copytree(FA/sub,BA/sub)
write(BA/"sounds.json",ns((FA/"sounds.json").read_text()))
for id,drop in zip(TROPHIES[:-1],DROPS):
 im=Image.new("RGBA",(16,16));small=Image.open(BA/"textures/item"/(drop+".png")).convert("RGBA").resize((11,11),Image.Resampling.NEAREST);im.alpha_composite(small,(2,0));d=ImageDraw.Draw(im)
 d.rectangle((6,10,9,12),fill=(83,59,38,255));d.rectangle((4,12,11,13),fill=(157,123,74,255));d.rectangle((3,14,12,14),fill=(66,47,38,255));im.save(BA/"textures/item"/(id+".png"))
 js(BA/"models/item"/(id+".json"),{"parent":"minecraft:item/generated","textures":{"layer0":"frontierbosses:item/"+id}})
lang=json.loads((FA/"lang/en_us.json").read_text());lang={ns(k):v for k,v in lang.items() if k.startswith("entity.fishingfrontier.") or k.startswith("item.fishingfrontier.") and k.split(".")[-1] in ITEMS}
for id in TROPHIES:lang["item.frontierbosses."+id]=id.replace("_"," ").title()
lang["itemGroup.frontierbosses"]="Frontier Bosses";js(BA/"lang/en_us.json",lang)
old=(FJ/"Expansion.java").read_text()
lines=[re.search(r'public static final [^;\n]+ '+name+r'=\{[^;]+\};',old).group() for name in ["RELICS","DROPS","BOSSES","BOSS_HP"]]
lines += [re.search(r'public static [^\n]+ '+name+r'\([^\n]+',old).group() for name in ["title","index"]]
lines.append("public static final String[] TROPHIES={"+literal(TROPHIES)+"};")
write(BJ/"Expansion.java","package dev.frontierbosses;\nimport java.util.*;\nfinal class Expansion {\n"+"\n".join(lines)+"\n}\n")
offer="prismarine_shard gold_ingot packed_ice prismarine_crystals blaze_rod ender_pearl amethyst_shard echo_shard".split()
offer=["minecraft:"+x for x in offer]
edit(BJ/"ArenaRitual.java",lambda s:re.sub(r'String\[\] MATERIALS=\{[^}]+\}',"String[] MATERIALS={"+literal(offer)+"}",s,count=1).replace("FrontierItem relic","RelicItem relic").replace("ForgedGear.count","FrontierBosses.count").replace("Expansion.title(MATERIALS[id])","Expansion.title(MATERIALS[id].replace(\"minecraft:\",\"\"))"))
p=BJ/"Bosses.java";s=p.read_text();i=s.index("  for(ServerPlayer p:w.players()){if(p.distanceToSqr(m)>32*32)",s.index(" static void death("));j=s.index("\n }",i)
s=s[:i]+'''  VanillaRewards.drop(w,m,FrontierBosses.item(Expansion.DROPS[id]),1);
  VanillaRewards.drop(w,m,FrontierBosses.item(Expansion.TROPHIES[id]),1);
  if(id==7)VanillaRewards.drop(w,m,FrontierBosses.item("leviathan_scale"),1);
  killer.giveExperiencePoints(50*(id+1));say(killer,"Victory: "+Expansion.BOSSES[id]+"!");
'''+s[j:];write(p,s)
edit(BJ/"VanillaRewards.java",lambda s:s[:s.index(" static void give(")]+s[s.index(" static void drop("):])
edit(BJ/"StructureSearch.java",lambda s:re.sub(r'Set<String> IDS\s*=\s*Set.of\([^;]+\);',"Set<String> IDS=Set.of("+literal(ARENAS)+");",s,count=1))
edit(BJ/"SafeLocate.java",lambda s:s.replace("/frontier locate","/bosses locate"))
def recipe(id,ingredients):js(BD/"recipe"/(id+".json"),{"type":"minecraft:crafting_shapeless","category":"misc","ingredients":[{"item":x} for x in ingredients],"result":{"id":"frontierbosses:"+id,"count":1}})
for id,mat in zip(RELICS[:-1],offer[:-1]):recipe(id,[mat,mat,"minecraft:amethyst_shard","minecraft:compass"])
recipe(RELICS[-1],["frontierbosses:"+d for d in DROPS[:-1]]+["minecraft:heart_of_the_sea"])
recipe("crown_of_the_seven_seas",["frontierbosses:"+d for d in DROPS])
for name in ["FrontierBosses","RelicItem"]:copy(Path("v11")/(name+".java"),BJ/(name+".java"))
print("Created standalone Frontier Bosses source with unique namespace and vanilla offerings.")
