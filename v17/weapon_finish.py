from pathlib import Path
import json,re
from PIL import Image,ImageDraw
B=Path("FrontierBosses-source");J=B/"src/main/java/dev/frontierbosses";A=B/"src/main/resources/assets/frontierbosses";I=A/"textures/item";M=A/"models/item"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2))
# Convert two redundant ranged rewards into melee sidegrades. Keep registry
# names unchanged so already-owned equipment is migrated automatically.
p=J/"BossGear.java";s=p.read_text()
m=re.search(r'static final String\[\] TYPES=\{([^}]+)\};',s);assert m
types=json.loads("["+m[1]+"]");types[4]="sword";types[12]="sword"
s=s[:m.start(1)]+",".join(json.dumps(x) for x in types)+s[m.end(1):]
s=rep(s,'case "trident"->new RelicTrident(i);','case "trident"->new RelicTrident(i);\n   case "sword"->new RelicSword(i);')
s=rep(s,' static final class RelicBow extends BowItem {',''' static final class RelicSword extends SwordItem {
  final int i;RelicSword(int i){super(Tiers.NETHERITE,new Item.Properties().attributes(SwordItem.createAttributes(Tiers.NETHERITE,i==4?4:5,-2.4f)));this.i=i;}
  @Override public InteractionResultHolder<ItemStack> use(Level w,Player p,InteractionHand h){return p.isShiftKeyDown()?activate(i,w,p,h):super.use(w,p,h);}
  @Override public void appendHoverText(ItemStack s,TooltipContext c,List<Component> lines,TooltipFlag f){super.appendHoverText(s,c,lines,f);tooltip(i,lines);}
 }
 static final class RelicBow extends BowItem {''')
s=s.replace('Glacial lance: strike and chill the hostile mob you aim at.','Glacial slash: strike and chill a nearby hostile mob.').replace('Time fracture: strike and slow the hostile mob you aim at.','Time fracture: strike and slow a nearby hostile mob.')
s=rep(s,'var targets=aimed(p,w,18,cone);','var targets=aimed(p,w,(id==4||id==12)?6:18,cone);')
p.write_text(s)
# Sword names, tags and native-style original 16px silhouettes.
lang=A/"lang/en_us.json";d=json.loads(lang.read_text())
d["item.frontierbosses.glacier_trident"]="Glacier Sword";d["item.frontierbosses.chronos_crossbow"]="Chronos Blade";write(lang,d)
tags=B/"src/main/resources/data/minecraft/tags/item"
for kind,id in [("trident","glacier_trident"),("crossbow","chronos_crossbow")]:
 p=tags/"enchantable"/(kind+".json");d=json.loads(p.read_text());d["values"].remove("frontierbosses:"+id);write(p,d)
for path in [tags/"swords.json",tags/"enchantable"/"sword.json",tags/"enchantable"/"sharp_weapon.json",tags/"enchantable"/"weapon.json"]:
 d=json.loads(path.read_text()) if path.exists() else {"replace":False,"values":[]}
 for id in ["glacier_trident","chronos_crossbow"]:
  key="frontierbosses:"+id
  if key not in d["values"]:d["values"].append(key)
 write(path,d)
def draw_sword(id,colors,style):
 o,b,h,g=[tuple(bytes.fromhex(c))+(255,) for c in colors]
 im=Image.new("RGBA",(16,16));d=ImageDraw.Draw(im)
 d.line([(2,13),(12,3)],fill=o,width=4)
 d.line([(5,10),(13,2)],fill=b,width=3)
 d.line([(6,9),(13,2)],fill=h,width=1)
 d.point((14,1),fill=g)
 d.line([(2,9),(6,13)],fill=o,width=3)
 d.line([(2,9),(6,13)],fill=b,width=1)
 d.line([(1,14),(4,11)],fill=o,width=3)
 d.line([(1,14),(3,12)],fill=g,width=1)
 if style==0:
  for x,y in [(8,6),(10,4),(12,2)]:d.point((x-2,y),fill=h)
  d.point((4,10),fill=g)
 else:
  d.line([(3,8),(7,12)],fill=g,width=1);d.rectangle((4,9,5,10),fill=b)
 im.save(I/(id+".png"))
 write(M/(id+".json"),{"parent":"minecraft:item/handheld","textures":{"layer0":"frontierbosses:item/"+id}})
