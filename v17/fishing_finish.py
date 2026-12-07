from pathlib import Path
import re,json,hashlib
from PIL import Image,ImageDraw
F=Path("FishingFrontier-Expanded-source");J=F/"src/main/java/dev/fishingfrontier";D=F/"src/main/resources/data/fishingfrontier";A=F/"src/main/resources/assets/fishingfrontier";I=A/"textures/item"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
def edit(file,fn):
 p=J/(file+".java");p.write_text(fn(p.read_text()))
p=J/"Expansion.java";s=p.read_text()
removed={"tackle_box"}
for group in ("HOOKS","LINES","BOBBERS"):
 m=re.search(r'String\[\]\s+'+group+r'\s*=\s*\{([^}]+)\}',s);assert m,group
 removed.update(re.findall(r'"([^"]+)"',m[1]))
old=set(re.findall(r'"([^"]+)"',re.search(r'LEGACY=Set.of\((.*?)\);',s,re.S)[1]))
new=sorted(removed-old)
if new:s=rep(s,"LEGACY=Set.of(","LEGACY=Set.of("+",".join(json.dumps(x) for x in new)+",")
p.write_text(s)
edit("Profile",lambda s:rep(s,'static String attached(ItemStack stack,String slot){','static String attached(ItemStack stack,String slot){if(slot.equals("hook")||slot.equals("line")||slot.equals("bobber"))return "";'))
p=J/"FrontierItem.java";s=p.read_text()
s=rep(s,'if(id.equals("tackle_box")){TackleBox.open(s);return InteractionResultHolder.success(st);}','if(Expansion.LEGACY.contains(id))return InteractionResultHolder.pass(st);')
s=s.replace('||id.equals("tackle_box")','')
s,n=re.subn(r'String slot=Expansion\.index\(Expansion\.HOOKS,id\)[^;]+;', 'String slot=Expansion.index(Expansion.LURES,id)>=0?"lure":"";',s,count=1);assert n==1
s=s.replace('if(!old.isEmpty()&&FishingFrontier.CONTENT.containsKey(old))Profile.give(s,old,1);','if(!p.isCreative()&&!old.isEmpty()&&Expansion.index(Expansion.LURES,old)>=0)Profile.give(s,old,1);')
s=rep(s,'public void appendHoverText(ItemStack stack,TooltipContext context,List<Component> lines,TooltipFlag flag){','public void appendHoverText(ItemStack stack,TooltipContext context,List<Component> lines,TooltipFlag flag){if(Expansion.LEGACY.contains(id))return;')
p.write_text(s)
edit("FrontierNetwork",lambda s:rep(s,'if(text.matches("tackle[0-9]{1,2}")){TackleBox.apply(p,Integer.parseInt(text.substring(6)));return;}',''))
p=J/"FrontierClient.java";s=p.read_text()
s=rep(s,'if(a.length==TackleBox.PARTS.size()+1&&a[0].equals("tackle")){if(mc.screen instanceof TackleScreen t)t.state=a;else mc.setScreen(new TackleScreen(a));return;}','')
i=s.index(" static final class TackleScreen extends Panel");s=s[:i]+"}\n"
s=s.replace("FishingFrontier.item(Journal.SHOP[i])","ForgedGear.ingredient(Journal.SHOP[i])")
s=s.replace("Expansion.title(Journal.SHOP[i])","new ItemStack(ForgedGear.ingredient(Journal.SHOP[i])).getHoverName().getString()")
p.write_text(s)
(J/"TackleBox.java").unlink(missing_ok=True)
edit("ItemDescriptions",lambda s:s.replace("Install in a Tackle Box.","Right-click while holding a Frontier rod in your other hand.").replace("forge gear, alloys, tackle and useful vanilla items","forge gear, alloys and useful vanilla items"))
for p in (D/"recipe").glob("*.json"):
 s=p.read_text()
 if p.stem in removed or any('"fishingfrontier:'+id+'"' in s for id in removed):p.unlink()
