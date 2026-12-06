from pathlib import Path
import re,json
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources/data/fishingfrontier"
HP=[80,110,150,210,260,320,380,520]
def edit(name,fn):
    p=J/name;p.write_text(fn(p.read_text()),encoding="utf-8")
def rep(s,a,b):
    if a not in s:raise RuntimeError("Missing balance anchor: "+a[:120])
    return s.replace(a,b,1)
edit("Expansion.java",lambda s:re.sub(r'BOSS_HP=\{[^}]+\}',"BOSS_HP={"+",".join(map(str,HP))+"}",s,count=1))
edit("FrontierBoss.java",lambda s:rep(s,'.add(Attributes.ATTACK_DAMAGE,5+i)','.add(Attributes.ATTACK_DAMAGE,new int[]{7,9,11,13,15,17,19,23}[i])'))
def bosses(s):
    s=rep(s,"static float damage(Run r){return 4+r.id*.85f+r.phase*1.6f;}","static float damage(Run r){return new float[]{7,9,11,13,15,17,19,23}[r.id]+r.phase*2.5f;}")
    s=rep(s,"hit(w,r,p,3+r.id*.65f)","hit(w,r,p,damage(r)*.70f)")
    s=rep(s,"p.position().subtract(r.waveAt).horizontalDistance()-radius)<.75","p.position().subtract(r.waveAt).horizontalDistance()-radius)<.75")
    # Keep dodge windows intact and add existing-save health clamp.
    s=rep(s,"float hp=m.getHealth()/m.getMaxHealth();","if(m.getHealth()>m.getMaxHealth())m.setHealth(m.getMaxHealth());float hp=m.getHealth()/m.getMaxHealth();")
    s=rep(s,"if(killer==null)return;UUID owner=owner(m);","if(killer==null)return;VanillaRewards.boss(w,m,id);UUID owner=owner(m);")
    return s
edit("Bosses.java",bosses)
(J/"VanillaRewards.java").write_text('''package dev.fishingfrontier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.*;
import net.minecraft.world.entity.item.ItemEntity;

final class VanillaRewards {
 static void give(ServerPlayer p,Item item,int count){Profile.give(p,new ItemStack(item,count));}
 static void crate(ServerPlayer p,int tier){
  var rng=p.getRandom();
  switch(tier){
   case 0->{give(p,Items.IRON_NUGGET,3+rng.nextInt(6));give(p,Items.STRING,2+rng.nextInt(4));}
   case 1->{give(p,Items.IRON_INGOT,2+rng.nextInt(4));give(p,Items.LAPIS_LAZULI,3+rng.nextInt(5));}
   case 2->{give(p,Items.GOLD_INGOT,2+rng.nextInt(4));give(p,Items.EMERALD,1+rng.nextInt(3));}
   case 3->{give(p,Items.DIAMOND,1+rng.nextInt(3));give(p,Items.GOLDEN_APPLE,1);}
   case 4->{give(p,Items.PRISMARINE_CRYSTALS,4+rng.nextInt(5));give(p,Items.DIAMOND,2+rng.nextInt(3));if(rng.nextFloat()<.2f)give(p,Items.TRIDENT,1);}
   default->{give(p,Items.DIAMOND,3+rng.nextInt(3));give(p,Items.ENDER_PEARL,2+rng.nextInt(3));if(rng.nextFloat()<.22f)give(p,Items.NETHERITE_SCRAP,1);if(rng.nextFloat()<.12f)give(p,Items.EXPERIENCE_BOTTLE,8);}
  }
 }
 static void drop(ServerLevel w,FrontierBoss m,Item item,int count){
  ItemEntity e=new ItemEntity(w,m.getX(),m.getY()+.5,m.getZ(),new ItemStack(item,count));e.setDefaultPickUpDelay();w.addFreshEntity(e);
 }
 static void boss(ServerLevel w,FrontierBoss m,int id){
  var rng=m.getRandom();
  switch(id){
   case 0->{drop(w,m,Items.IRON_INGOT,4+rng.nextInt(5));drop(w,m,Items.EMERALD,2);}
   case 1->{drop(w,m,Items.GOLD_INGOT,5+rng.nextInt(5));drop(w,m,Items.DIAMOND,1+rng.nextInt(2));}
   case 2->{drop(w,m,Items.DIAMOND,2+rng.nextInt(3));drop(w,m,Items.PACKED_ICE,8);drop(w,m,Items.GOLDEN_APPLE,1);}
   case 3->{drop(w,m,Items.TRIDENT,1);drop(w,m,Items.PRISMARINE_CRYSTALS,8);drop(w,m,Items.DIAMOND,3);}
   case 4->{drop(w,m,Items.NETHERITE_SCRAP,1+rng.nextInt(2));drop(w,m,Items.BLAZE_ROD,4);drop(w,m,Items.GOLD_INGOT,6);}
   case 5->{drop(w,m,Items.SHULKER_SHELL,2+rng.nextInt(3));drop(w,m,Items.ENDER_PEARL,8);drop(w,m,Items.DIAMOND,4);}
   case 6->{drop(w,m,Items.TOTEM_OF_UNDYING,1);drop(w,m,Items.EXPERIENCE_BOTTLE,12);drop(w,m,Items.NETHERITE_SCRAP,2);}
   case 7->{drop(w,m,Items.NETHERITE_INGOT,1);drop(w,m,Items.DIAMOND,8);drop(w,m,Items.HEART_OF_THE_SEA,1);drop(w,m,Items.ENCHANTED_GOLDEN_APPLE,1);}
  }
 }
}
''',encoding="utf-8")
edit("FrontierItem.java",lambda s:rep(s,'Profile.coins(s,50*(crate+1)*(crate+1));','Profile.coins(s,50*(crate+1)*(crate+1));VanillaRewards.crate(s,crate);'))
# Vanilla items are additional independent rolls, not replacements for modded loot.
for p in (RES/"loot_table/chests").glob("*.json"):
    name=p.stem
    tier=0 if name in ("fishing_outpost","abandoned_cabin","river_guardian_grove") else 1 if name in ("phantom_shipyard","frostjaw_glacier","frozen_shrine") else 3 if name in ("leviathan_throne","temple_of_the_seven_seas") else 2
    table=json.loads(p.read_text())
    vanilla=[("iron_ingot",8,1,5),("gold_ingot",6,1,4),("emerald",5,1,3),("golden_apple",2,1,1)]
    if tier>=1:vanilla += [("diamond",3,1,2),("experience_bottle",4,2,6)]
    if tier>=2:vanilla += [("ender_pearl",4,1,3),("amethyst_shard",5,2,6),("netherite_scrap",1,1,1)]
    if tier==3:vanilla += [("heart_of_the_sea",2,1,1),("enchanted_golden_apple",1,1,1)]
    entries=[{"type":"minecraft:item","name":"minecraft:"+id,"weight":weight,"functions":[{"function":"minecraft:set_count","count":{"type":"minecraft:uniform","min":lo,"max":hi}}]} for id,weight,lo,hi in vanilla]
    table["pools"].append({"rolls":2+tier,"entries":entries})
    p.write_text(json.dumps(table,indent=2))
print("Reduced all eight boss health values; increased damage; added tiered vanilla treasure and boss rewards.")
