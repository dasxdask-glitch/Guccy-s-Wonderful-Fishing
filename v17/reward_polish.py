from pathlib import Path
from PIL import Image,ImageDraw
import json,re,io,zipfile,urllib.request,hashlib
B=Path("FrontierBosses-source");J=B/"src/main/java/dev/frontierbosses";A=B/"src/main/resources/assets/frontierbosses";I=A/"textures/item";M=A/"models/item"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
def write(p,data):p.write_text(json.dumps(data,indent=2))
# Preserve existing registry IDs and normal weapon mechanics.
p=J/"BossGear.java";s=p.read_text()
notes=[
"River volley: strikes up to three hostile mobs in front of you.",
"Reef shelter: restore 4 health and replenish air.",
"Spectral shot: a focused strike that marks its target.",
"Anchor pull: draw nearby non-boss hostile mobs toward you.",
"Glacial lance: strike and chill the hostile mob you aim at.",
"Frost pulse: slow nearby hostile mobs for 4 seconds.",
"Tidal spear: a focused strike with a stronger underwater bonus.",
"Undertow: repel nearby non-boss hostile mobs and restore air.",
"Ember bolt: strike a hostile mob and ignite it.",
"Forge blessing: extinguish yourself and repair 12 durability on the offhand item.",
"Void shot: strike a hostile mob and briefly lift it if it is not a boss.",
"Rift step: blink up to 5 blocks forward to a clear space.",
"Time fracture: strike and slow the hostile mob you aim at.",
"Timeglass: repair 24 durability on the offhand item.",
"Leviathan surge: strike up to four hostile mobs in front of you.",
"Ocean sanctuary: heal 6 health and remove poison and wither."
]
s,n=re.subn(r'static final String\[\] NOTES=\{[^\n]+\};','static final String[] NOTES={'+','.join(json.dumps(x) for x in notes)+'};',s,count=1);assert n==1
start=s.index("   p.getPersistentData().putLong(\"frontierbosses_gear_ready\",now+1800);")
end=s.index("   w.sendParticles(",start)
s=s[:start]+'''   boolean success=power(i,p,w);
   if(!success){p.displayClientMessage(Component.literal("No valid target or destination.").withStyle(ChatFormatting.GRAY),true);return InteractionResultHolder.fail(st);}
   p.getPersistentData().putLong("frontierbosses_gear_ready",now+1800);
'''+s[end:]
start=s.index(" static List<Monster> near(");end=s.index(" static final class RelicBow",start)
s=s[:start]+''' static List<Monster> near(ServerPlayer p,ServerLevel w,double range){
  return w.getEntitiesOfClass(Monster.class,p.getBoundingBox().inflate(range),m->m.isAlive()&&m.distanceToSqr(p)<=range*range&&p.hasLineOfSight(m));
 }
 static List<Monster> aimed(ServerPlayer p,ServerLevel w,double range,double cone){
  Vec3 look=p.getLookAngle(),eye=p.getEyePosition();
  return near(p,w,range).stream().filter(m->m.getBoundingBox().getCenter().subtract(eye).normalize().dot(look)>=cone)
   .sorted(Comparator.comparingDouble(m->m.distanceToSqr(p))).toList();
 }
 static boolean repair(ServerPlayer p,int amount){
  ItemStack st=p.getOffhandItem();if(!st.isDamageableItem()||st.getDamageValue()==0)return false;
  st.setDamageValue(Math.max(0,st.getDamageValue()-amount));return true;
 }
 static void push(Player p,Monster m,double strength){
  if(m instanceof FrontierBoss)return;
  Vec3 v=m.position().subtract(p.position());if(v.lengthSqr()<.01)return;
  v=v.normalize().scale(strength);m.push(v.x,.1,v.z);
 }
 static boolean strike(ServerPlayer p,ServerLevel w,int id,int max,float damage,double cone){
  var targets=aimed(p,w,18,cone);if(targets.isEmpty())return false;
  int hit=0;
  for(Monster m:targets){
   if(hit++>=max)break;
   m.hurt(w.damageSources().playerAttack(p),damage);
   switch(id){
    case 2->m.addEffect(new MobEffectInstance(MobEffects.GLOWING,160));
    case 4->{m.setTicksFrozen(Math.max(m.getTicksFrozen(),120));if(!(m instanceof FrontierBoss))m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,80,1));}
    case 8->m.setRemainingFireTicks(80);
    case 10->{if(!(m instanceof FrontierBoss))m.addEffect(new MobEffectInstance(MobEffects.LEVITATION,25));}
    case 12->{if(!(m instanceof FrontierBoss))m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,80,1));}
   }
   Vec3 v=m.getBoundingBox().getCenter();w.sendParticles(Bosses.particle(id/2),v.x,v.y,v.z,6,.25,.25,.25,.02);
  }
  return true;
 }
 static boolean blink(ServerPlayer p,ServerLevel w){
  Vec3 from=p.position(),dir=p.getLookAngle();Vec3 best=null;
  for(int i=1;i<=10;i++){
   Vec3 next=from.add(dir.scale(i*.5));
   if(!w.hasChunkAt(net.minecraft.core.BlockPos.containing(next))||!w.getWorldBorder().isWithinBounds(net.minecraft.core.BlockPos.containing(next))||
      !w.noCollision(p,p.getBoundingBox().move(next.subtract(from))))break;
   best=next;
  }
  if(best==null||best.distanceToSqr(from)<1)return false;
  p.teleportTo(best.x,best.y,best.z);p.fallDistance=0;return true;
 }
 static boolean power(int i,ServerPlayer p,ServerLevel w){
  switch(i){
   case 0:return strike(p,w,i,3,7,.80);
   case 1:{p.heal(4);p.setAirSupply(p.getMaxAirSupply());return true;}
   case 2:return strike(p,w,i,1,13,.94);
   case 3:{var mobs=near(p,w,7).stream().filter(m->!(m instanceof FrontierBoss)).toList();if(mobs.isEmpty())return false;for(Monster m:mobs)push(p,m,-.65);return true;}
   case 4:return strike(p,w,i,1,14,.91);
   case 5:{var mobs=near(p,w,7).stream().filter(m->!(m instanceof FrontierBoss)).toList();if(mobs.isEmpty())return false;for(Monster m:mobs){m.setTicksFrozen(Math.max(m.getTicksFrozen(),100));m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,80,1));}return true;}
   case 6:return strike(p,w,i,1,p.isInWater()?18:12,.91);
   case 7:{for(Monster m:near(p,w,7))push(p,m,.95);p.setAirSupply(p.getMaxAirSupply());return true;}
   case 8:return strike(p,w,i,1,15,.93);
   case 9:{boolean repaired=repair(p,12);boolean burning=p.isOnFire();p.clearFire();return repaired||burning;}
   case 10:return strike(p,w,i,1,16,.91);
   case 11:return blink(p,w);
   case 12:return strike(p,w,i,1,18,.94);
   case 13:return repair(p,24);
   case 14:return strike(p,w,i,4,18,.76);
   case 15:{p.heal(6);p.removeEffect(MobEffects.POISON);p.removeEffect(MobEffects.WITHER);return true;}
   default:return false;
  }
 }
'''+s[end:]
p.write_text(s)
# Original boss drops: specific active effects, preserved crafting uses.
p=J/"BossRewardItem.java";s=p.read_text()
spec={
"guardian_scale":("Replenish your air and remove Mining Fatigue.","server.setAirSupply(server.getMaxAirSupply());server.removeEffect(MobEffects.DIG_SLOWDOWN);"),
"captains_hook":("Pull nearby non-boss hostile mobs toward you.","for(var m:BossGear.near(server,(net.minecraft.server.level.ServerLevel)w,6))BossGear.push(server,m,-.55);"),
"frostjaw_fang":("Chill nearby non-boss hostile mobs for 4 seconds.","for(var m:BossGear.near(server,(net.minecraft.server.level.ServerLevel)w,6))if(!(m instanceof FrontierBoss)){m.setTicksFrozen(Math.max(100,m.getTicksFrozen()));m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,80,0));}"),
"abyssal_crown":("Restore 4 health and clear Poison.","server.heal(4);server.removeEffect(MobEffects.POISON);"),
"infernal_essence":("Extinguish yourself and gain 8 seconds of Fire Resistance.","server.clearFire();server.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE,160,0));"),
"void_lantern":("Reveal nearby hostile mobs for 12 seconds.","for(var m:BossGear.near(server,(net.minecraft.server.level.ServerLevel)w,16))m.addEffect(new MobEffectInstance(MobEffects.GLOWING,240));"),
"chrono_core":("Restore 16 durability to your offhand item.","BossGear.repair(server,16);"),
"primordial_essence":("Restore 6 health immediately.","server.heal(6);"),
"leviathan_scale":("Grant four temporary extra health points for 12 seconds.","server.addEffect(new MobEffectInstance(MobEffects.ABSORPTION,240,0));")}
for id,(note,code) in spec.items():
 s,n=re.subn(r'case "'+id+r'"->"[^"]+";',f'case "{id}"->"{note}";',s,count=1);assert n==1,id
 s,n=re.subn(r'case "'+id+r'"->server\.addEffect\([^;]+;',f'case "{id}"->{{{code}}}',s,count=1);assert n==1,id