draw_sword("glacier_trident",("213e56","5c95bd","b9edff","efffff"),0)
draw_sword("chronos_crossbow",("483729","af8240","e4bb68","fff1b5"),1)
# Rebuild all ranged weapon states explicitly. Vanilla model names and
# texture names do not always match (crossbow_arrow vs crossbow_arrow,
# or inherited texture slots). Never assume an earlier overlay made a PNG.
import io
scope={};src=Path("v17/vanilla_rewards.py").read_text()
exec(src[:src.index("# Vanilla-sized inventory icons.")],scope)
jar=scope["jar"];native=scope["native"];recolor=scope["recolor"];palettes=scope["palettes"]
for id,kind,tier in [("riverbound_bow","bow",0),("phantom_crossbow","crossbow",1),("ember_crossbow","crossbow",4),("void_bow","bow",5)]:
 root=json.loads(jar.read("assets/minecraft/models/item/"+kind+".json"))
 display=root.get("display",{})
 states=[("",kind if kind=="bow" else "crossbow_standby",None)]
 for n in range(3):
  pred={"pulling":1}
  if n:pred["pull"]=[0,.65,.9][n] if kind=="bow" else [0,.58,1][n]
  states.append(("_pulling_"+str(n),kind+"_pulling_"+str(n),pred))
 if kind=="crossbow":states.extend([("_arrow","crossbow_arrow",{"charged":1}),("_firework","crossbow_firework",{"charged":1,"firework":1})])
 overrides=[]
 for suffix,base,pred in states:
  im=recolor(native(base),palettes[tier]);im=im.resize((16,16),Image.Resampling.NEAREST)
  # Small attached embellishments, consistent across draw states.
  draw=ImageDraw.Draw(im);px=im.load();opaque=[(x,y) for y in range(16) for x in range(16) if px[x,y][3]]
  if opaque:
   for tx,ty,dx,dy in ([(3,3,-1,0),(11,12,0,1)] if tier==0 else [(2,4,-1,0),(12,3,1,-1)] if tier==1 else [(3,3,0,-1),(13,5,1,0)] if tier==4 else [(7,2,0,-1),(13,10,1,0)]):
    x,y=min(opaque,key=lambda q:(q[0]-tx)**2+(q[1]-ty)**2)
    draw.point((x,y),fill=(*bytes.fromhex(palettes[tier][3]),255))
    if 0<=x+dx<16 and 0<=y+dy<16:draw.point((x+dx,y+dy),fill=(*bytes.fromhex(palettes[tier][1]),255))
  im.save(I/(id+suffix+".png"))
  model={"parent":"minecraft:item/generated","textures":{"layer0":"frontierbosses:item/"+id+suffix},"display":display}
  write(M/(id+suffix+".json"),model)
  if pred is not None:overrides.append({"predicate":pred,"model":"frontierbosses:item/"+id+suffix})
 model=json.loads((M/(id+".json")).read_text());model["overrides"]=overrides;write(M/(id+".json"),model)
# A separate 64x32 model texture is used for held/throwing and in-flight
# trident geometry. Use vanilla ThrownTrident.getPickupItemStackOrigin
# via a client mixin redirect only if mappings match; renderer below uses
# a direct accessor to the entity's synchronized weapon stack.
for id,colors in [("royal_tide_trident",("254b60","589ea6","a3e1df","dcd991")),("leviathan_trident",("273d47","638f99","a4cbd0","ffe0a2"))]:
 o,b,h,g=[tuple(bytes.fromhex(c))+(255,) for c in colors]
 im=Image.new("RGBA",(16,16));d=ImageDraw.Draw(im)
 d.line([(1,14),(11,4)],fill=o,width=3);d.line([(2,13),(11,4)],fill=b,width=1)
 d.line([(6,3),(12,9)],fill=o,width=3);d.line([(6,3),(12,9)],fill=h,width=1)
 for x,y in [(6,3),(9,5),(12,8)]:
  d.line([(x,y),(x+3,y-3)],fill=o,width=2);d.line([(x,y),(x+3,y-3)],fill=g,width=1)
 im.save(I/(id+".png"))
# Use the actual vanilla trident render UV layout, recoloring only
# opaque pixels. A custom entity renderer can select the reward texture.
scope={};src=Path("v17/vanilla_rewards.py").read_text()
exec(src[:src.index("def native(name):")],scope);jar=scope["jar"]
import io
base=Image.open(io.BytesIO(jar.read("assets/minecraft/textures/entity/trident.png"))).convert("RGBA")
entity=A/"textures/entity";entity.mkdir(parents=True,exist_ok=True)
for id,pal in [("royal_tide_trident",("193b4e","61b8bd","d7e8ba")),("leviathan_trident",("203740","7ebbbf","ffe0a2"))]:
 colors=[tuple(bytes.fromhex(c)) for c in pal];out=base.copy();data=[]
 for r,g,b,a in base.getdata():
  if not a:data.append((0,0,0,0));continue
  t=(r*.299+g*.587+b*.114)/255*2;n=min(1,int(t));f=t-n
  data.append((*[round(x+(y-x)*f) for x,y in zip(colors[n],colors[n+1])],a))
 out.putdata(data);out.save(entity/(id+".png"))
