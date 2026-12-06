from pathlib import Path
import re,json,shutil
ROOT=Path("FishingFrontier-Expanded-source"); J=ROOT/"src/main/java/dev/fishingfrontier"; R=ROOT/"src/main/resources"; D=R/"data/fishingfrontier"; A=R/"assets/fishingfrontier"
ARENAS="river_guardian_grove phantom_shipyard frostjaw_glacier drowned_king_palace magma_forge void_angler_vault timekeeper_citadel leviathan_throne".split()
EXPLORATION="fishing_outpost abandoned_cabin sunken_sanctuary frozen_shrine astral_observatory temple_of_the_seven_seas".split()
# Retain old registry entries as invisible inert compatibility items, so old saves
# can load without missing-item crashes. No new acquisition of old boss relics.
MOVED=set("mossy_idol cursed_anchor frozen_relic abyssal_sigil molten_heart astral_pearl broken_hourglass heart_of_the_seven_seas guardian_scale frostjaw_fang abyssal_crown infernal_essence void_lantern chrono_core primordial_essence leviathan_trophy crown_of_the_seven_seas".split())
def edit(name,fn):
 p=J/(name+".java");s=p.read_text();p.write_text(fn(s))
def fix_main(s):
 s=s.replace("FrontierBoss.register(modBus);","")
 s=re.sub(r'^\s*NeoForge\.EVENT_BUS\.addListener\(Bosses::(?:tick|death)\);\n','\n',s,flags=re.M)
 return s
edit("FishingFrontier",fix_main)
def exp(s):
 a="public static final Set<String> LEGACY=Set.of("
 assert a in s
 return s.replace(a,a+','.join(json.dumps(x) for x in sorted(MOVED))+",",1)
edit("Expansion",exp)
def items(s):
 s,n=re.subn(r'^ int boss=Expansion\.index\(Expansion\.RELICS,id\);[^\n]*\n','',s,count=1,flags=re.M);assert n==1
 s,n=re.subn(r'int boss=Expansion\.index\(Expansion\.RELICS,id\);if\(boss>=0\)\{[^}]*\}else if\(','if(',s,count=1);assert n==1
 return s
edit("FrontierItem",items)
def catches(s):
 i=s.index("  ServerLevel w=(ServerLevel)p.level();String b=")
 j=s.index('  if(Events.name(w)',i)
 # Leave an optional integration: when the boss module is installed, fishing
 # can occasionally yield its appropriate relic. Look up by registry ID only.
 return s[:i]+'''  ServerLevel w=(ServerLevel)p.level();String b=w.getBiome(pos).unwrapKey().map(k->k.location().getPath()).orElse("");
  int id=w.dimension().equals(Level.NETHER)?4:w.dimension().equals(Level.END)?5:b.contains("swamp")?1:b.contains("frozen")||b.contains("snow")?2:b.contains("deep_ocean")?3:0;
  if(rng.nextFloat()<.055f+Profile.perk(p,1)*.003f&&Profile.level(p)>=Expansion.BOSS_LEVEL[id])optionalRelic(p,Expansion.RELICS[id]);
  if(rng.nextFloat()<.012f&&Profile.level(p)>=Expansion.BOSS_LEVEL[6])optionalRelic(p,Expansion.RELICS[6]);
'''+s[j:s.rfind("}")]+''' static void optionalRelic(ServerPlayer p,String id){
  var key=net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("frontierbosses",id);
  var registry=net.minecraft.core.registries.BuiltInRegistries.ITEM;
  if(registry.containsKey(key))Profile.give(p,new ItemStack(registry.get(key)));
 }
}
'''
edit("CatchRewards",catches)
for name in ["FishingEvents","SpecialFishing"]:
 edit(name,lambda s:s.replace('Profile.get(p,"boss7")>0','Profile.level(p)>=28'))
edit("Journal",lambda s:s.replace('Profile.get(p,"boss7")>0','Profile.discovered(p)>=40').replace('i==5?"crown_of_the_seven_seas"','i==5?"champions_crate"'))
# Keep the old altar registered but hide it and make it inert. Remove boss tab access.
edit("Expansion",lambda s:s.replace('LEGACY=Set.of(','LEGACY=Set.of("relic_altar",',1))
edit("StationBlock",lambda s:s.replace('"fishing_quest_board","relic_altar","research_table"->StationAccess.station','"fishing_quest_board","research_table"->StationAccess.station'))
# If an old altar is right-clicked, fall back to the existing default behavior.
edit("FrontierClient",lambda s:s.replace('case "relic_altar"->new int[]{4};','case "relic_altar"->new int[]{0,1};'))
# Preserve fishing crates' vanilla loot, remove the boss loot routines.
edit("VanillaRewards",lambda s:s[:s.index(" static void drop(")]+"}\n")
for name in ["FrontierBoss","Bosses","BossRenderer","BossMusic","AttackAudio","ArenaRitual"]:(J/(name+".java")).unlink()
# Keep independent safe structure locator for fishing outposts and other exploration structures.
edit("StructureSearch",lambda s:re.sub(r'Set<String> IDS\s*=\s*Set.of\([^;]+\);',"Set<String> IDS=Set.of("+','.join(json.dumps(x) for x in EXPLORATION)+");",s,count=1))
for id in ARENAS:
 for folder,ext in [("worldgen/structure",".json"),("worldgen/structure_set",".json"),("worldgen/template_pool",".json"),("tags/worldgen/biome/has_structure",".json"),("loot_table/chests",".json"),("structure",".nbt")]:
  (D/folder/(id+ext)).unlink(missing_ok=True)
