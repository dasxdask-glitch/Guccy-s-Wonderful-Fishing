from pathlib import Path
import json,re
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources"
def edit(name,fn):
    p=J/name
    p.write_text(fn(p.read_text(encoding="utf-8")),encoding="utf-8")
def rep(s,a,b):
    if a not in s:raise RuntimeError("Missing anchor: "+a[:160])
    return s.replace(a,b,1)
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2),encoding="utf-8")
# The minigame implementation, UI, packet handling and commands are removed.
def fishing(s):
    i=s.index('            .then(Commands.literal("practice")')
    j=s.index('    public static void onCatch',i)
    s=s[:i].rstrip()+');\n    }\n'+s[j:]
    i=s.index("        if(rod!=null){")
    j=s.index("        int xp=0;",i)
    s=s[:i]+'''        if(rod!=null){
            Catalog.Fish f=choose(w,pos,Profile.level(p),rod.rod.luck()+Profile.attachment(held,"hook",Expansion.HOOKS)*5+Profile.attachment(held,"bobber",Expansion.BOBBERS)*3+(Profile.bait(p).isEmpty()?0:15)+Profile.perk(p,0)*2,p.getRandom(),Profile.get(p,"boss7")>0);
            if(f!=null){
                int index=-1;
                for(int i=0;i<event.getDrops().size();i++)if(vanillaFish(event.getDrops().get(i))){index=i;break;}
                if(index>=0)event.getDrops().set(index,CatchRewards.rewardFish(p,f,held,pos));
                else if(p.getRandom().nextFloat()<.65f)event.getDrops().add(CatchRewards.rewardFish(p,f,held,pos));
                else Profile.xp(p,12);
                return;
            }
        }
'''+s[j:]
    return s.replace("f.level() <= level","f.level() <= level+8")
edit("FishingEvents.java",fishing)
old=(J/"Encounter.java").read_text()
material=old[old.index(" static String material("):old.index(" static String rollRelic(")]
material=material.replace('case "event"->"essence_of_eternity"','case "event"->"celestial_fragment"')
(J/"CatchRewards.java").write_text('''package dev.fishingfrontier;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
public final class CatchRewards {
 static void tick(PlayerTickEvent.Post e){if(e.getEntity() instanceof ServerPlayer p)SpecialFishing.tick(p);}
 static void logout(PlayerEvent.PlayerLoggedOutEvent e){SpecialFishing.WAIT.remove(e.getEntity().getUUID());}
 static ItemStack rewardFish(ServerPlayer p,Catalog.Fish f,ItemStack rod,BlockPos pos){
  var rng=p.getRandom();int quality=Progression.quality(rng.nextInt(100));float kg=Math.round(f.averageKg()*(.5f+rng.nextFloat()*1.5f)*100)/100f;
  ItemStack result=((FishItem)FishingFrontier.item(f.id())).catchStack(quality,kg);
  if((rod.getItem() instanceof FrontierRod r&&r.rod.id().equals("primordial_fishing_rod")&&rng.nextFloat()<.25)||(Profile.perk(p,0)>=9&&rng.nextFloat()<.1))result.setCount(2);
  Journal.ensureDaily(p);Profile.record(p,f,kg);Profile.xp(p,f.xp()*3);Profile.consumeBait(p,Profile.bait(p));
  if(rng.nextFloat()<.48f+f.tier()*.06f)Profile.give(p,material(f),f.tier()>=3?2:1);
  if(rng.nextFloat()<.075f+Profile.perk(p,1)*.008f){Profile.give(p,Expansion.CRATES[Math.min(5,f.tier())],1);Profile.set(p,"treasures",Profile.get(p,"treasures")+1);}
  ServerLevel w=(ServerLevel)p.level();String b=w.getBiome(pos).unwrapKey().map(k->k.location().getPath()).orElse("");
  int id=w.dimension().equals(Level.NETHER)?4:w.dimension().equals(Level.END)?5:b.contains("swamp")?1:b.contains("frozen")||b.contains("snow")?2:b.contains("deep_ocean")?3:0;
  if(rng.nextFloat()<.055f+Profile.perk(p,1)*.003f&&Profile.level(p)>=Expansion.BOSS_LEVEL[id])Profile.give(p,Expansion.RELICS[id],1);
  if(rng.nextFloat()<.012f&&Profile.level(p)>=Expansion.BOSS_LEVEL[6])Profile.give(p,Expansion.RELICS[6],1);
  if(Events.name(w).equals("Golden Tide"))Profile.coins(p,f.price()/2);
  return result;
 }
'''+material+"}\n")
(J/"Encounter.java").unlink()
(J/"ReelGame.java").unlink()
edit("FishingFrontier.java",lambda s:s.replace("Encounter::","CatchRewards::").replace('CONTENT.values().forEach(x -> output.accept(x.get()))','CONTENT.forEach((id,x) -> {if(!Expansion.LEGACY.contains(id))output.accept(x.get());})').replace('        for (String id : StationBlock.IDS)', '''        for (String id : SeaCharm.IDS) CONTENT.put(id,ITEMS.register(id,()->new SeaCharm(id)));
        for (String id : StationBlock.IDS)'''))