# Model property for fireworks: actual charged projectile component.
p=J/"RewardClient.java";s=p.read_text()
s=rep(s,'if(cross)ItemProperties.register(item,key("charged"),(st,w,m,seed)->CrossbowItem.isCharged(st)?1:0);','''if(cross){
     ItemProperties.register(item,key("charged"),(st,w,m,seed)->CrossbowItem.isCharged(st)?1:0);
     ItemProperties.register(item,key("firework"),(st,w,m,seed)->st.getOrDefault(net.minecraft.core.component.DataComponents.CHARGED_PROJECTILES,net.minecraft.world.item.component.ChargedProjectiles.EMPTY).contains(net.minecraft.world.item.Items.FIREWORK_ROCKET)?1:0);
    }''')
p.write_text(s)
# Tag the vanilla thrown entity using its synced custom name. This keeps
# loyalty, Riptide, enchantments, pickup and damage behavior in vanilla.
(J/"RewardTridentStyle.java").write_text('''package dev.frontierbosses;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.projectile.ThrownTrident;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
@EventBusSubscriber(modid=FrontierBosses.ID)
public final class RewardTridentStyle {
 @SubscribeEvent public static void join(EntityJoinLevelEvent e){
  if(e.getLevel().isClientSide()||!(e.getEntity() instanceof ThrownTrident t))return;
  var st=t.getWeaponItem();if(st==null)return;
  for(String id:new String[]{"royal_tide_trident","leviathan_trident"})if(st.is(FrontierBosses.item(id))){
   t.setCustomName(Component.literal("frontierbosses:"+id));t.setCustomNameVisible(false);return;
  }
 }
}
''')
(J/"RewardTridentRenderer.java").write_text('''package dev.frontierbosses;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.TridentModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ThrownTridentRenderer;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.projectile.ThrownTrident;
public final class RewardTridentRenderer extends EntityRenderer<ThrownTrident>{
 private final TridentModel model;
 private final ThrownTridentRenderer vanilla;
 public RewardTridentRenderer(EntityRendererProvider.Context context){super(context);model=new TridentModel(context.bakeLayer(ModelLayers.TRIDENT));vanilla=new ThrownTridentRenderer(context);}
 static String variant(ThrownTrident t){
  var name=t.getCustomName();if(name==null)return "";
  String s=name.getString();
  return s.equals("frontierbosses:royal_tide_trident")?"royal_tide_trident":s.equals("frontierbosses:leviathan_trident")?"leviathan_trident":"";
 }
 @Override public ResourceLocation getTextureLocation(ThrownTrident t){
  String id=variant(t);
  return id.isEmpty()?ThrownTridentRenderer.TRIDENT_LOCATION:ResourceLocation.fromNamespaceAndPath(FrontierBosses.ID,"textures/entity/"+id+".png");
 }
 @Override public void render(ThrownTrident t,float yaw,float partial,PoseStack pose,MultiBufferSource buffers,int light){
  if(variant(t).isEmpty()){vanilla.render(t,yaw,partial,pose,buffers,light);return;}
  pose.pushPose();
  pose.mulPose(Axis.YP.rotationDegrees(Mth.lerp(partial,t.yRotO,t.getYRot())-90));
  pose.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(partial,t.xRotO,t.getXRot())+90));
  model.renderToBuffer(pose,ItemRenderer.getFoilBufferDirect(buffers,model.renderType(getTextureLocation(t)),false,t.isFoil()),light,OverlayTexture.NO_OVERLAY);
  pose.popPose();
 }
}
''')
p=J/"RewardClient.java";s=p.read_text()
s=rep(s,' static ResourceLocation key(String path)', ''' @SubscribeEvent public static void renderers(net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterRenderers e){
  e.registerEntityRenderer(net.minecraft.world.entity.EntityType.TRIDENT,RewardTridentRenderer::new);
 }
 static ResourceLocation key(String path)''')
p.write_text(s)
# Actual texture sheet reflects the changed swords and tridents.
ids=["riverbound_bow","phantom_crossbow","glacier_trident","royal_tide_trident","ember_crossbow","void_bow","chronos_crossbow","leviathan_trident","guardian_scale","captains_hook","frostjaw_fang","abyssal_crown","infernal_essence","void_lantern","chrono_core","primordial_essence","leviathan_scale","crown_of_the_seven_seas"]
sheet=Image.new("RGB",(6*128,3*112),(180,180,180));d=ImageDraw.Draw(sheet)
for i,id in enumerate(ids):
 x=i%6*128;y=i//6*112;im=Image.open(I/(id+".png")).convert("RGBA").resize((64,64),Image.Resampling.NEAREST);sheet.paste(im,(x+32,y+4),im)
 words=lang and json.loads(lang.read_text()).get("item.frontierbosses."+id,id.replace("_"," ").title()).split()
 d.text((x+5,y+76)," ".join(words[:-1]),fill=(30,30,30));d.text((x+5,y+90),words[-1],fill=(30,30,30))
sheet.save("frontier-boss-rewards.png")
for path in [B/"build.gradle",B/"src/main/resources/META-INF/neoforge.mods.toml"]:
 path.write_text(rep(path.read_text(),"1.2.4","1.2.5"))
print("Added frost and time swords; improved remaining weapon textures; generated matched trident entity textures.")