s=rep(s,'default->"Resistance I and Swiftness I for 8 seconds";','default->"Restore 6 health, replenish air and clear Poison and Wither.";')
s=rep(s,'default->{server.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,160,0));server.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,160,0));}','default->{server.heal(6);server.setAirSupply(server.getMaxAirSupply());server.removeEffect(MobEffects.POISON);server.removeEffect(MobEffects.WITHER);}')
p.write_text(s)
# Native item predicates are registered for the actual custom item IDs,
# otherwise a copied bow model never changes its draw texture.
(J/"RewardClient.java").write_text('''package dev.frontierbosses;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CrossbowItem;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
@EventBusSubscriber(modid=FrontierBosses.ID,bus=EventBusSubscriber.Bus.MOD,value=Dist.CLIENT)
public final class RewardClient {
 static ResourceLocation key(String path){return ResourceLocation.withDefaultNamespace(path);}
 @SubscribeEvent public static void setup(FMLClientSetupEvent e){
  e.enqueueWork(()->{
   for(int i=0;i<BossGear.IDS.length;i++){
    String kind=BossGear.TYPES[i];if(!kind.equals("bow")&&!kind.equals("crossbow"))continue;
    var item=FrontierBosses.item(BossGear.IDS[i]);boolean cross=kind.equals("crossbow");
    ItemProperties.register(item,key("pulling"),(st,w,m,seed)->m!=null&&m.isUsingItem()&&m.getUseItem()==st&&(!cross||!CrossbowItem.isCharged(st))?1:0);
    ItemProperties.register(item,key("pull"),(st,w,m,seed)->m==null||m.getUseItem()!=st?0:(st.getUseDuration(m)-m.getUseItemRemainingTicks())/(cross?25f:20f));
    if(cross)ItemProperties.register(item,key("charged"),(st,w,m,seed)->CrossbowItem.isCharged(st)?1:0);
   }
  });
 }
}
''')
# Use the version-matched native bow/crossbow model transforms and draw
# silhouettes, recolored by boss theme. Tridents use a separate grip model.
def getjson(url):
 with urllib.request.urlopen(url,timeout=60) as f:return json.load(f)