edit("StationBlock.java",lambda s:s.replace("Encounter.material","CatchRewards.material"))
edit("SpecialFishing.java",lambda s:rep(s,'if(Profile.get(p,"classic")==1)Profile.give(p,Encounter.rewardFish(p,f,0,q.stack));else Encounter.begin(p,q.stack,f,q.pos);','Profile.give(p,CatchRewards.rewardFish(p,f,q.stack,q.pos));').replace('nether&&rod.rod.level()<40||end&&rod.rod.level()<80','nether&&rod.rod.level()<15||end&&rod.rod.level()<25'))
def rod(s):
    i=s.index("        if (player instanceof ServerPlayer server && player.fishing")
    j=s.index("        if (player instanceof ServerPlayer server && SpecialFishing",i)
    return (s[:i]+s[j:]).replace('Component.literal("Fishing Level " + rod.level())','Component.literal("Rod tier " + rod.level())').replace('lines.add(Component.literal("Strength: " + rod.strength() + " | Control: " + rod.control()));','').replace('Hold Space to reel in the fishing challenge.','Reel in normally. Better rods increase rare catches.')
edit("FrontierRod.java",rod)
def network(s):
    i=s.index(" static void input(");j=s.index(" static void open(",i)
    return s[:i]+''' static void input(ServerPlayer p,String text){if(text.startsWith("journal|"))Journal.action(p,text.substring(8));}
'''+s[j:]
edit("FrontierNetwork.java",network)
def client(s):
    i=s.index(" static void accept(");j=s.index("\n",i)
    s=s[:i]+''' static void accept(String text){Minecraft mc=Minecraft.getInstance();String[] a=text.split("\\\\|",-1);if(a.length==17&&a[0].equals("journal")){if(mc.screen instanceof JournalScreen j)j.state=a;else mc.setScreen(new JournalScreen(a));}}'''+s[j:]
    i=s.index(" static final class ReelScreen");j=s.index(" static final class JournalScreen",i)
    s=s[:i]+s[j:]
    s=s.replace(',"Classic fishing: "+(state[15].equals("1")?"ON":"OFF")','').replace('i<5;i++){int yy=top+i*24','i<4;i++){int yy=top+i*24').replace('i==4?"Toggle":"Claim"','"Claim"')
    s=s.replace('"prestige","classic"','"prestige"').replace('i<5;i++)if(hit(mx,my,x+w-72','i<4;i++)if(hit(mx,my,x+w-72')
    return s
edit("FrontierClient.java",client)
edit("Journal.java",lambda s:s.replace('else if(cmd.equals("classic"))Profile.set(p,"classic",1-Profile.get(p,"classic"));','').replace('String.valueOf(Profile.get(p,"classic"))','"1"').replace('i==2?"collector_bobber"','i==2?"abyssal_pearl"'))
# Keep old registry IDs for save compatibility, but hide retired items and remove their acquisition recipes.
legacy="""copper_fishing_rod emerald_fishing_rod infernal_fishing_rod glacial_fishing_rod rod_of_eternity bread_crumbs maggot insect_bait shrimp_bait frozen_bait golden_bait cosmic_bait primordial_bait copper_hook golden_hook diamond_hook eternal_hook infernal_hook cotton_line silk_line obsidian_line cosmic_line frostjaw_line copper_bobber golden_bobber lunar_bobber celestial_bobber guardian_bobber collector_bobber fishing_rod_frame basic_fishing_reel reinforced_fishing_reel advanced_fishing_reel enchanted_fishing_reel eternal_fishing_reel royal_abyssal_reel chrono_reel essence_of_eternity bait_station research_table tackle_box fish_bag fishing_compass""".split()
edit("Expansion.java",lambda s:s.replace("    public static final List<String> ITEMS;",'    public static final Set<String> LEGACY=Set.of('+','.join(json.dumps(x) for x in legacy)+');\n    public static final List<String> ITEMS;').replace('{10,20,35,50,60,80,100,100}','{3,5,8,12,16,20,24,28}').replace('"Perfect Reel"','"Master Caster"'))
edit("Progression.java",lambda s:s.replace("return 50 * n * (n + 1);","return 15 * n * (n + 1);"))
edit("Catalog.java",lambda s:re.sub(r'new Rod\("([^"]+)",\s*(\d+),',lambda m:'new Rod("'+m[1]+'",'+str({"wooden_fishing_rod":1,"iron_fishing_rod":3,"golden_fishing_rod":5,"diamond_fishing_rod":8,"netherite_fishing_rod":15,"abyssal_fishing_rod":20,"celestial_fishing_rod":25,"primordial_fishing_rod":30}.get(m[1],int(m[2])))+',',s))
edit("Profile.java",lambda s:s.replace('for(String id:Expansion.BAITS)if(st.is','for(String id:Expansion.BAITS)if(!Expansion.LEGACY.contains(id)&&st.is'))
def shop(s):
    for key,vals in {"SHOP":["earthworm","minnow_bait","glow_worm","molten_bait","void_bait","iron_hook","reinforced_line","crystal_bobber","pearl_of_renewal"],"COST":[10,30,70,120,160,100,200,350,500],"COUNT":[8,8,6,6,6,1,1,1,1],"LEVEL":[1,1,3,5,8,1,2,4,1]}.items():
        s=re.sub(r'('+key+r'=\{)[^}]*\}',lambda m:m[1]+','.join(json.dumps(v) for v in vals)+'}',s,count=1)
    return s
