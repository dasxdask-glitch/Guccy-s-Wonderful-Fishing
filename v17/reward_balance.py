from pathlib import Path
from PIL import Image,ImageDraw
B=Path("FrontierBosses-source");J=B/"src/main/java/dev/frontierbosses";I=B/"src/main/resources/assets/frontierbosses/textures/item"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
# Keep all old registry IDs for existing worlds, but retire utility charms:
# no active use, no creative tab entries and no new loot.
p=J/"BossGear.java";s=p.read_text()
s=rep(s,'default->new Utility(i);','default->new Item(new Item.Properties().stacksTo(1));')
p.write_text(s)
# Original boss drops are progression materials, not reusable buff charms.
# Retain their recipe compatibility, names and artwork.
(J/"BossRewardItem.java").write_text('''package dev.frontierbosses;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.*;
final class BossRewardItem extends Item {
 final String id;
 BossRewardItem(String id){super(new Properties().stacksTo(64));this.id=id;}
 @Override public void appendHoverText(ItemStack st,TooltipContext ctx,List<Component> lines,TooltipFlag flags){
  int i=Expansion.index(Expansion.DROPS,id);
  if(i>=0){
   lines.add(Component.literal("Victory material from "+Expansion.BOSSES[i]+".").withStyle(ChatFormatting.GOLD));
   if(i<7)lines.add(Component.literal("Used to craft the Heart of the Seven Seas.").withStyle(ChatFormatting.GRAY));
   lines.add(Component.literal("Used to craft the Crown of the Seven Seas.").withStyle(ChatFormatting.GRAY));
  }else lines.add(Component.literal("Collectible boss reward.").withStyle(ChatFormatting.GOLD));
 }
}
''')
p=J/"FrontierBosses.java";s=p.read_text()
s=rep(s,'if(!id.endsWith("_trophy"))o.accept(x.get());','if(!id.endsWith("_trophy")&&!java.util.Set.of("riverguard_ward","spectral_anchor","frostheart","tidal_scepter","forge_heart","rift_pearl","timeglass","seven_seas_scepter").contains(id))o.accept(x.get());')
p.write_text(s)
# Increase boss rewards progressively, with useful loot rather than filler.
# Keep the entire chest under 27 stacks and all existing weapon IDs.
p=J/"VictoryLoot.java";s=p.read_text()
s=rep(s,"static void add(List<ItemStack> out,Item item,int count){out.add(new ItemStack(item,count));}","static void add(List<ItemStack> out,Item item,int count){while(count>0){ItemStack st=new ItemStack(item);int n=Math.min(count,st.getMaxStackSize());st.setCount(n);out.add(st);count-=n;}}")
start=s.index(" static List<ItemStack> rewards(")
s=s[:start]+''' static List<ItemStack> rewards(int id,Random rng){
  List<ItemStack> a=new ArrayList<>();
  add(a,FrontierBosses.item(Expansion.DROPS[id]),2+(id>=4?1:0)+(id==7?1:0));
  add(a,FrontierBosses.item(BossGear.IDS[id*2]),1);
  if(id==7)add(a,FrontierBosses.item("leviathan_scale"),2);
  add(a,Items.EXPERIENCE_BOTTLE,12+id*4+rng.nextInt(7));
  add(a,Items.IRON_INGOT,8+id*2+rng.nextInt(5));
  add(a,Items.GOLD_INGOT,5+id*2+rng.nextInt(4));
  add(a,Items.EMERALD,4+id*2+rng.nextInt(4));
  add(a,Items.DIAMOND,2+id+rng.nextInt(3));
  if(id>=3)add(a,Items.NETHERITE_SCRAP,id==7?4:id>=5?2:1);
  add(a,Items.GOLDEN_APPLE,1+id/2);
  switch(id){
   case 0->{add(a,Items.PRISMARINE_SHARD,16+rng.nextInt(9));add(a,Items.NAUTILUS_SHELL,2);add(a,Items.LAPIS_LAZULI,12);}
   case 1->{add(a,Items.NAUTILUS_SHELL,4);add(a,Items.GOLD_BLOCK,1);add(a,Items.NAME_TAG,2);}
   case 2->{add(a,Items.BLUE_ICE,8);add(a,Items.AMETHYST_SHARD,16);add(a,Items.DIAMOND,2);}
   case 3->{add(a,Items.PRISMARINE_CRYSTALS,24);add(a,Items.HEART_OF_THE_SEA,1);add(a,Items.NAUTILUS_SHELL,4);}
   case 4->{add(a,Items.BLAZE_ROD,12);add(a,Items.MAGMA_CREAM,16);add(a,Items.ANCIENT_DEBRIS,1);}
   case 5->{add(a,Items.ENDER_PEARL,12);add(a,Items.SHULKER_SHELL,4);add(a,Items.ENDER_EYE,4);}
   case 6->{add(a,Items.AMETHYST_SHARD,32);add(a,Items.TOTEM_OF_UNDYING,1);add(a,Items.ECHO_SHARD,4);}
   case 7->{add(a,Items.HEART_OF_THE_SEA,2);add(a,Items.ENCHANTED_GOLDEN_APPLE,1);add(a,Items.TOTEM_OF_UNDYING,2);add(a,Items.SHULKER_SHELL,6);}
  }
  return a;
 }
}
'''
p.write_text(s)
# Verify each tier has its unique weapon, increased valuables, no utility charms
# and no overfull chest. Existing arena tests continue to exercise real loot.
p=J/"WorldgenSmoke.java";s=p.read_text()
s=rep(s,'   if(ArenaLifecycle.remaining(w,altar,1)<=0)', '''   for(int tier=0;tier<8;tier++){
    var loot=VictoryLoot.rewards(tier,new java.util.Random(12345));
    final int t=tier;
    if(loot.size()>27||loot.stream().noneMatch(st->st.is(FrontierBosses.item(BossGear.IDS[t*2])))||
       loot.stream().anyMatch(st->st.is(FrontierBosses.item(BossGear.IDS[t*2+1])))||
       loot.stream().noneMatch(st->st.is(net.minecraft.world.item.Items.DIAMOND)&&st.getCount()>=2+t)||
       loot.stream().anyMatch(st->st.getCount()>st.getMaxStackSize())){
     fail(server,"Invalid upgraded reward tier "+tier);return;
    }
   }
   System.out.println("FRONTIER_REWARD_UPGRADE_PASS");
   if(ArenaLifecycle.remaining(w,altar,1)<=0)''')
