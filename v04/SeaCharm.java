package dev.fishingfrontier;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
public final class SeaCharm extends Item{
 static final String[] IDS={"tide_charm","frost_charm","abyssal_charm","star_charm","ember_charm"};
 final String id;
 SeaCharm(String id){super(new Properties().stacksTo(1));this.id=id;}
 @Override public InteractionResultHolder<ItemStack> use(Level w,Player p,InteractionHand hand){
  ItemStack st=p.getItemInHand(hand);
  if(p.getCooldowns().isOnCooldown(this))return InteractionResultHolder.fail(st);
  if(p instanceof ServerPlayer s){
   switch(id){
    case "tide_charm"->{s.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING,2400,0));s.addEffect(new MobEffectInstance(MobEffects.DOLPHINS_GRACE,600,0));}
    case "frost_charm"->{s.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,400,0));s.addEffect(new MobEffectInstance(MobEffects.ABSORPTION,400,0));}
    case "abyssal_charm"->{s.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION,2400,0));s.addEffect(new MobEffectInstance(MobEffects.CONDUIT_POWER,1200,0));}
    case "star_charm"->{s.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,1200,0));s.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,600,1));}
    case "ember_charm"->{s.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE,2400,0));}
   }
   for(String charm:IDS)s.getCooldowns().addCooldown(FishingFrontier.item(charm),2400);
   s.displayClientMessage(Component.literal(Expansion.title(id)+" activated!").withStyle(ChatFormatting.AQUA),true);
  }
  return InteractionResultHolder.sidedSuccess(st,w.isClientSide());
 }
 @Override public void appendHoverText(ItemStack s,TooltipContext c,List<Component> lines,TooltipFlag f){
  lines.add(Component.literal(switch(id){case "tide_charm"->"Water breathing and swift swimming";case "frost_charm"->"Resistance and absorption";case "abyssal_charm"->"Conduit power and night vision";case "star_charm"->"Slow falling and swiftness";default->"Fire resistance";}).withStyle(ChatFormatting.AQUA));
  lines.add(Component.literal("Right click • reusable • 2 minute shared cooldown").withStyle(ChatFormatting.GRAY));
 }
}