edit("ForgedGear",lambda s:"\n".join(line for line in s.split("\n") if not ('r.add(new Recipe(' in line and any(json.dumps(id) in line for id in removed))))
# Remove retired IDs from loot and replace the old collection prize.
for p in (D/"loot_table").rglob("*.json"):
 d=json.loads(p.read_text())
 def clean(x):
  if isinstance(x,list):return [clean(v) for v in x if not(isinstance(v,dict) and v.get("name") in {"fishingfrontier:"+id for id in removed})]
  if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
  return x
 new=clean(d)
 if new!=d:p.write_text(json.dumps(new,indent=2))
# Market expansion: preserve all existing non-retired offers.
p=J/"Journal.java";s=p.read_text()
fields=[]
for field in ("SHOP","COST","COUNT","LEVEL"):
 m=re.search(r'\b'+field+r'\s*=\s*\{([^}]+)\}',s);assert m,field
 fields.append(json.loads("["+m[1]+"]"))
rows=[row for row in zip(*fields) if row[0] not in removed and row[0] not in old]
extras=[
("bread_crumbs",12,16,1),("maggot",20,8,1),("minnow_bait",36,8,5),("insect_bait",40,8,5),("frozen_bait",180,8,15),
("spinner_lure",180,1,5),("spoon_lure",260,1,12),("crystal_jig",420,1,20),
("fish_scales",65,8,5),("golden_scale",125,4,15),("frozen_crystal",160,4,20),("molten_core",240,4,30),("abyssal_pearl",300,4,40),("celestial_fragment",420,4,55),("tideforged_ingot",180,2,25),("astral_alloy",400,2,60),
("minecraft:string",32,8,1),("minecraft:bread",36,8,1),("minecraft:torch",24,16,1),("minecraft:coal",48,8,1),("minecraft:iron_ingot",80,8,5),("minecraft:copper_ingot",48,8,1),("minecraft:oak_boat",45,1,1),("minecraft:bucket",75,1,5),("minecraft:lead",40,2,5),("minecraft:compass",100,1,8),("minecraft:clock",150,1,12),("minecraft:name_tag",100,1,10),("minecraft:saddle",150,1,15),("minecraft:gold_ingot",110,8,12),("minecraft:lapis_lazuli",80,8,10),("minecraft:redstone",80,8,10),("minecraft:emerald",100,4,15),("minecraft:prismarine_shard",90,8,10),("minecraft:prismarine_crystals",120,8,15),("minecraft:amethyst_shard",96,8,10),("minecraft:nautilus_shell",100,2,20),("minecraft:experience_bottle",200,4,20),("minecraft:ender_pearl",120,4,25),("minecraft:blaze_rod",120,4,30),("minecraft:diamond",240,3,35),("minecraft:golden_apple",180,1,30),("minecraft:heart_of_the_sea",360,1,45),("minecraft:shulker_shell",450,2,55),("minecraft:netherite_scrap",550,1,65)]
known={r[0] for r in rows};rows.extend(r for r in extras if r[0] not in known and r[0] not in old and r[0] not in removed)
for i,field in enumerate(("SHOP","COST","COUNT","LEVEL")):
 s,n=re.subn(r'(\b'+field+r'\s*=\s*)\{[^}]+\}',lambda m:m[1]+"{"+",".join(json.dumps(row[i]) for row in rows)+"}",s,count=1);assert n==1