edit("Journal.java",shop)
edit("FrontierItem.java",lambda s:s.replace('Expansion.BAITS[Math.min(12,crate*2)]','new String[]{"earthworm","minnow_bait","glow_worm","molten_bait","void_bait","void_bait"}[crate]').replace('"celestial_fragment","essence_of_eternity"','"celestial_fragment","leviathan_scale"').replace('if(id.equals("fishermans_journal")','if(Expansion.LEGACY.contains(id))return InteractionResultHolder.pass(st);\n if(id.equals("fishermans_journal")',1))
# Direct crafting: no intermediate frames/reels. All recipes use vanilla crafting.
recipes=RES/"data/fishingfrontier/recipe"
for id in legacy:(recipes/(id+".json")).unlink(missing_ok=True)
def recipe(id,ingredients):
    write(recipes/(id+".json"),{"type":"minecraft:crafting_shapeless","category":"misc","ingredients":[{"item":x if ":" in x else "fishingfrontier:"+x} for x in ingredients],"result":{"id":"fishingfrontier:"+id,"count":1}})
recipe("wooden_fishing_rod",["minecraft:fishing_rod","minecraft:stick"])
recipe("iron_fishing_rod",["wooden_fishing_rod","minecraft:iron_ingot","minecraft:iron_ingot","fish_scales"])
recipe("golden_fishing_rod",["iron_fishing_rod","minecraft:gold_ingot","golden_scale"])
recipe("diamond_fishing_rod",["iron_fishing_rod","minecraft:diamond","minecraft:diamond","golden_scale"])
recipe("netherite_fishing_rod",["diamond_fishing_rod","minecraft:netherite_ingot","golden_scale"])
recipe("abyssal_fishing_rod",["netherite_fishing_rod","abyssal_pearl","abyssal_pearl","guardian_scale"])
recipe("celestial_fishing_rod",["abyssal_fishing_rod","celestial_fragment","celestial_fragment","void_lantern"])
recipe("primordial_fishing_rod",["celestial_fishing_rod","primordial_essence","leviathan_scale"])
for id,mat in zip(["mossy_idol","cursed_anchor","frozen_relic","abyssal_sigil","molten_heart","astral_pearl","broken_hourglass"],["fish_scales","golden_scale","frozen_crystal","abyssal_pearl","molten_core","celestial_fragment","golden_scale"]):
    recipe(id,[mat,mat,mat,"minecraft:amethyst_shard" if id!="broken_hourglass" else "minecraft:clock"])
recipe("heart_of_the_seven_seas",["guardian_scale","captains_hook","frostjaw_fang","abyssal_crown","infernal_essence","void_lantern","chrono_core"])
# Three simple reusable, non-consumable gear items made from fished materials.
charms={"tide_charm":["fish_scales","fish_scales","minecraft:amethyst_shard"],"frost_charm":["frozen_crystal","frozen_crystal","minecraft:amethyst_shard"],"abyssal_charm":["abyssal_pearl","abyssal_pearl","minecraft:amethyst_shard"],"star_charm":["celestial_fragment","celestial_fragment","minecraft:amethyst_shard"],"ember_charm":["molten_core","molten_core","minecraft:amethyst_shard"]}
for id,mats in charms.items():
    recipe(id,mats)
    write(RES/"assets/fishingfrontier/models/item"/(id+".json"),{"parent":"minecraft:item/generated","textures":{"layer0":"fishingfrontier:item/"+id}})
lang=RES/"assets/fishingfrontier/lang/en_us.json"
data=json.loads(lang.read_text())
for id in charms:data["item.fishingfrontier."+id]=id.replace("_"," ").title()
write(lang,data)
# Remove any leftover recipes that require retired ingredients, except explicit legacy compatibility in registries.
for path in recipes.glob("*.json"):
    content=path.read_text()
    if any('"fishingfrontier:'+id+'"' in content for id in legacy):path.unlink()
for p in J.glob("*.java"):
    if re.search(r"\b(?:ReelGame|ReelScreen|Encounter)\b",p.read_text()):raise RuntimeError("Remaining minigame reference "+p.name)
g=ROOT/"build.gradle";g.write_text(rep(g.read_text(),"version = '0.3.0'","version = '0.4.0'"))
t=RES/"META-INF/neoforge.mods.toml";t.write_text(rep(t.read_text(),'version="0.3.0"','version="0.4.0"'))
print("Removed minigame; streamlined progression, retired "+str(len(legacy))+" items and added material charms.")
