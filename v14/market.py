from pathlib import Path
import json,re
J=Path("FishingFrontier-Expanded-source/src/main/java/dev/fishingfrontier")
def edit(n,fn):
 p=J/(n+".java");p.write_text(fn(p.read_text()))
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
prices={}
for n,ids in [(5,"cod salmon"),(8,"tropical_fish pufferfish"),(2,"kelp dried_kelp seagrass lily_pad stick string bone rotten_flesh leather feather ink_sac"),(3,"clay_ball flint copper_ingot coal charcoal sugar_cane paper wheat potato carrot beetroot apple"),(5,"iron_ingot redstone lapis_lazuli quartz amethyst_shard slime_ball glow_ink_sac prismarine_shard"),(7,"gold_ingot prismarine_crystals glowstone_dust magma_cream blaze_powder"),(10,"emerald ender_pearl blaze_rod phantom_membrane"),(20,"nautilus_shell experience_bottle"),(30,"diamond ghast_tear rabbit_foot"),(35,"name_tag saddle"),(50,"heart_of_the_sea"),(80,"netherite_scrap echo_shard shulker_shell")]:
 for id in ids.split():prices["minecraft:"+id]=n
for id,n in {"fish_scales":4,"golden_scale":14,"frozen_crystal":22,"molten_core":30,"abyssal_pearl":35,"celestial_fragment":50,"leviathan_scale":75,"wooden_crate":20,"iron_crate":35,"golden_crate":55,"diamond_crate":80,"abyssal_crate":110,"celestial_crate":160,"champions_crate":180,"tideforged_ingot":25,"astral_alloy":75}.items():prices["fishingfrontier:"+id]=n
entries=",\n".join("Map.entry("+json.dumps(k)+","+str(v)+")" for k,v in prices.items())
(J/"MarketSales.java").write_text('''package dev.fishingfrontier;
import java.util.Map;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.network.chat.Component;
final class MarketSales {
 static final Map<String,Integer> PRICES=Map.ofEntries(
'''+entries+''');
 static String key(ItemStack st){return BuiltInRegistries.ITEM.getKey(st.getItem()).toString();}
 static boolean fish(ItemStack st){return st.getItem() instanceof FishItem||java.util.Set.of("minecraft:cod","minecraft:salmon","minecraft:tropical_fish","minecraft:pufferfish").contains(key(st));}
 static int price(ItemStack st){return st.getItem() instanceof FishItem?Profile.price(st):PRICES.getOrDefault(key(st),0);}
 static void sell(ServerPlayer p,boolean held){
  long total=0;int count=0;
  if(held){
   ItemStack st=p.getMainHandItem();int value=price(st);
   if(value>0&&!st.isEmpty()){count=st.getCount();total=(long)value*count;st.shrink(count);}
  }else for(int i=0;i<36;i++){
   ItemStack st=p.getInventory().getItem(i);
   if(!fish(st)||st.isEmpty())continue;int value=price(st);
   if(value<=0)continue;count+=st.getCount();total+=(long)value*st.getCount();p.getInventory().setItem(i,ItemStack.EMPTY);
  }
  if(count==0){p.sendSystemMessage(Component.literal(held?"Hold a supported material, treasure or fish in your main hand.":"No saleable fish in your inventory."));return;}
  double multiplier=1+(Profile.perk(p,1)>=2?.10:0)+(Profile.perk(p,1)>=8?.25:0);
  int paid=(int)Math.min(Integer.MAX_VALUE,Math.round(total*multiplier));
  Profile.coins(p,paid);p.getInventory().setChanged();
  p.sendSystemMessage(Component.literal("Sold "+count+" items for "+paid+" coins."));
 }
}
''')
edit("Journal",lambda s:rep(s,'if(cmd.equals("sell"))Profile.sell(p);','if(cmd.equals("sell"))MarketSales.sell(p,false);else if(cmd.equals("sellheld"))MarketSales.sell(p,true);'))
edit("StationAccess",lambda s:rep(s,'cmd.equals("sell")||cmd.matches','(cmd.equals("sell")||cmd.equals("sellheld"))||cmd.matches'))
def client(s):
 s=rep(s,'button(g,"Sell all Frontier fish",x+10,top,w-20,19,true,mx,my);','button(g,"Sell all fish",x+10,top,(w-24)/2,19,true,mx,my);button(g,"Sell held stack",x+14+(w-24)/2,top,(w-24)/2,19,true,mx,my);')
 s=rep(s,'if(hit(mx,my,x+10,top,w-20,19)){action("sell");return true;}','if(hit(mx,my,x+10,top,(w-24)/2,19)){action("sell");return true;}if(hit(mx,my,x+14+(w-24)/2,top,(w-24)/2,19)){action("sellheld");return true;}')
 return s
