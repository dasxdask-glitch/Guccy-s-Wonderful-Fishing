package dev.fishingfrontier;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.item.*;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.type.capability.ICurioItem;

public final class SeaCharm extends Item implements ICurioItem {
 static final String[] IDS={"tide_charm","frost_charm","abyssal_charm","star_charm","ember_charm"};
 final String id;
 SeaCharm(String id){super(new Properties().stacksTo(1));this.id=id;}
 // Only the equipped Curios callback grants effects. Normal item use does nothing.
 @Override public void curioTick(SlotContext context,ItemStack stack){
  if(!(context.entity() instanceof ServerPlayer p)||context.cosmetic()||p.tickCount%10!=0)return;
  switch(id){
   case "tide_charm"->{buff(p,MobEffects.WATER_BREATHING,0);buff(p,MobEffects.DOLPHINS_GRACE,0);}
   case "frost_charm"->buff(p,MobEffects.DAMAGE_RESISTANCE,0);
   case "abyssal_charm"->buff(p,MobEffects.CONDUIT_POWER,0);
   case "star_charm"->{buff(p,MobEffects.SLOW_FALLING,0);buff(p,MobEffects.MOVEMENT_SPEED,1);}
   case "ember_charm"->buff(p,MobEffects.FIRE_RESISTANCE,0);
  }
 }
 static void buff(ServerPlayer p,Holder<MobEffect> effect,int amplifier){
  MobEffectInstance active=p.getEffect(effect);
  if(active!=null&&(active.getAmplifier()>amplifier||active.getAmplifier()==amplifier&&active.getDuration()>20))return;
  p.addEffect(new MobEffectInstance(effect,30,amplifier,true,false,true));
 }
 @Override public void appendHoverText(ItemStack s,TooltipContext c,List<Component> lines,TooltipFlag f){
  lines.add(Component.literal(switch(id){case "tide_charm"->"Water breathing and swift swimming";case "frost_charm"->"Resistance I";case "abyssal_charm"->"Conduit power";case "star_charm"->"Slow falling and swiftness II";default->"Fire resistance";}).withStyle(ChatFormatting.AQUA));
  lines.add(Component.literal("Passive • equip in a Curios charm slot").withStyle(ChatFormatting.GRAY));
 }
}