for path in [A/"sounds",A/"textures/entity"]:
 if path.exists():shutil.rmtree(path)
(A/"sounds.json").unlink(missing_ok=True)
# Rewrite endgame rod recipes with fishing-only materials.
def recipe(id,ingredients):
 (D/"recipe"/(id+".json")).write_text(json.dumps({"type":"minecraft:crafting_shapeless","category":"misc","ingredients":[{"item":x if ":" in x else "fishingfrontier:"+x} for x in ingredients],"result":{"id":"fishingfrontier:"+id,"count":1}},indent=2))
for p in (D/"recipe").glob("*.json"):
 s=p.read_text()
 if p.stem in MOVED or p.stem=="relic_altar" or any('"fishingfrontier:'+id+'"' in s for id in MOVED):p.unlink()
recipe("abyssal_fishing_rod",["netherite_fishing_rod","abyssal_pearl","abyssal_pearl","golden_scale"])
recipe("celestial_fishing_rod",["abyssal_fishing_rod","celestial_fragment","celestial_fragment","minecraft:ender_pearl"])
recipe("primordial_fishing_rod",["celestial_fishing_rod","leviathan_scale","celestial_fragment","minecraft:netherite_ingot"])
recipe("captains_hook",["minecraft:iron_ingot","golden_scale","abyssal_pearl"])
recipe("leviathan_scale",["abyssal_pearl","celestial_fragment","golden_scale"])
# Remove old boss requirements from the reward/crafting pool, retain old textures for compatibility.
for p in (D/"loot_table").rglob("*.json"):
 s=p.read_text()
 for id in MOVED:s=s.replace('"fishingfrontier:'+id+'"','"fishingfrontier:golden_scale"')
 p.write_text(s)
g=ROOT/"build.gradle";g.write_text(g.read_text().replace("version = '0.10.0'","version = '1.0.0'"))
t=R/"META-INF/neoforge.mods.toml";t.write_text(t.read_text().replace('version="0.10.0"','version="1.0.0"').replace("Fishing Frontier: Expanded","Fishing Frontier"))
# Both locators expose clickable, permission-checked, confirmed coordinates.
for directory in [J,Path("FrontierBosses-source/src/main/java/dev/frontierbosses")]:
 p=directory/"ArenaLocator.java";s=p.read_text()
 s=s.replace('import net.minecraft.network.chat.Component;','import net.minecraft.network.chat.Component;\nimport net.minecraft.network.chat.ClickEvent;\nimport net.minecraft.network.chat.HoverEvent;\nimport net.minecraft.ChatFormatting;')
 i=s.index("  if(!job.relic){",s.index(" static void finish("));j=s.index("  String[] compass=",i)
 s=s[:i]+'''  if(!job.relic){
   String xyz=pos.getX()+" "+pos.getY()+" "+pos.getZ();
   var coords=Component.literal("["+pos.getX()+", "+pos.getY()+", "+pos.getZ()+"]").withStyle(ChatFormatting.GREEN);
   if(target.verified()&&p.hasPermissions(2)){
    String cmd="/execute in "+job.world.dimension().location()+" run tp @s "+xyz;
    coords.withStyle(style->style.withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND,cmd)).withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT,Component.literal("Click to teleport"))).withUnderlined(true));
   }
   p.sendSystemMessage(Component.literal("The nearest "+job.label+" is at ").append(coords).append(Component.literal(" ("+Math.round(d)+" blocks away)")));return;
  }
'''+s[j:]
 p.write_text(s)
# The fishing JAR has its own independent fresh-world smoke test, using the
# already-tested physical marker verification algorithm.
edit("WorldgenSmoke",lambda s:s.replace("phantom_shipyard","fishing_outpost").replace("Phantom Shipyard","Fishing Outpost"))
# Reuse this test for an optional simultaneous-installation check.
g=ROOT/"build.gradle"
with g.open("a") as f:
 f.write('\nif (System.getenv("FRONTIER_COMBINED_SMOKE") == "1") { dependencies { runtimeOnly files("../FrontierBosses-source/build/libs/frontierbosses-1.0.0.jar") } }\n')
print("Fishing module separated. Both locators now show confirmed, clickable coordinates for players with teleport permission.")