p.write_text(s)
# Refresh preview contact sheet to exclude the retired utility charms;
# no PNG files are modified, so the user's artwork remains compatible.
ids=["riverbound_bow","phantom_crossbow","glacier_trident","royal_tide_trident","ember_crossbow","void_bow","chronos_crossbow","leviathan_trident","guardian_scale","captains_hook","frostjaw_fang","abyssal_crown","infernal_essence","void_lantern","chrono_core","primordial_essence","leviathan_scale","crown_of_the_seven_seas"]
sheet=Image.new("RGB",(8*112,3*96),(180,180,180));d=ImageDraw.Draw(sheet)
for i,id in enumerate(ids):
 x=i%8*112;y=i//8*96;im=Image.open(I/(id+".png")).convert("RGBA").resize((64,64),Image.Resampling.NEAREST);sheet.paste(im,(x+24,y+1),im)
 words=id.replace("_"," ").title().split();d.text((x+4,y+67)," ".join(words[:-1]),fill=(30,30,30));d.text((x+4,y+79),words[-1],fill=(30,30,30))
sheet.save("frontier-boss-rewards.png")
p=B/"build.gradle";p.write_text(rep(p.read_text(),"version = '1.2.2'","version = '1.2.3'"))
p=B/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(rep(p.read_text(),'version="1.2.2"','version="1.2.3"'))
print("Buffed all eight victory caches; retired eight utility charms; converted original drops into crafting materials; preserved all unique weapons and textures.")
