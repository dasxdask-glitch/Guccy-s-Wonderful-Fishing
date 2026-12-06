from pathlib import Path
import json
ROOT=Path("FishingFrontier-Expanded-source");J=ROOT/"src/main/java/dev/fishingfrontier";RES=ROOT/"src/main/resources"
def edit(name,fn):
 p=J/name;p.write_text(fn(p.read_text()),encoding="utf-8")
def rep(s,a,b):
 if a not in s:raise RuntimeError("Missing gear anchor "+a[:100])
 return s.replace(a,b,1)
(J/"ForgedGear.java").write_text('''package dev.fishingfrontier;
import java.util.*;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.Level;
import net.minecraft.core.BlockPos;

final class ForgedGear {
 static final DeferredRegister<ArmorMaterial> ARMOR=DeferredRegister.create(Registries.ARMOR_MATERIAL,FishingFrontier.ID);
 static final Holder<ArmorMaterial> TIDE=ARMOR.register("tideforged",()->material("tideforged",false));
 static final Holder<ArmorMaterial> STAR=ARMOR.register("astral",()->material("astral",true));
 static ArmorMaterial material(String id,boolean strong){
  return new ArmorMaterial(Map.of(ArmorItem.Type.HELMET,3,ArmorItem.Type.CHESTPLATE,strong?8:7,ArmorItem.Type.LEGGINGS,strong?6:5,ArmorItem.Type.BOOTS,3,ArmorItem.Type.BODY,strong?11:8),strong?18:13,SoundEvents.ARMOR_EQUIP_DIAMOND,()->Ingredient.of(FishingFrontier.item(strong?"astral_alloy":"tideforged_ingot")),List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,id))),strong?3f:1.5f,strong?.1f:0f);
 }
 static final String[] PARTS={"sword","pickaxe","axe","shovel","hoe","helmet","chestplate","leggings","boots"};
 static void register(){
  for(String id:new String[]{"tideforged_ingot","astral_alloy"})FishingFrontier.CONTENT.put(id,FishingFrontier.ITEMS.register(id,()->new Item(new Item.Properties())));
  for(String prefix:new String[]{"tideforged","astral"})for(String part:PARTS){String id=prefix+"_"+part;FishingFrontier.CONTENT.put(id,FishingFrontier.ITEMS.register(id,()->create(prefix,part)));}
 }
 static Item create(String prefix,String part){
  boolean strong=prefix.equals("astral");Tier tier=strong?Tiers.NETHERITE:Tiers.DIAMOND;
  Item.Properties p=new Item.Properties();if(strong)p.fireResistant();
  return switch(part){
   case "sword"->new SwordItem(tier,p.attributes(SwordItem.createAttributes(tier,strong?5:3,-2.4f)));
   case "pickaxe"->new PickaxeItem(tier,p.attributes(PickaxeItem.createAttributes(tier,1,-2.8f)));
   case "axe"->new AxeItem(tier,p.attributes(AxeItem.createAttributes(tier,strong?6:5,-3f)));
   case "shovel"->new ShovelItem(tier,p.attributes(ShovelItem.createAttributes(tier,1.5f,-3f)));
   case "hoe"->new HoeItem(tier,p.attributes(HoeItem.createAttributes(tier,-3,0f)));
   default->{ArmorItem.Type type=switch(part){case "helmet"->ArmorItem.Type.HELMET;case "chestplate"->ArmorItem.Type.CHESTPLATE;case "leggings"->ArmorItem.Type.LEGGINGS;default->ArmorItem.Type.BOOTS;};yield new ArmorItem(strong?STAR:TIDE,type,p.durability(type.getDurability(strong?37:30)));}
  };
 }
 record Recipe(String id,String[] inputs,int[] counts){}
 static final List<Recipe> RECIPES=recipes();
 static List<Recipe> recipes(){
  List<Recipe> r=new ArrayList<>();
  r.add(new Recipe("tideforged_ingot",new String[]{"minecraft:iron_ingot","fish_scales","golden_scale"},new int[]{1,2,1}));
  r.add(new Recipe("astral_alloy",new String[]{"minecraft:netherite_scrap","tideforged_ingot","celestial_fragment"},new int[]{1,1,2}));
  for(String prefix:new String[]{"tideforged","astral"})for(int i=0;i<PARTS.length;i++){
   String material=prefix.equals("astral")?"astral_alloy":"tideforged_ingot";int count=new int[]{2,3,3,1,2,5,8,7,4}[i];
   r.add(new Recipe(prefix+"_"+PARTS[i],i<5?new String[]{material,"minecraft:stick"}:new String[]{material},i<5?new int[]{count,i==0?1:2}:new int[]{count}));
  }
  return List.copyOf(r);
 }
 static Item ingredient(String id){return id.startsWith("minecraft:")?net.minecraft.core.registries.BuiltInRegistries.ITEM.get(ResourceLocation.parse(id)):FishingFrontier.item(id);}
 static int count(ServerPlayer p,Item item){int n=0;for(int i=0;i<36;i++){ItemStack s=p.getInventory().getItem(i);if(s.is(item))n+=s.getCount();}return n;}
 static boolean affordable(ServerPlayer p,Recipe r){for(int i=0;i<r.inputs.length;i++)if(count(p,ingredient(r.inputs[i]))<r.counts[i])return false;return true;}
 static void open(ServerPlayer p){StringBuilder b=new StringBuilder("forge");for(Recipe r:RECIPES)b.append("|").append(affordable(p,r)||p.isCreative()?"1":"0");FrontierNetwork.send(p,b.toString());}
 static void craft(ServerPlayer p,int index){
  if(index<0||index>=RECIPES.size())return;Recipe r=RECIPES.get(index);
  if(!p.isCreative()&&!affordable(p,r)){p.displayClientMessage(Component.literal("Not enough materials."),true);open(p);return;}
  if(!p.isCreative())for(int k=0;k<r.inputs.length;k++){int remaining=r.counts[k];Item item=ingredient(r.inputs[k]);for(int i=0;i<36&&remaining>0;i++){ItemStack st=p.getInventory().getItem(i);if(st.is(item)){int n=Math.min(remaining,st.getCount());st.shrink(n);remaining-=n;}}}
  Profile.give(p,r.id,1);p.getInventory().setChanged();p.level().playSound(null,p.blockPosition(),SoundEvents.ANVIL_USE,net.minecraft.sounds.SoundSource.BLOCKS,.5f,1.2f);open(p);
 }
}
''',encoding="utf-8")
edit("FishingFrontier.java",lambda s:rep(rep(s,'        for (String id : SeaCharm.IDS)','        ForgedGear.register();\n        for (String id : SeaCharm.IDS)'),'FrontierBoss.register(modBus);','FrontierBoss.register(modBus); ForgedGear.ARMOR.register(modBus);'))
edit("StationBlock.java",lambda s:rep(s,'case "fishermans_workbench","bait_station"->','case "fishermans_workbench"->StationAccess.station(s,pos,id);\n    case "bait_station"->'))
edit("StationAccess.java",lambda s:rep(rep(s,'if(valid(p,s))FrontierNetwork.send(p,Journal.snapshot(p)+"|"+s.scope());','if(valid(p,s)){if(s.scope().equals("fishermans_workbench"))ForgedGear.open(p);else FrontierNetwork.send(p,Journal.snapshot(p)+"|"+s.scope());}'),'boolean allowed=switch(s.scope()){','if(s.scope().equals("fishermans_workbench")&&cmd.matches("forge[0-9]{1,2}")){ForgedGear.craft(p,Integer.parseInt(cmd.substring(5)));return;}\n  boolean allowed=switch(s.scope()){'))
def client(s):
 s=rep(s,'if(a.length==18&&a[0].equals("journal"))','if(a.length==ForgedGear.RECIPES.size()+1&&a[0].equals("forge")){if(mc.screen instanceof ForgeScreen f)f.state=a;else mc.setScreen(new ForgeScreen(a));return;}if(a.length==18&&a[0].equals("journal"))')
 s=s[:-2]+''' static final class ForgeScreen extends Panel {
  String[] state;int page=0;final int w=350,h=220;
  ForgeScreen(String[] a){super("Fisherman's Workbench");state=a;}
  @Override protected void init(){layout(w,h);}
  @Override public void render(GuiGraphics g,int mx,int my,float delta){
   begin(g);mx=lx(mx);my=ly(my);frame(g,0,0,w,h);center(g,"Fisherman's Workbench",w/2,10,GOLD);
   txt(g,"Forge fishing materials into equipment",10,34,MUTED);
   for(int i=page*5;i<Math.min(ForgedGear.RECIPES.size(),page*5+5);i++){
    var r=ForgedGear.RECIPES.get(i);int y=50+(i-page*5)*27;slot(g,9,y,18,18);g.renderItem(new ItemStack(FishingFrontier.item(r.id())),10,y+1);
    txt(g,Expansion.title(r.id()),31,y+1,WHITE);
    int xx=31;for(int j=0;j<r.inputs().length;j++){g.renderItem(new ItemStack(ForgedGear.ingredient(r.inputs()[j])),xx,y+9);txt(g,"x"+r.counts()[j],xx+18,y+12,MUTED);xx+=47;}
    button(g,"Forge",w-62,y,52,21,state[i+1].equals("1"),mx,my);
   }
   button(g,"<",10,h-25,30,18,page>0,mx,my);button(g,">",45,h-25,30,18,(page+1)*5<ForgedGear.RECIPES.size(),mx,my);
   txt(g,"Page "+(page+1)+"/"+((ForgedGear.RECIPES.size()+4)/5),83,h-20,MUTED);button(g,"Close",w-66,h-25,56,18,true,mx,my);end(g);
  }
  @Override public boolean mouseClicked(double mx,double my,int b){if(b!=0)return false;mx=lx(mx);my=ly(my);if(hit(mx,my,10,h-25,30,18)){page=Math.max(0,page-1);return true;}if(hit(mx,my,45,h-25,30,18)){if((page+1)*5<ForgedGear.RECIPES.size())page++;return true;}if(hit(mx,my,w-66,h-25,56,18)){onClose();return true;}for(int i=page*5;i<Math.min(ForgedGear.RECIPES.size(),page*5+5);i++)if(hit(mx,my,w-62,50+(i-page*5)*27,52,21)&&state[i+1].equals("1")){send("journal|forge"+i);return true;}return false;}
  @Override public void onClose(){send("journal|close");super.onClose();}
 }
}
'''
 return s
edit("FrontierClient.java",client)
a=RES/"assets/fishingfrontier";lang=a/"lang/en_us.json";d=json.loads(lang.read_text())
for id in ["tideforged_ingot","astral_alloy"]+[p+"_"+x for p in ["tideforged","astral"] for x in ["sword","pickaxe","axe","shovel","hoe","helmet","chestplate","leggings","boots"]]:
 d["item.fishingfrontier."+id]=id.replace("_"," ").title()
 (a/"models/item"/(id+".json")).write_text(json.dumps({"parent":"minecraft:item/handheld" if id.endswith(("sword","pickaxe","axe","shovel","hoe")) else "minecraft:item/generated","textures":{"layer0":"fishingfrontier:item/"+id}}))
lang.write_text(json.dumps(d,indent=2))
print("Added dedicated forging interface, two alloys, two complete armor/tool tiers.")