manifest=getjson("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json")
meta=getjson(next(v["url"] for v in manifest["versions"] if v["id"]=="1.21.1"))
info=meta["downloads"]["client"]
with urllib.request.urlopen(info["url"],timeout=120) as f:raw=f.read()
assert hashlib.sha1(raw).hexdigest()==info["sha1"];jar=zipfile.ZipFile(io.BytesIO(raw))
def native_model(name):return json.loads(jar.read("assets/minecraft/models/item/"+name+".json"))
def native_icon(name):return Image.open(io.BytesIO(jar.read("assets/minecraft/textures/item/"+name+".png"))).convert("RGBA")
palettes=[("193c30","4a936e","b6e4a8"),("283247","687c9b","c7e1ed"),("224764","6eb2d5","e1faff"),("1e4057","388ca8","a4eee2"),("572922","bb5030","ffce77"),("302244","8050b5","dcb4f5"),("51402b","b38b40","ffe4a3"),("244454","60a5b2","ffe5a7")]
def colorize(im,pal):
 a,b,c=[tuple(bytes.fromhex(x)) for x in pal];out=im.copy();data=[]
 for r,g,z,alpha in im.getdata():
  if not alpha:data.append((0,0,0,0));continue
  t=(r*.299+g*.587+z*.114)/255
  lo,hi,f=(a,b,t*2) if t<.5 else (b,c,(t-.5)*2)
  data.append((*[round(x+(y-x)*f) for x,y in zip(lo,hi)],alpha))
 out.putdata(data);return out
