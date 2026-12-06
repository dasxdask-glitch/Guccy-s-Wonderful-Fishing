from pathlib import Path
import json,re
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
J=F/"src/main/java/dev/fishingfrontier";BJ=B/"src/main/java/dev/frontierbosses"
def edit(p,fn):p.write_text(fn(p.read_text()))
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
# Boss drops become reusable active relics, not passive equipped charms.
# Preserve them when used so the final boss recipe remains obtainable.
(BJ/"BossRewardItem.java").write_text('''package dev.frontierbosses;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.item.*;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.server.level.ServerPlayer;
final class BossRewardItem extends Item {
 final String id;
 BossRewardItem(String id){super(new Properties().stacksTo(1));this.id=id;}
 String effect(){return switch(id){
  case "guardian_scale"->"Water Breathing for 30 seconds";
  case "captains_hook"->"Swiftness II for 15 seconds";
  case "frostjaw_fang"->"Resistance I for 15 seconds";
  case "abyssal_crown"->"Conduit Power for 30 seconds";
  case "infernal_essence"->"Fire Resistance for 30 seconds";
  case "void_lantern"->"Slow Falling for 30 seconds";
  case "chrono_core"->"Haste II for 20 seconds";
  case "primordial_essence"->"Regeneration II for 10 seconds";
  case "leviathan_scale"->"Resistance II for 10 seconds";
  default->"Water Breathing, Resistance and Swiftness for 20 seconds";
 };}
 @Override public InteractionResultHolder<ItemStack> use(Level w,Player p,InteractionHand hand){
  ItemStack st=p.getItemInHand(hand);
  if(p.getCooldowns().isOnCooldown(this))return InteractionResultHolder.fail(st);
  if(p instanceof ServerPlayer server){
   switch(id){
    case "guardian_scale"->server.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING,600,0));
    case "captains_hook"->server.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,300,1));
    case "frostjaw_fang"->server.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,300,0));
    case "abyssal_crown"->server.addEffect(new MobEffectInstance(MobEffects.CONDUIT_POWER,600,0));
    case "infernal_essence"->server.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE,600,0));
    case "void_lantern"->server.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,600,0));
    case "chrono_core"->server.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED,400,1));
    case "primordial_essence"->server.addEffect(new MobEffectInstance(MobEffects.REGENERATION,200,1));
    case "leviathan_scale"->server.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,200,1));
    default->{server.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING,400,0));server.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,400,0));server.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,400,0));}
   }
   for(String drop:Expansion.DROPS)server.getCooldowns().addCooldown(FrontierBosses.item(drop),1800);
   server.getCooldowns().addCooldown(FrontierBosses.item("leviathan_scale"),1800);
   server.getCooldowns().addCooldown(FrontierBosses.item("crown_of_the_seven_seas"),1800);
   server.displayClientMessage(Component.literal(effect()).withStyle(ChatFormatting.AQUA),true);
  }
  return InteractionResultHolder.sidedSuccess(st,w.isClientSide());
 }
 @Override public void appendHoverText(ItemStack st,TooltipContext ctx,List<Component> lines,TooltipFlag flags){
  lines.add(Component.literal("Right-click: "+effect()).withStyle(ChatFormatting.AQUA));
  lines.add(Component.literal("Reusable; shared 90-second cooldown.").withStyle(ChatFormatting.GRAY));
  int i=Expansion.index(Expansion.DROPS,id);
  if(i>=0){lines.add(Component.literal("Reward from "+Expansion.BOSSES[i]+".").withStyle(ChatFormatting.GRAY));
   if(i<7)lines.add(Component.literal("Ingredient: Heart of the Seven Seas.").withStyle(ChatFormatting.GOLD));
   lines.add(Component.literal("Ingredient: Crown of the Seven Seas.").withStyle(ChatFormatting.GOLD));
  }
 }
}
''')
p=BJ/"FrontierBosses.java";s=p.read_text()
s=rep(s,'for(String id:Expansion.DROPS)CONTENT.put(id,ITEMS.register(id,()->new Item(new Item.Properties())));','for(String id:Expansion.DROPS)CONTENT.put(id,ITEMS.register(id,()->new BossRewardItem(id)));')
s=rep(s,'for(String id:new String[]{"leviathan_scale","crown_of_the_seven_seas"})CONTENT.put(id,ITEMS.register(id,()->new Item(new Item.Properties())));','for(String id:new String[]{"leviathan_scale","crown_of_the_seven_seas"})CONTENT.put(id,ITEMS.register(id,()->new BossRewardItem(id)));')
p.write_text(s)
edit(BJ/"RelicItem.java",lambda s:rep(s,'lines.add(Component.literal("Right click to search; "+ArenaLocator.HABITATS[i]));','lines.add(Component.literal("Right-click to find an arena in "+ArenaLocator.HABITATS[i]+".").withStyle(ChatFormatting.GRAY));lines.add(Component.literal("Use again on the central altar with the offering.").withStyle(ChatFormatting.AQUA));lines.add(Component.literal("Each arena can be awakened once.").withStyle(ChatFormatting.GRAY));'))
# ItemTooltipEvent covers plain Item, BlockItem, armor, tools, rods, and
# existing FrontierItem objects without changing the registered item classes.
# Crafting uses generated from the actual recipe JSON, not guessed uses.
R=F/"src/main/resources";D=R/"data/fishingfrontier";A=R/"assets/fishingfrontier"
uses={}
for p in (D/"recipe").glob("*.json"):
 d=json.loads(p.read_text());out=d.get("result",{})
 if not isinstance(out,dict):continue
 result=out.get("id",out.get("item",""))
 if not result:continue
 def walk(v):
  if isinstance(v,dict):
   if isinstance(v.get("item"),str) and v["item"].startswith("fishingfrontier:"):
    id=v["item"].split(":")[-1]
    if result.split(":")[-1]!=id:uses.setdefault(id,set()).add(result.split(":")[-1])
   for x in v.values():walk(x)
  elif isinstance(v,list):
   for x in v:walk(x)
 walk(d.get("ingredients",d.get("key",{})))