s=s.replace('"collector_bobber"','"diamond_crate"')
s=rep(s,"Profile.give(p,SHOP[i],COUNT[i]);","Profile.give(p,new net.minecraft.world.item.ItemStack(ForgedGear.ingredient(SHOP[i]),COUNT[i]));")
p.write_text(s)
# Rods are specialized rather than an increasing RPG luck/speed scale.
# Write the short rod class directly rather than patching obsolete tooltip text.
(J/"FrontierRod.java").write_text('''package dev.fishingfrontier;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import java.util.List;
public final class FrontierRod extends FishingRodItem {
 public final Catalog.Rod rod;
 public FrontierRod(Catalog.Rod rod){super(new Item.Properties().durability(rod.durability()));this.rod=rod;}
 @Override public InteractionResultHolder<ItemStack> use(Level world,Player player,InteractionHand hand){
  ItemStack st=player.getItemInHand(hand);
  if(player instanceof ServerPlayer server&&SpecialFishing.tryCast(server,this,hand))return InteractionResultHolder.consume(st);
  return super.use(world,player,hand);
 }
 @Override public void appendHoverText(ItemStack stack,TooltipContext context,List<Component> lines,TooltipFlag flag){
  lines.add(Component.literal(RodSpecialty.description(rod.id())).withStyle(ChatFormatting.AQUA));
  String lure=Profile.attached(stack,"lure");
  if(!lure.isEmpty())lines.add(Component.literal("Lure: "+Expansion.title(lure)).withStyle(ChatFormatting.GOLD));
  lines.add(Component.literal("Choose the rod for the fishing conditions.").withStyle(ChatFormatting.GRAY));
 }
}
''')
# Preserve rod IDs, durability and crafting recipes. Level/speed/luck fields
# remain for old internal callers but are no longer a stat ladder.
p=J/"Catalog.java";s=p.read_text()
s,n=re.subn(r'new Rod\("([^"]+)",\s*\d+,\s*\d+,\s*\d+,\s*\d+,\s*\d+,\s*(\d+)\)',r'new Rod("\1",1,0,0,5,5,\2)',s);assert n==13,n
p.write_text(s)
(J/"RodSpecialty.java").write_text('''package dev.fishingfrontier;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
final class RodSpecialty {
 static String description(String id){return switch(id){
  case "wooden_fishing_rod"->"River starter: better river and plains catches.";
  case "copper_fishing_rod"->"Storm fisher: better catches in rain.";
  case "iron_fishing_rod"->"Reliable: chance to recover extra common fish.";
  case "golden_fishing_rod"->"Treasure hunter: increased crate chance.";
  case "diamond_fishing_rod"->"Precision: higher quality catches.";
  case "emerald_fishing_rod"->"Merchant: chance for extra coins on catches.";
  case "netherite_fishing_rod"->"Deepwater: improved cave and deep-ocean catches.";
  case "infernal_fishing_rod"->"Lava fishing: excels in the Nether.";
  case "glacial_fishing_rod"->"Ice fishing: excels in cold biomes.";
  case "abyssal_fishing_rod"->"Ocean specialist: excels in ocean habitats.";
  case "celestial_fishing_rod"->"Void fishing: excels in the End.";
  case "rod_of_eternity"->"Night fisher: excels after sunset.";
  case "primordial_fishing_rod"->"Ancient waters: can fish lava and void; increased crate chance.";
  default->"Fishing rod";
 };}
 static String id(ItemStack st){return st.getItem() instanceof FrontierRod r?r.rod.id():"";}
 static boolean lava(String id){return id.equals("infernal_fishing_rod")||id.equals("primordial_fishing_rod");}
 static boolean voidFishing(String id){return id.equals("celestial_fishing_rod")||id.equals("primordial_fishing_rod");}
 static int luck(String id,ServerLevel w,BlockPos pos){
  String biome=w.getBiome(pos).unwrapKey().map(k->k.location().getPath()).orElse("");
  return switch(id){
   case "wooden_fishing_rod"->biome.contains("river")||biome.contains("plains")?22:0;
   case "copper_fishing_rod"->w.isRaining()?35:0;
   case "netherite_fishing_rod"->pos.getY()<45||biome.contains("deep_ocean")?35:0;
   case "infernal_fishing_rod"->w.dimension().equals(Level.NETHER)?40:0;
   case "glacial_fishing_rod"->biome.contains("frozen")||biome.contains("snow")||biome.contains("ice")?40:0;
   case "abyssal_fishing_rod"->biome.contains("ocean")?35:0;
   case "celestial_fishing_rod"->w.dimension().equals(Level.END)?40:0;
   case "rod_of_eternity"->w.getDayTime()%24000>=13000&&w.getDayTime()%24000<=23000?40:0;
   default->0;
  };
 }
 static float treasure(ItemStack st){return switch(id(st)){case "golden_fishing_rod"->.035f;case "primordial_fishing_rod"->.02f;default->0;};}
 static int quality(ItemStack st,int roll){return id(st).equals("diamond_fishing_rod")?Math.min(99,roll+15):roll;}
}
''')
edit("FishingEvents",lambda s:rep(s,"rod.rod.luck()","RodSpecialty.luck(rod.rod.id(),w,pos)"))
edit("SpecialFishing",lambda s:rep(rep(rep(s,"nether&&rod.rod.level()<15||end&&rod.rod.level()<25","nether&&!RodSpecialty.lava(rod.rod.id())||end&&!RodSpecialty.voidFishing(rod.rod.id())"),"Math.max(30,100-rod.rod.speed()/2)","rod.rod.id().equals(\"primordial_fishing_rod\")?80:60"),"r.rod.luck()","RodSpecialty.luck(r.rod.id(),q.world,q.pos)"))
edit("CatchRewards",lambda s:rep(rep(s,"LureEffects.quality(rod,rng.nextInt(100))","RodSpecialty.quality(rod,LureEffects.quality(rod,rng.nextInt(100)))"),"LureEffects.treasure(rod)","LureEffects.treasure(rod)+RodSpecialty.treasure(rod)"))
# Apply the iron and emerald specialties on the shared catch reward path.
p=J/"CatchRewards.java";s=p.read_text()
s,n=re.subn(r'(\w+\.rod\.id\(\)\.equals\()"primordial_fishing_rod"\)',r'\1"iron_fishing_rod")&&f.tier()==0',s,count=1);assert n==1
s=rep(s,'Journal.ensureDaily(p);Profile.record(p,f,kg);','if(RodSpecialty.id(rod).equals("emerald_fishing_rod")&&rng.nextFloat()<.35f)Profile.coins(p,8);\n  Journal.ensureDaily(p);Profile.record(p,f,kg);')
p.write_text(s)
# Simplify armor to native Netherite geometry. Keep every approved fish.
scope={};exec(Path("v13/art.py").read_text().split("for tier,palette in",1)[0],scope)
vanilla=scope["vanilla"]
def recolor(src,pal):
 colors=[tuple(bytes.fromhex(c)) for c in pal];out=src.copy();result=[]
 for r,g,b,a in src.convert("RGBA").getdata():
  if not a:result.append((0,0,0,0));continue
  t=max(0,min(2,((r*.299+g*.587+b*.114)/255-.06)/.70*2));n=min(1,int(t));f=t-n
  result.append((*[round(x+(y-x)*f) for x,y in zip(colors[n],colors[n+1])],a))
 out=src.convert("RGBA");out.putdata(result);return out