# Retain the distinct original trident sprite silhouettes, reduce clutter.
ids=["riverbound_bow","riverguard_ward","phantom_crossbow","spectral_anchor","glacier_trident","frostheart","royal_tide_trident","tidal_scepter","ember_crossbow","forge_heart","void_bow","rift_pearl","chronos_crossbow","timeglass","leviathan_trident","seven_seas_scepter"]
kinds=["bow","relic","crossbow","relic","trident","relic","trident","relic","crossbow","relic","bow","relic","crossbow","relic","trident","relic"]
def tex(id):return "frontierbosses:item/"+id
for index,(id,kind) in enumerate(zip(ids,kinds)):
 if kind in ("bow","crossbow"):
  base="bow" if kind=="bow" else "crossbow"
  mdl=native_model(base)
  # Crossbow standby texture has a different name from the model.
  for key,val in mdl.get("textures",{}).items():
   if val.startswith("minecraft:item/"):
    image=val.rsplit("/",1)[1]
    colorize(native_icon(image),palettes[index//2]).save(I/(id+".png"))
    mdl["textures"][key]=tex(id)
  overrides=[]
  for override in mdl.get("overrides",[]):
   if "firework" in override["predicate"]:continue
   source=override["model"].split("/")[-1];suffix=source[len(base):]
   sub=native_model(source)
   for key,val in sub.get("textures",{}).items():
    if val.startswith("minecraft:item/"):
     colorize(native_icon(val.rsplit("/",1)[1]),palettes[index//2]).save(I/(id+suffix+".png"));sub["textures"][key]=tex(id+suffix)
   # Explicit display inheritance from the custom idle model, without
   # inheriting its predicate list (which would recurse).
   sub["parent"]="minecraft:item/generated";sub["display"]=mdl.get("display",{})
   write(M/(id+suffix+".json"),sub)
   overrides.append({"predicate":override["predicate"],"model":tex(id+suffix)})
  mdl["overrides"]=overrides;write(M/(id+".json"),mdl)
 else:
  im=Image.open(I/(id+".png")).convert("RGBA")
  if kind=="trident":im=Image.open(I/(id+".png")).convert("RGBA")
  # Sharpen the 32px icons without changing the original theme.
  alpha=im.getchannel("A");im=im.convert("RGB").quantize(colors=18,dither=Image.Dither.NONE).convert("RGBA");im.putalpha(alpha);im.save(I/(id+".png"))
  model={"parent":"minecraft:item/handheld" if kind=="trident" or id in ("spectral_anchor","tidal_scepter","seven_seas_scepter") else "minecraft:item/generated","textures":{"layer0":tex(id)}}
  if kind=="trident":
   model["display"]={"thirdperson_righthand":{"rotation":[0,-90,55],"translation":[0,4,.5],"scale":[1.25,1.25,1.25]},"thirdperson_lefthand":{"rotation":[0,90,-55],"translation":[0,4,.5],"scale":[1.25,1.25,1.25]},"firstperson_righthand":{"rotation":[0,-90,25],"translation":[1,3,1],"scale":[1.1,1.1,1.1]},"firstperson_lefthand":{"rotation":[0,90,-25],"translation":[1,3,1],"scale":[1.1,1.1,1.1]}}
  write(M/(id+".json"),model)
# Old talisman icons remain compact; hook, fang and lantern get proper grip.
for id in list(spec)+["crown_of_the_seven_seas"]:
 path=M/(id+".json");model=json.loads(path.read_text())
 model["parent"]="minecraft:item/handheld" if id in ("captains_hook","frostjaw_fang","void_lantern") else "minecraft:item/generated"
 write(path,model)
# Refresh preview sheets with actual idle sprites, not animation subframes.
sheet=Image.new("RGB",(8*112,4*96),(180,180,180));d=ImageDraw.Draw(sheet)
allids=ids+list(spec)+["crown_of_the_seven_seas"]
for i,id in enumerate(allids):
 x=i%8*112;y=i//8*96;im=Image.open(I/(id+".png")).convert("RGBA").resize((64,64),Image.Resampling.NEAREST);sheet.paste(im,(x+24,y+1),im)
 words=id.replace("_"," ").title().split();d.text((x+4,y+67)," ".join(words[:-1]),fill=(30,30,30));d.text((x+4,y+79),words[-1],fill=(30,30,30))
sheet.save("frontier-boss-rewards.png")
p=B/"build.gradle";p.write_text(rep(p.read_text(),"version = '1.2.0'","version = '1.2.1'"))
p=B/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(rep(p.read_text(),'version="1.2.0"','version="1.2.1"'))
print("Reworked all 26 boss rewards, native bow/crossbow draw models, held trident/relic transforms and distinct active abilities.")