edit("FrontierClient",client)
# Rotating quests; use real cumulative catch counters, reset baselines
# before recording a catch, and keep completion server-side.
(J/"QuestProgress.java").write_text('''package dev.fishingfrontier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.network.chat.Component;
final class QuestProgress {
 static String[] KEYS={"catches","rareCatches","qualityCatches","riverCatches","oceanCatches","treasures"};
 static String[] LABELS={"fish","uncommon+ fish","quality fish","river fish","ocean fish","crates"};
 static int[] DAILY={12,5,4,6,6,2},WEEKLY={65,25,20,30,30,8};
 static int type(ServerPlayer p,boolean weekly){int d=(int)Journal.day(p);return Math.floorMod(weekly?Math.floorDiv(d,7)+2:d,KEYS.length);}
 static void reset(ServerPlayer p,boolean weekly){
  for(String k:KEYS)Profile.set(p,(weekly?"wbase_":"dbase_")+k,Profile.get(p,k));
 }
 static int goal(ServerPlayer p,boolean weekly){return (weekly?WEEKLY:DAILY)[type(p,weekly)];}
 static int progress(ServerPlayer p,boolean weekly){String k=KEYS[type(p,weekly)];return Math.max(0,Profile.get(p,k)-Profile.get(p,(weekly?"wbase_":"dbase_")+k));}
 static String label(ServerPlayer p,boolean weekly){return progress(p,weekly)+"/"+goal(p,weekly)+" "+LABELS[type(p,weekly)];}
 static void record(ServerPlayer p,Catalog.Fish f,int quality){
  if(f.tier()>=1)add(p,"rareCatches");
  if(quality>=2)add(p,"qualityCatches");
  if(f.habitat().contains("river"))add(p,"riverCatches");
  if(f.habitat().contains("ocean"))add(p,"oceanCatches");
 }
 static void add(ServerPlayer p,String k){Profile.set(p,k,Profile.get(p,k)+1);}
 static void claim(ServerPlayer p,boolean weekly){
  String key=weekly?"weekDone":"questDone";
  if(Profile.get(p,key)!=0){p.sendSystemMessage(Component.literal("Contract already claimed."));return;}
  if(progress(p,weekly)<goal(p,weekly)){p.sendSystemMessage(Component.literal("Contract: "+label(p,weekly)));return;}
  Profile.set(p,key,1);Profile.coins(p,weekly?420:85);Profile.xp(p,weekly?600:100);
  Profile.give(p,weekly?"golden_scale":"fish_scales",weekly?3:2);
  p.sendSystemMessage(Component.literal("Contract completed!"));
 }
}
''')
def quests(s):
 s=rep(s,'Profile.set(p,"questDone",0);','Profile.set(p,"questDone",0);QuestProgress.reset(p,false);')
 s=rep(s,'Profile.set(p,"weekDone",0);','Profile.set(p,"weekDone",0);QuestProgress.reset(p,true);')
 s=rep(s,'String.valueOf(Math.max(0,Profile.get(p,"catches")-Profile.get(p,"questStart")))','QuestProgress.label(p,false)')
 s=rep(s,'String.valueOf(Math.max(0,Profile.get(p,"catches")-Profile.get(p,"weekStart")))','QuestProgress.label(p,true)')
 i=s.index('else if(cmd.equals("daily")');j=s.index('else if(cmd.equals("collection"))',i)
 s=s[:i]+'else if(cmd.equals("daily"))QuestProgress.claim(p,false);else if(cmd.equals("weekly"))QuestProgress.claim(p,true);'+s[j:]
 return s
edit("Journal",quests)
edit("CatchRewards",lambda s:rep(s,'Journal.ensureDaily(p);Profile.record(p,f,kg);','Journal.ensureDaily(p);Profile.record(p,f,kg);QuestProgress.record(p,f,quality);'))
edit("FrontierClient",lambda s:rep(rep(s,'"Daily: "+state[8]+" / 10 catches"','"Daily: "+state[8]+(state[9].equals("1")?" (claimed)":"")'),'"Weekly: "+state[10]+" / 100 catches"','"Weekly: "+state[10]+(state[11].equals("1")?" (claimed)":"")'))
print("Added market held-stack sales and rotating daily/weekly contracts.")
