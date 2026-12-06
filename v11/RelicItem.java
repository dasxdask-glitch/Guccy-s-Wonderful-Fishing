package dev.frontierbosses;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
final class RelicItem extends Item {
 final String id;
 RelicItem(String id){super(new Properties().stacksTo(1));this.id=id;}
 @Override public InteractionResultHolder<ItemStack> use(Level level,Player player,InteractionHand hand){
  ItemStack st=player.getItemInHand(hand);
  if(player instanceof ServerPlayer p)ArenaLocator.guide(p,Expansion.index(Expansion.RELICS,id),st);
  return InteractionResultHolder.sidedSuccess(st,level.isClientSide());
 }
 @Override public void appendHoverText(ItemStack st,TooltipContext ctx,List<Component> lines,TooltipFlag flags){
  int i=Expansion.index(Expansion.RELICS,id);
  lines.add(Component.literal("Locates "+ArenaLocator.NAMES[i]).withStyle(ChatFormatting.GOLD));
  lines.add(Component.literal("Right click to search; "+ArenaLocator.HABITATS[i]));
  lines.add(Component.literal("Ritual offering: "+ArenaRitual.COST[i]+" x "+ArenaRitual.MATERIALS[i].replace("minecraft:","").replace('_',' ')).withStyle(ChatFormatting.AQUA));
 }
}