descriptions={
"fish_scales":"Common fishing material. Forge Tideforged ingots at the workbench.",
"golden_scale":"Rare scale used for Tideforged metal and advanced rods.",
"frozen_crystal":"Cold-water fishing material. Used for crystal tackle.",
"molten_core":"Material from Nether fishing. Sell at the Fish Market.",
"abyssal_pearl":"Deep-ocean material. Used for abyssal equipment and rods.",
"celestial_fragment":"End fishing material. Forge Astral alloy and advanced rods.",
"leviathan_scale":"Late-game fishing alloy ingredient and advanced rod material.",
"tideforged_ingot":"Forge Tideforged tools and armor at the Fisherman's Workbench.",
"astral_alloy":"Forge Astral tools and armor at the Fisherman's Workbench.",
"tideforged_upgrade_template":"Found in exploration chests. Consumed to forge one Tideforged armor piece.",
"astral_upgrade_template":"Rare exploration chest reward. Consumed to forge one Astral armor piece.",
"tackle_box":"Hold a Frontier rod in the other hand. Right-click to install or remove tackle.",
"spinner_lure":"Install in a Tackle Box. Adds 6 to a rod's catch luck.",
"spoon_lure":"Install in a Tackle Box. Adds 12 to a rod's catch luck.",
"crystal_jig":"Install in a Tackle Box. Adds 18 to a rod's catch luck.",
"fishermans_journal":"Right-click to view fish discoveries, records and skills.",
"fishermans_workbench":"Right-click to forge gear, alloys, tackle and useful vanilla items.",
"fish_market":"Buy supplies, sell all fish, or sell the held stack of supported materials.",
"fishing_quest_board":"View and claim rotating daily and weekly fishing contracts.",
"fish_processor":"Right-click to convert one fish in your inventory into a material.",
"pearl_of_renewal":"Right-click to reset fishing skill ranks. Consumed on use.",
"silver_coin":"Right-click to deposit 100 coins.",
"golden_coin":"Right-click to deposit 10,000 coins.",
"fishing_coin":"Legacy currency item. No current redemption action.",
}
entries=",\n".join("Map.entry("+json.dumps(k)+","+json.dumps(v)+")" for k,v in descriptions.items())
recipeEntries=",\n".join("Map.entry("+json.dumps(k)+","+json.dumps(", ".join(x.replace("_"," ").title() for x in sorted(v)[:4]))+")" for k,v in uses.items())
(J/"ItemDescriptions.java").write_text('''package dev.fishingfrontier;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
@EventBusSubscriber(modid=FishingFrontier.ID)
public final class ItemDescriptions {
 static final Map<String,String> NOTES=Map.ofEntries(
'''+entries+''');
 static final Map<String,String> RECIPES=Map.ofEntries(
'''+recipeEntries+''');
 @SubscribeEvent public static void tooltip(ItemTooltipEvent e){
  var st=e.getItemStack();var key=BuiltInRegistries.ITEM.getKey(st.getItem());
  if(!key.getNamespace().equals(FishingFrontier.ID))return;
  String id=key.getPath();var lines=e.getToolTip();
  if(Expansion.LEGACY.contains(id)){lines.add(Component.literal("Retired item; retained for old saves.").withStyle(ChatFormatting.DARK_GRAY));return;}
  if(st.getItem() instanceof FishItem)return;
  String note=NOTES.get(id);
  if(note==null){
   if(Expansion.index(Expansion.BAITS,id)>=0)note="Carry in your inventory to increase rare catches. Consumed when fishing.";
   else if(Expansion.index(Expansion.HOOKS,id)>=0)note="Install with a tackle box or hold the rod in your other hand. Increases catch luck.";
   else if(Expansion.index(Expansion.LINES,id)>=0)note="Install on a Frontier rod with a tackle box. Improves catch luck.";
   else if(Expansion.index(Expansion.BOBBERS,id)>=0)note="Install on a Frontier rod with a tackle box. Improves catch luck.";
   else if(Expansion.index(Expansion.CRATES,id)>=0||id.equals("champions_crate"))note="Right-click to open for fishing materials, coins and modest vanilla loot.";
   else if(st.getItem() instanceof FrontierRod)note="Use for fishing. Higher rod tiers improve access to rare catches.";
   else if(id.startsWith("tideforged_")||id.startsWith("astral_")){
    boolean armor=st.getItem() instanceof net.minecraft.world.item.ArmorItem;
    note=armor?"Forge at the Fisherman's Workbench using alloy and a matching upgrade template.":"Forge at the Fisherman's Workbench using the matching alloy.";
   }
  }
  if(note!=null)lines.add(Component.literal(note).withStyle(ChatFormatting.GRAY));
  if(RECIPES.containsKey(id))lines.add(Component.literal("Crafting uses: "+RECIPES.get(id)).withStyle(ChatFormatting.AQUA));
  int value=MarketSales.price(st);
  if(value>0)lines.add(Component.literal("Fish Market: "+value+" coins each (before bonuses)").withStyle(ChatFormatting.GOLD));
 }
}
''')
print("Added actual-use tooltips, market values, active reusable boss rewards and ritual instructions.")
