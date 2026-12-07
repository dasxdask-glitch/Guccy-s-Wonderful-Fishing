from pathlib import Path
from PIL import Image,ImageDraw
import hashlib
F=Path("FishingFrontier-Expanded-source");J=F/"src/main/java/dev/fishingfrontier"
A=F/"src/main/resources/assets/fishingfrontier";I=A/"textures/item"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
parts="sword pickaxe axe shovel hoe helmet chestplate leggings boots".split()
# Reduce detail only on the approved Astral inventory art. Preserve the
# silhouette, dark purple base, magenta color and celestial motifs.
for part in parts:
 p=I/("astral_"+part+".png");im=Image.open(p).convert("RGBA")
 im=im.resize((24,24),Image.Resampling.BOX)
 alpha=im.getchannel("A").point(lambda x:255 if x>=128 else 0)
 rgb=im.convert("RGB").quantize(colors=10,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert("RGBA")
 rgb.putalpha(alpha);rgb.save(p)
# Server-side effects only. No replacement item IDs or changes to armor stats.
(J/"AstralPowers.java").write_text('''package dev.fishingfrontier;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
@EventBusSubscriber(modid=FishingFrontier.ID)
public final class AstralPowers {
 static final Map<String,String> NOTES=Map.of(
  "helmet","Celestial Breath: water breathing while submerged.",
  "chestplate","Star Shield: absorption I for 15s below half health. 120s cooldown.",
  "leggings","Astral Stride: speed I while worn.",
  "boots","Feather of Stars: slow falling while sneaking in midair.",
  "sword","Starfire: strength I for 10s.",
  "pickaxe","Crystal Resonance: haste II for 20s.",
  "axe","Comet Edge: haste III for 8s.",
  "shovel","Stardust Trail: speed II and jump boost I for 15s.",
  "hoe","Harvest Moon: saturation and regeneration I for 6s."
 );
 static final String[] TOOLS={"sword","pickaxe","axe","shovel","hoe"};
 static boolean is(ItemStack st,String part){return st.is(FishingFrontier.item("astral_"+part));}
 static boolean full(ServerPlayer p){return is(p.getItemBySlot(EquipmentSlot.HEAD),"helmet")&&is(p.getItemBySlot(EquipmentSlot.CHEST),"chestplate")&&is(p.getItemBySlot(EquipmentSlot.LEGS),"leggings")&&is(p.getItemBySlot(EquipmentSlot.FEET),"boots");}
 static long clock(ServerPlayer p){return p.getServer().overworld().getGameTime();}
 static boolean ready(ServerPlayer p,String key,int ticks){
  long now=clock(p);
  if(p.getPersistentData().getLong(key)>now)return false;
  p.getPersistentData().putLong(key,now+ticks);return true;
 }
 @SubscribeEvent public static void tick(PlayerTickEvent.Post e){
  if(!(e.getEntity() instanceof ServerPlayer p)||!p.isAlive()||p.isSpectator()||p.tickCount%10!=0)return;
  boolean helmet=is(p.getItemBySlot(EquipmentSlot.HEAD),"helmet");
  boolean chest=is(p.getItemBySlot(EquipmentSlot.CHEST),"chestplate");
  boolean legs=is(p.getItemBySlot(EquipmentSlot.LEGS),"leggings");
  boolean boots=is(p.getItemBySlot(EquipmentSlot.FEET),"boots");
  if(helmet&&p.isUnderWater())p.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING,40,0,true,false,true));
  if(legs)p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,30,0,true,false,true));
  if(boots&&p.isShiftKeyDown()&&!p.onGround()&&!p.isInWater())p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,20,0,true,false,true));
  if(chest&&p.getHealth()<=p.getMaxHealth()*.5f&&ready(p,"ff_astral_shield",2400)){
   p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION,300,0));
   p.displayClientMessage(Component.literal("Star Shield activated!").withStyle(ChatFormatting.LIGHT_PURPLE),true);
  }
  if(full(p)&&p.isInWater()){
   p.addEffect(new MobEffectInstance(MobEffects.DOLPHINS_GRACE,30,0,true,false,true));
   p.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION,240,0,true,false,true));
  }
 }
 @SubscribeEvent public static void use(PlayerInteractEvent.RightClickItem e){
  if(!e.getEntity().isShiftKeyDown())return;
  int i=-1;for(int k=0;k<TOOLS.length;k++)if(is(e.getItemStack(),TOOLS[k])){i=k;break;}
  if(i<0)return;
  e.setCanceled(true);e.setCancellationResult(InteractionResult.SUCCESS);
  if(!(e.getEntity() instanceof ServerPlayer p)||p.isSpectator())return;
  long now=clock(p);long remaining=p.getPersistentData().getLong("ff_astral_tool_ready")-now;
  if(remaining>0){p.displayClientMessage(Component.literal("Astral power ready in "+((remaining+19)/20)+"s.").withStyle(ChatFormatting.GRAY),true);return;}
  p.getPersistentData().putLong("ff_astral_tool_ready",now+1200);
  switch(i){
   case 0->p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST,200,0));
   case 1->p.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED,400,1));
   case 2->p.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED,160,2));
   case 3->{p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,300,1));p.addEffect(new MobEffectInstance(MobEffects.JUMP,300,0));}
   case 4->{p.addEffect(new MobEffectInstance(MobEffects.SATURATION,1,1));p.addEffect(new MobEffectInstance(MobEffects.REGENERATION,120,0));}
  }
  ServerLevel w=(ServerLevel)p.level();
  w.sendParticles(ParticleTypes.END_ROD,p.getX(),p.getY()+.8,p.getZ(),8,.35,.45,.35,.02);
  w.playSound(null,p.blockPosition(),SoundEvents.AMETHYST_BLOCK_CHIME,SoundSource.PLAYERS,.8f,1.2f);
  p.displayClientMessage(Component.literal(NOTES.get(TOOLS[i])).withStyle(ChatFormatting.LIGHT_PURPLE),true);
 }
 @SubscribeEvent public static void tooltip(ItemTooltipEvent e){
  ItemStack st=e.getItemStack();
  for(String part:NOTES.keySet())if(is(st,part)){
   var lines=e.getToolTip();
   boolean tool=java.util.Arrays.asList(TOOLS).contains(part);
   lines.add(Component.literal((tool?"Sneak + right-click in air: ":"")+NOTES.get(part)).withStyle(ChatFormatting.LIGHT_PURPLE));
   if(tool)lines.add(Component.literal("Shared 60-second Astral tool power cooldown.").withStyle(ChatFormatting.GRAY));
   else lines.add(Component.literal("Full set: Dolphin's Grace and Night Vision in water.").withStyle(ChatFormatting.AQUA));
   return;
  }
 }
}
''')
# Preview the exact packaged inventory sprites, not a concept rendering.
scope={"Image":Image,"ImageDraw":ImageDraw};src=Path("v13/art.py").read_text()
exec("def preview("+src.split("def preview(",1)[1].split("preview(sorted",1)[0],scope)
preview=scope["preview"]
preview([I/("astral_"+part+".png") for part in parts],"frontier-astral-set.png")
preview(sorted(I.glob("*.png")),"fishing-frontier-textures.png")
fish={row.split()[0] for row in Path("overhaul/art.py").read_text().split('DATA="""',1)[1].split('"""',1)[0].strip().splitlines()}
preview([p for p in sorted(I.glob("*.png")) if p.stem not in fish and not p.stem.endswith(("_trophy","_charm"))],"frontier-equipment-and-materials.png")
p=F/"build.gradle";p.write_text(rep(p.read_text(),"version = '1.1.4'","version = '1.1.5'"))
p=F/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(rep(p.read_text(),'version="1.1.4"','version="1.1.5"'))
print("Astral gear simplified to 24px, 10 colors; added armor perks, full-set water bonus and five active tool abilities.")
