from pathlib import Path
from PIL import Image,ImageDraw
import json,re,hashlib
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
FA=F/"src/main/resources/assets/fishingfrontier";BA=B/"src/main/resources/assets/frontierbosses"
FI=FA/"textures/item";BI=BA/"textures/item"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
def write(p,obj):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2))
# Exact 1.21.1 textures and vanilla datapack tag definitions.
scope={};exec(Path("v13/art.py").read_text().split("for tier,palette in",1)[0],scope)
vanilla=scope["vanilla"];jar=scope["jar"];fish=scope["fish"];before=scope["before"]
def rgb(c):return tuple(bytes.fromhex(c))
def pixel_rows(rows,colors):
 im=Image.new("RGBA",(16,16));px=im.load()
 for y,row in enumerate(rows):
  assert len(row)==16 and y<16,(y,row)
  for x,k in enumerate(row):
   if k!=".":px[x,y]=(*rgb(colors[k]),255)
 return im
# Reduce noisy gradients, retain intentional outline clusters and material
# highlights. No smoothing or dithering, and no edits to approved fish.
def compact(im,colors=9):
 im=im.convert("RGBA")
 if im.size!=(16,16):
  # BOX area sampling followed by a hard alpha edge, not soft filtered art.
  im=im.resize((16,16),Image.Resampling.BOX)
 alpha=im.getchannel("A").point(lambda x:255 if x>=110 else 0)
 src=im.convert("RGB");out=src.quantize(colors=colors,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert("RGBA");out.putalpha(alpha)
 return out
for folder in (FI,BI):
 for path in folder.glob("*.png"):
  if folder==FI and path.stem in fish:continue
  im=Image.open(path).convert("RGBA")
  if im.size in ((24,24),(32,32),(48,48),(64,64)):compact(im,10).save(path)
# Hand-authored chest pixel pattern: wood panels, dark seams, hinge bands,
# a compact clasp and a clearly readable three-quarter lid.
crate=[
"................",
"......OOOO......",
"....OOHHHBOO....",
"..OOHHHHBBBB OO.".replace(" ",""),
".OHHHHBBBBBBBBO.",
".OBBBBBBBBBBBBO.",
".OMMMMMMMMMMMMO.",
".OBBBBOOOOBBBSO.",
".OBBBOMGOOBBSSO.",
".OSBBOGGGOBBSSO.",
".OSBBBOOOBBBSSO.",
".OSBBBBBBBBSSSO.",
".OSSSBBBBSSSSSO.",
"..OOOOOOOOOOOO..",
"................",
"................"]
# The fourth row is deliberately a full outline of the top silhouette.
crate[3]="..OOHHHHBBBBOO.."
crate_colors={
"wooden_crate":("3b2b21","775337","ad8150","614329","9b8052","e0b859"),
"iron_crate":("373339","775846","ab8264","60473e","a1a7aa","e5dec7"),
"golden_crate":("473024","855a33","bd8b4e","64432a","b88a35","ffe39a"),
"diamond_crate":("25453f","4d7772","88b5a0","3e5b58","67b9b1","d1fff1"),
"abyssal_crate":("26313e","4c556d","7987a2","394556","7773aa","a8e7dd"),
"celestial_crate":("352940","655178","9e81ad","4f3d64","a487c6","ffdc9b"),
"champions_crate":("392e25","755b44","ad8861","584335","c39d51","d7e8b3")}
for id,pal in crate_colors.items():pixel_rows(crate,dict(zip("OBHSMG",pal))).save(FI/(id+".png"))
# Rods retain the familiar vanilla rod silhouette and line; individually
# placed bands and tip accents identify each specialty. Native cast sprites
# are included for the held fishing state.
rod_pal={
"wooden_fishing_rod":("4b3124","99673e","d6a86a","8baf75"),
"copper_fishing_rod":("42342b","a26844","d7a278","6fbeac"),
"iron_fishing_rod":("3c4248","848c8b","d1d6cb","a17c56"),
"golden_fishing_rod":("634126","b28a38","f3cd6f","fff2b0"),
"diamond_fishing_rod":("23454b","54a9aa","b3e9de","7bcac4"),
"emerald_fishing_rod":("234334","48925a","b2d49b","e1e9b5"),
"netherite_fishing_rod":("302b37","625661","9f8f97","c1a08a"),
"infernal_fishing_rod":("4d2924","a84c2d","ef9d4c","ffcf77"),
"glacial_fishing_rod":("2d455d","78a9c5","e1f4f8","a3e4ef"),
"abyssal_fishing_rod":("23364b","416d8a","8fc5c6","b7dfaf"),
"celestial_fishing_rod":("3d2c54","785ca2","c2a8e5","f2dcab"),
"rod_of_eternity":("483a54","9978b1","e2cee9","e4bf70"),
"primordial_fishing_rod":("263f4c","5c929a","a7d2c9","f2d89e")}
def rod_sprite(id,cast=False):
 im=vanilla("item/fishing_rod_cast" if cast else "item/fishing_rod")
 o,b,h,a=map(rgb,rod_pal[id]);px=im.load();shaft=[]
 for y in range(16):
  for x in range(16):
   r,g,z,alpha=px[x,y]
   if alpha and r>z+12 and r>=g:
    v=(r+g+z)/3;c=o if v<75 else b if v<155 else h
    px[x,y]=(*c,alpha);shaft.append((x,y))
 if shaft:
  shaft.sort(key=lambda q:q[0]-q[1])
  # Different grip and guide placements, not a random scatter of pixels.
  tier=list(rod_pal).index(id)
  for fraction in ([.23] if tier==0 else [.30,.70] if tier%3==1 else [.40,.78] if tier%3==2 else [.22,.52,.83]):
   x,y=shaft[round((len(shaft)-1)*fraction)];px[x,y]=(*a,255)
   if tier>=7 and 0<=x+1<16 and px[x+1,y][3] and (x+1,y) in shaft:px[x+1,y]=(*h,255)
 return im
for id in rod_pal:
 rod_sprite(id).save(FI/(id+".png"));rod_sprite(id,True).save(FI/(id+"_cast.png"))
 p=FA/"models/item"/(id+".json");d=json.loads(p.read_text())
 d["overrides"]=[{"predicate":{"cast":1},"model":"fishingfrontier:item/"+id+"_cast"}];write(p,d)
 write(FA/"models/item"/(id+"_cast.json"),{"parent":"minecraft:item/handheld_rod","textures":{"layer0":"fishingfrontier:item/"+id+"_cast"}})
J=F/"src/main/java/dev/fishingfrontier"
(J/"RodAppearance.java").write_text('''package dev.fishingfrontier;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Player;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
@EventBusSubscriber(modid=FishingFrontier.ID,bus=EventBusSubscriber.Bus.MOD,value=Dist.CLIENT)
public final class RodAppearance {
 @SubscribeEvent public static void setup(FMLClientSetupEvent e){
  e.enqueueWork(()->{
   for(String id:new String[]{'''+",".join(json.dumps(id) for id in rod_pal)+'''})
    ItemProperties.register(FishingFrontier.item(id),ResourceLocation.withDefaultNamespace("cast"),(stack,w,entity,seed)->
     entity instanceof Player p&&p.fishing!=null&&(p.getMainHandItem()==stack||p.getOffhandItem()==stack)?1:0);
  });
 }
}
''')
# Keep the familiar tool silhouettes, grips and a small set of coherent metal
# tones. Armor retains the already simplified 16px / worn Netherite layout.
for tier,pal in {"tideforged":("273a44","557c78","b7d4be"),"astral":("35233f","86517f","d69bc9")}.items():
 for part in ("sword","pickaxe","axe","shovel","hoe"):
  im=scope["recolor"](vanilla("item/diamond_"+part),pal)
  im.save(FI/(tier+"_"+part+".png"))
# Enchantment compatibility mirrors the vanilla item classes, including
# table, anvil, mining and slot-dependent supported-item tag membership.
fmap={id:"fishing_rod" for id in rod_pal}
for tier in ("tideforged","astral"):
 for part in ("helmet","chestplate","leggings","boots","sword","axe","pickaxe","shovel","hoe"):
  fmap[tier+"_"+part]="diamond_"+part
bmap={"riverbound_bow":"bow","void_bow":"bow","phantom_crossbow":"crossbow","ember_crossbow":"crossbow","glacier_trident":"netherite_sword","chronos_crossbow":"netherite_sword","royal_tide_trident":"trident","leviathan_trident":"trident"}
prefix="data/minecraft/tags/item/"
vanilla_tags={p[len(prefix):-5]:json.loads(jar.read(p)).get("values",[]) for p in jar.namelist() if p.startswith(prefix) and p.endswith(".json")}
def members(name,seen=frozenset()):
 if name in seen:return set()
 out=set()
 for v in vanilla_tags.get(name,[]):
  if isinstance(v,dict):v=v.get("id","")
  if v.startswith("#minecraft:"):out.update(members(v[11:],seen|{name}))
  elif v.startswith("minecraft:"):out.add(v[10:])
 return out
# Explicit essential tags also cover client distributions with no data files.
def essential(base):
 e={"enchantable/durability","enchantable/vanishing"}
 if base=="fishing_rod":return e|{"enchantable/fishing"}
 if base in ("bow","crossbow","trident"):return e|{"enchantable/"+base}
 part=base.split("_")[-1]
 if part in ("helmet","chestplate","leggings","boots"):
  slot={"helmet":"head_armor","chestplate":"chest_armor","leggings":"leg_armor","boots":"foot_armor"}[part]
  return e|{"enchantable/armor","enchantable/equippable","enchantable/"+slot}
 if part=="sword":return e|{"swords","enchantable/sword","enchantable/weapon","enchantable/sharp_weapon","enchantable/fire_aspect"}
 if part=="axe":return e|{"axes","enchantable/mining","enchantable/mining_loot","enchantable/weapon","enchantable/sharp_weapon"}
 return e|{part+"s","enchantable/mining","enchantable/mining_loot"}
def tags(root,ns,mapping):
 target=root/"src/main/resources"/prefix
 wanted={}
 # Vanilla tag resolution is authoritative when available; the explicit
 # fallback ensures every important enchantment tag is populated.
 for id,base in mapping.items():
  names=essential(base)
  names.update(k for k in vanilla_tags if (k.startswith("enchantable/") or k in {"swords","axes","pickaxes","shovels","hoes","head_armor","chest_armor","leg_armor","foot_armor","trimmable_armor"}) and base in members(k))
  for k in names:wanted.setdefault(k,[]).append(ns+":"+id)
 for name,ids in wanted.items():
  p=target/(name+".json");d=json.loads(p.read_text()) if p.exists() else {"replace":False,"values":[]}
  d["replace"]=False;d["values"]=list(dict.fromkeys(d.get("values",[])+ids));write(p,d)
 print(ns,":",len(mapping),"equipment items, ",len(wanted),"vanilla tags")
tags(F,"fishingfrontier",fmap);tags(B,"frontierbosses",bmap)
# Actual fishing enchantment effects on the custom catches. Standard fishing
# already inherits vanilla Lure timing from FishingRodItem.
(J/"RodEnchantments.java").write_text('''package dev.fishingfrontier;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.Enchantments;
final class RodEnchantments {
 static int level(ServerLevel w,ItemStack st,ResourceKey<Enchantment> key){
  return w.registryAccess().registryOrThrow(Registries.ENCHANTMENT).getHolder(key)
    .map(h->EnchantmentHelper.getItemEnchantmentLevel(h,st)).orElse(0);
 }
 static int luck(ServerLevel w,ItemStack st){return level(w,st,Enchantments.LUCK_OF_THE_SEA)*8;}
 static int wait(ServerLevel w,ItemStack st,int base){return Math.max(20,base-10*level(w,st,Enchantments.LURE));}
}
''')
p=J/"FishingEvents.java";s=p.read_text();s=rep(s,"RodSpecialty.luck(rod.rod.id(),w,pos)","RodSpecialty.luck(rod.rod.id(),w,pos)+RodEnchantments.luck(w,held)");p.write_text(s)
p=J/"SpecialFishing.java";s=p.read_text()
s=rep(s,"RodSpecialty.luck(r.rod.id(),q.world,q.pos)","RodSpecialty.luck(r.rod.id(),q.world,q.pos)+RodEnchantments.luck(q.world,q.stack)")
s,n=re.subn(r'rod\.rod\.id\(\)\.equals\("primordial_fishing_rod"\)\?80:60',r'RodEnchantments.wait((ServerLevel)p.level(),p.getItemInHand(hand),rod.rod.id().equals("primordial_fishing_rod")?80:60)',s,count=1)
assert n==1
# Resolve the actual parameter identifiers, rather than assuming player/hand.
m=re.search(r'static boolean tryCast\(ServerPlayer\s+(\w+),\s*FrontierRod\s+\w+,\s*InteractionHand\s+(\w+)\)',s)
assert m
s=s.replace("RodEnchantments.wait((ServerLevel)p.level(),p.getItemInHand(hand),","RodEnchantments.wait((ServerLevel)"+m[1]+".level(),"+m[1]+".getItemInHand("+m[2]+"),")
p.write_text(s)
# Server startup verifies tags on actual registered items; guard against
# missing tags or accidental conversion of a weapon into the wrong category.
for root,ns,mapping in [(F,"fishingfrontier",fmap),(B,"frontierbosses",bmap)]:
 jj=root/"src/main/java/dev"/ns;p=jj/"WorldgenSmoke.java";s=p.read_text()
 if ns=="fishingfrontier":
  main="FishingFrontier"
 else:main="FrontierBosses"
 pairs=[]
 for id,base in mapping.items():
  for tag in sorted(essential(base)):
   if tag.startswith("enchantable/") and tag!="enchantable/vanishing":pairs.append((id,tag))
 code='''   for(String[] pair:new String[][]{'''+','.join('{'+json.dumps(id)+','+json.dumps(tag)+'}' for id,tag in pairs)+'''}){
    var tag=net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.ITEM,net.minecraft.resources.ResourceLocation.withDefaultNamespace(pair[1]));
    if(!new net.minecraft.world.item.ItemStack('''+main+'''.item(pair[0])).is(tag)){fail(server,"Missing enchantment tag "+pair[0]+" "+pair[1]);return;}
   }
   System.out.println("FRONTIER_ENCHANTMENT_TAGS_PASS");
'''
 s=rep(s,"  if(job==null){","  if(job==null){\n"+code);p.write_text(s)
assert before=={id:hashlib.sha256((FI/(id+".png")).read_bytes()).hexdigest() for id in fish}
# Regenerate actual packaged previews, excluding cast frames and retired gear.
preview_scope={"Image":Image,"ImageDraw":ImageDraw};src=Path("v13/art.py").read_text()
exec("def preview("+src.split("def preview(",1)[1].split("preview(sorted",1)[0],preview_scope)
preview=preview_scope["preview"]
legacy=set(re.findall(r'"([^"]+)"',re.search(r'LEGACY=Set.of\((.*?)\);',(J/"Expansion.java").read_text(),re.S)[1]))
fp=[p for p in sorted(FI.glob("*.png")) if p.stem not in legacy and not p.stem.endswith("_cast")]
preview(fp,"fishing-frontier-textures.png")
preview([p for p in fp if p.stem not in fish],"frontier-equipment-and-materials.png")
preview([FI/(id+".png") for id in crate_colors],"frontier-crates.png")
preview([FI/("astral_"+part+".png") for part in ("helmet","chestplate","leggings","boots","sword","pickaxe","axe","shovel","hoe")],"frontier-astral-set.png")
retired={"riverguard_ward","spectral_anchor","frostheart","tidal_scepter","forge_heart","rift_pearl","timeglass","seven_seas_scepter"}
bp=[p for p in sorted(BI.glob("*.png")) if p.stem not in retired and not p.stem.endswith("_trophy") and not re.search(r"_pulling_\d$|_arrow$|_firework$",p.stem)]
preview(bp,"frontier-bosses-textures.png")
preview([BI/(id+".png") for id in bmap]+[BI/(id+".png") for id in ("guardian_scale","captains_hook","frostjaw_fang","abyssal_crown","infernal_essence","void_lantern","chrono_core","primordial_essence","leviathan_scale","crown_of_the_seven_seas")],"frontier-boss-rewards.png")
preview([BI/(id+".png") for id in ("mossy_idol","cursed_anchor","frozen_relic","abyssal_sigil","molten_heart","astral_pearl","broken_hourglass","heart_of_the_seven_seas")],"frontier-compasses.png")
for root,old,new in [(F,"1.1.6","1.1.7"),(B,"1.2.5","1.2.6")]:
 for p in [root/"build.gradle",root/"src/main/resources/META-INF/neoforge.mods.toml"]:p.write_text(rep(p.read_text(),old,new))
print("Cleaned item pixel art, preserved every approved fish, added cast sprites, enchantment tags and custom fishing enchantment effects.")