for tier,pal in {"astral":("35233f","86517f","d69bc9"),"tideforged":("273a44","557c78","b7d4be")}.items():
 for part in ("helmet","chestplate","leggings","boots"):
  recolor(vanilla("item/netherite_"+part),pal).save(I/(tier+"_"+part+".png"))
 for layer in (1,2):
  recolor(vanilla("models/armor/netherite_layer_"+str(layer)),pal).save(A/"textures/models/armor"/(tier+"_layer_"+str(layer)+".png"))
scope2={"Image":Image,"ImageDraw":ImageDraw};src=Path("v13/art.py").read_text()
exec("def preview("+src.split("def preview(",1)[1].split("preview(sorted",1)[0],scope2)
paths=[p for p in sorted(I.glob("*.png")) if p.stem not in removed]
fish={row.split()[0] for row in Path("overhaul/art.py").read_text().split('DATA="""',1)[1].split('"""',1)[0].strip().splitlines()}
scope2["preview"](paths,"fishing-frontier-textures.png")
scope2["preview"]([p for p in paths if p.stem not in fish and not p.stem.endswith(("_trophy","_charm"))],"frontier-equipment-and-materials.png")
scope2["preview"]([I/("astral_"+part+".png") for part in ("helmet","chestplate","leggings","boots","sword","pickaxe","axe","shovel","hoe")],"frontier-astral-set.png")
for path in [F/"build.gradle",F/"src/main/resources/META-INF/neoforge.mods.toml"]:
 path.write_text(rep(path.read_text(),"1.1.5","1.1.6"))
print("Fishing cleanup, expanded market, 13 specialized rods and simplified matching armor.")
